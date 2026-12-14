"""Pruebas de autenticación (401), autorización RBAC (403) y métricas."""

from fastapi.testclient import TestClient

from app.core.security import CurrentUser, get_current_user
from app.main import app


def test_unauthenticated_requests_are_rejected(unauth_client: TestClient) -> None:
    res = unauth_client.get("/api/v1/products")
    assert res.status_code == 401
    assert res.json()["error"]["code"] == "UNAUTHORIZED"


def test_operator_rbac_permissions(admin_client: TestClient) -> None:
    # Admin crea el producto primero
    product = admin_client.post(
        "/api/v1/products",
        json={
            "name": "Impresora Epson",
            "category": "Oficina",
            "price": "210.00",
            "stock": 5,
            "minimum_stock": 1,
        },
    ).json()

    # Cambiar usuario autenticado a OPERADOR
    app.dependency_overrides[get_current_user] = lambda: CurrentUser(
        sub="operador-sub-002",
        username="operador",
        roles={"OPERADOR"},
    )

    # El operador NO puede crear, editar ni eliminar productos (403 Forbidden)
    create_res = admin_client.post(
        "/api/v1/products",
        json={
            "name": "Scanner Canon",
            "category": "Oficina",
            "price": "180.00",
            "stock": 3,
            "minimum_stock": 1,
        },
    )
    assert create_res.status_code == 403
    assert create_res.json()["error"]["code"] == "FORBIDDEN"

    # Operador SÍ puede consultar productos, dashboard y registrar entradas/salidas
    assert admin_client.get("/api/v1/products").status_code == 200
    assert admin_client.get("/api/v1/dashboard").status_code == 200
    mov_res = admin_client.post(
        "/api/v1/movements",
        json={
            "product_id": product["id"],
            "movement_type": "ENTRADA",
            "quantity": 3,
            "observation": "Ingreso por operador",
        },
    )
    assert mov_res.status_code == 201
    assert mov_res.json()["user_id"] == "operador"


def test_health_and_prometheus_metrics(unauth_client: TestClient) -> None:
    health = unauth_client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    metrics = unauth_client.get("/metrics")
    assert metrics.status_code == 200
    assert "inventory_http_requests_total" in metrics.text
