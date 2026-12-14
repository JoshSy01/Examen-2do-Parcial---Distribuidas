"""
Router HTTP para el Dashboard principal.

SOLID - SRP:
Expone el resumen de métricas e indicadores delegando en `DashboardService`.
"""

from fastapi import APIRouter, Depends

from app.api.dependencies import get_dashboard_service
from app.core.security import CurrentUser, require_roles
from app.schemas.dashboard import DashboardSummaryResponse
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("", response_model=DashboardSummaryResponse, summary="Resumen del Dashboard")
def get_dashboard(
    _user: CurrentUser = Depends(require_roles("ADMINISTRADOR", "OPERADOR")),
    service: DashboardService = Depends(get_dashboard_service),
) -> DashboardSummaryResponse:
    return service.get_summary()
