"""Pruebas de CRUD de productos, validaciones y principio LSP."""

from decimal import Decimal
from fastapi.testclient import TestClient

from app.repositories.product_repository import InMemoryProductRepository
from app.schemas.product import ProductCreate
from app.services.product_service import ProductService


def test_create_and_list_products(admin_client: TestClient) -> None:
    payload = {
        "name": "Laptop Dell Latitude",
        "description": "Equipo corporativo 16GB RAM",
        "category": "Computación",
        "price": "1250.50",
        "stock": 10,
        "minimum_stock": 3,
    }
    res = admin_client.post("/api/v1/products", json=payload)
    assert res.status_code == 201
    data = res.json()
    assert data["name"] == "Laptop Dell Latitude"
    assert data["stock"] == 10

    list_res = admin_client.get("/api/v1/products")
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1


def test_update_and_delete_product(admin_client: TestClient) -> None:
    created = admin_client.post(
        "/api/v1/products",
        json={
            "name": "Mouse Logitech",
            "category": "Periféricos",
            "price": "25.00",
            "stock": 15,
            "minimum_stock": 5,
        },
    ).json()

    upd = admin_client.put(
        f"/api/v1/products/{created['id']}",
        json={"price": "29.99", "stock": 20},
    )
    assert upd.status_code == 200
    assert upd.json()["stock"] == 20

    delete_res = admin_client.delete(f"/api/v1/products/{created['id']}")
    assert delete_res.status_code == 204

    get_res = admin_client.get(f"/api/v1/products/{created['id']}")
    assert get_res.status_code == 404
    assert get_res.json()["error"]["code"] == "PRODUCT_NOT_FOUND"


def test_duplicate_product_and_validation_errors(admin_client: TestClient) -> None:
    valid = {
        "name": "Teclado Mecánico",
        "category": "Periféricos",
        "price": "80.00",
        "stock": 5,
        "minimum_stock": 2,
    }
    assert admin_client.post("/api/v1/products", json=valid).status_code == 201

    # Duplicado -> 409 Conflict
    dup = admin_client.post("/api/v1/products", json=valid)
    assert dup.status_code == 409
    assert dup.json()["error"]["code"] == "DUPLICATE_PRODUCT"

    # Precio negativo y stock negativo -> 422 Validation Error
    invalid = {
        "name": "Producto Inválido",
        "category": "General",
        "price": "-10.00",
        "stock": -5,
        "minimum_stock": 1,
    }
    val_res = admin_client.post("/api/v1/products", json=invalid)
    assert val_res.status_code == 422


def test_liskov_substitution_with_in_memory_repository() -> None:
    """Demuestra SOLID - LSP: ProductService funciona igual con InMemoryProductRepository."""
    in_memory_repo = InMemoryProductRepository()
    service = ProductService(db=None, reader=in_memory_repo, writer=in_memory_repo)

    created = service.create_product(
        ProductCreate(
            name="Monitor 27 pulgadas",
            description="4K UHD",
            category="Monitores",
            price=Decimal("399.99"),
            stock=8,
            minimum_stock=2,
        ),
        actor="test-runner",
    )
    assert created.id == 1
    assert len(service.list_products()) == 1
