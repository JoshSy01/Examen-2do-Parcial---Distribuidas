"""
Router HTTP para movimientos de inventario (Entradas, Salidas e Historial).

SOLID - SRP:
Expone los endpoints de movimientos delegando la transacción ACID a `MovementService`.
"""

from fastapi import APIRouter, Depends, Query, status

from app.api.dependencies import get_movement_service
from app.core.security import CurrentUser, require_roles
from app.schemas.movement import MovementCreate, MovementResponse
from app.services.movement_service import MovementService

router = APIRouter(prefix="/movements", tags=["Movimientos"])


@router.get("", response_model=list[MovementResponse], summary="Consultar historial de movimientos")
def list_movements(
    limit: int | None = Query(default=None, ge=1, le=500),
    _user: CurrentUser = Depends(require_roles("ADMINISTRADOR", "OPERADOR")),
    service: MovementService = Depends(get_movement_service),
) -> list[MovementResponse]:
    return service.list_movements(limit=limit)


@router.post(
    "",
    response_model=MovementResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Registrar entrada o salida de inventario",
)
def register_movement(
    payload: MovementCreate,
    simulate_error: bool = Query(
        default=False,
        description="Solo para demostración académica de ROLLBACK transaccional",
    ),
    user: CurrentUser = Depends(require_roles("ADMINISTRADOR", "OPERADOR")),
    service: MovementService = Depends(get_movement_service),
) -> MovementResponse:
    return service.register_movement(
        payload=payload,
        user_id=user.actor_label,
        simulate_error=simulate_error,
    )
