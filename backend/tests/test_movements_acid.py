"""Pruebas de movimientos de inventario y propiedades ACID (Atomicidad, Consistencia, Aislamiento)."""

from concurrent.futures import ThreadPoolExecutor
from fastapi.testclient import TestClient

from app.core.exceptions import InsufficientStockException
from app.repositories.movement_repository import SQLAlchemyMovementRepository
from app.repositories.product_repository import SQLAlchemyProductRepository
from app.schemas.movement import MovementCreate, MovementType
from app.services.movement_service import MovementService
from tests.conftest import TestingSessionLocal


def _create_sample_product(admin_client: TestClient, stock: int = 10) -> int:
    res = admin_client.post(
        "/api/v1/products",
        json={
            "name": "Router Wi-Fi 6",
            "category": "Redes",
            "price": "120.00",
            "stock": stock,
            "minimum_stock": 3,
        },
    )
    assert res.status_code == 201
    return res.json()["id"]


def test_entry_and_exit_movements(admin_client: TestClient) -> None:
    product_id = _create_sample_product(admin_client, stock=10)

    # Entrada de 5 unidades -> stock 15
    entry_res = admin_client.post(
        "/api/v1/movements",
        json={
            "product_id": product_id,
            "movement_type": "ENTRADA",
            "quantity": 5,
            "observation": "Reposición de bodega",
        },
    )
    assert entry_res.status_code == 201
    assert entry_res.json()["user_id"] == "admin"

    # Salida de 4 unidades -> stock 11
    exit_res = admin_client.post(
        "/api/v1/movements",
        json={
            "product_id": product_id,
            "movement_type": "SALIDA",
            "quantity": 4,
            "observation": "Despacho a sucursal",
        },
    )
    assert exit_res.status_code == 201

    prod = admin_client.get(f"/api/v1/products/{product_id}").json()
    assert prod["stock"] == 11


def test_reject_exit_exceeding_stock(admin_client: TestClient) -> None:
    product_id = _create_sample_product(admin_client, stock=3)

    res = admin_client.post(
        "/api/v1/movements",
        json={
            "product_id": product_id,
            "movement_type": "SALIDA",
            "quantity": 10,
            "observation": "Intento superior al stock",
        },
    )
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "INSUFFICIENT_STOCK"

    # Consistencia: el stock permanece intacto y no se registró movimiento
    assert admin_client.get(f"/api/v1/products/{product_id}").json()["stock"] == 3
    assert len(admin_client.get("/api/v1/movements").json()) == 0


def test_transaction_rollback_on_simulated_error(admin_client: TestClient) -> None:
    """ACID - Atomicidad: si falla la transacción tras modificar stock, se ejecuta ROLLBACK."""
    product_id = _create_sample_product(admin_client, stock=10)

    res = admin_client.post(
        f"/api/v1/movements?simulate_error=true",
        json={
            "product_id": product_id,
            "movement_type": "SALIDA",
            "quantity": 5,
            "observation": "Debe revertirse por completo",
        },
    )
    assert res.status_code == 500

    # Verificar que ni el stock bajó ni se guardó movimiento parcial
    assert admin_client.get(f"/api/v1/products/{product_id}").json()["stock"] == 10
    assert len(admin_client.get("/api/v1/movements").json()) == 0


def test_concurrent_exits_prevent_overselling(admin_client: TestClient) -> None:
    """
    ACID - Aislamiento:
    5 hilos intentan retirar 4 unidades simultáneamente de un producto con stock=10.
    Gracias a SELECT FOR UPDATE en PostgreSQL, exactamente 2 tienen éxito (stock=2)
    y 3 son rechazados por stock insuficiente.
    """
    product_id = _create_sample_product(admin_client, stock=10)

    def attempt_exit(worker_idx: int) -> str:
        session = TestingSessionLocal()
        try:
            p_repo = SQLAlchemyProductRepository(session)
            m_repo = SQLAlchemyMovementRepository(session)
            service = MovementService(
                db=session,
                product_writer=p_repo,
                movement_writer=m_repo,
                movement_reader=m_repo,
            )
            service.register_movement(
                MovementCreate(
                    product_id=product_id,
                    movement_type=MovementType.SALIDA,
                    quantity=4,
                    observation=f"Concurrente #{worker_idx}",
                ),
                user_id=f"worker-{worker_idx}",
            )
            return "SUCCESS"
        except InsufficientStockException:
            return "INSUFFICIENT_STOCK"
        finally:
            session.close()

    with ThreadPoolExecutor(max_workers=5) as executor:
        results = list(executor.map(attempt_exit, range(5)))

    assert results.count("SUCCESS") == 2
    assert results.count("INSUFFICIENT_STOCK") == 3
    assert admin_client.get(f"/api/v1/products/{product_id}").json()["stock"] == 2
