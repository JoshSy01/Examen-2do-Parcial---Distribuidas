"""Esquemas Pydantic para el Dashboard principal."""

from pydantic import BaseModel

from app.schemas.movement import MovementResponse
from app.schemas.product import ProductResponse


class DashboardSummaryResponse(BaseModel):
    """Resumen consolidado de métricas del inventario."""

    total_products: int
    low_stock_products: int
    total_movements: int
    available_products: list[ProductResponse]
    recent_movements: list[MovementResponse]
