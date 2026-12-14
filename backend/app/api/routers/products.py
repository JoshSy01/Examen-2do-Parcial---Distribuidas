"""
Router HTTP para la gestión de productos (CRUD).

SOLID - SRP:
Solo recibe solicitudes HTTP, valida permisos RBAC y delega en `ProductService`.
"""

from fastapi import APIRouter, Depends, Query, status

from app.api.dependencies import get_product_service
from app.core.security import CurrentUser, require_roles
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["Productos"])


@router.get("", response_model=list[ProductResponse], summary="Listar productos")
def list_products(
    only_available: bool = Query(default=False, description="Filtrar solo productos con stock > 0"),
    _user: CurrentUser = Depends(require_roles("ADMINISTRADOR", "OPERADOR")),
    service: ProductService = Depends(get_product_service),
) -> list[ProductResponse]:
    products = service.list_products(only_available=only_available)
    return [ProductResponse.model_validate(p) for p in products]


@router.get("/{product_id}", response_model=ProductResponse, summary="Consultar producto por ID")
def get_product(
    product_id: int,
    _user: CurrentUser = Depends(require_roles("ADMINISTRADOR", "OPERADOR")),
    service: ProductService = Depends(get_product_service),
) -> ProductResponse:
    product = service.get_product(product_id)
    return ProductResponse.model_validate(product)


@router.post(
    "",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar producto (Solo ADMINISTRADOR)",
)
def create_product(
    payload: ProductCreate,
    user: CurrentUser = Depends(require_roles("ADMINISTRADOR")),
    service: ProductService = Depends(get_product_service),
) -> ProductResponse:
    product = service.create_product(payload, actor=user.actor_label)
    return ProductResponse.model_validate(product)


@router.put(
    "/{product_id}",
    response_model=ProductResponse,
    summary="Actualizar producto (Solo ADMINISTRADOR)",
)
def update_product(
    product_id: int,
    payload: ProductUpdate,
    user: CurrentUser = Depends(require_roles("ADMINISTRADOR")),
    service: ProductService = Depends(get_product_service),
) -> ProductResponse:
    product = service.update_product(product_id, payload, actor=user.actor_label)
    return ProductResponse.model_validate(product)


@router.delete(
    "/{product_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar producto (Solo ADMINISTRADOR)",
)
def delete_product(
    product_id: int,
    user: CurrentUser = Depends(require_roles("ADMINISTRADOR")),
    service: ProductService = Depends(get_product_service),
) -> None:
    service.delete_product(product_id, actor=user.actor_label)
