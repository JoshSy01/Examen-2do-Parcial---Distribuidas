"""
Servicio de negocio para el panel principal (Dashboard).

SOLID - ISP (Interface Segregation Principle):
Este servicio recibe únicamente `ProductReader` y `MovementReader` porque
solo consulta información; no depende de métodos de escritura ni eliminación.
"""

from app.repositories.interfaces import MovementReader, ProductReader
from app.schemas.dashboard import DashboardSummaryResponse
from app.schemas.movement import MovementResponse, MovementType
from app.schemas.product import ProductResponse


class DashboardService:
    """Consolida métricas e información resumida para el Dashboard."""

    def __init__(
        self,
        product_reader: ProductReader,
        movement_reader: MovementReader,
    ) -> None:
        self.product_reader = product_reader
        self.movement_reader = movement_reader

    def get_summary(self) -> DashboardSummaryResponse:
        total_products = self.product_reader.count_all()
        low_stock_products = self.product_reader.count_low_stock()
        total_movements = self.movement_reader.count_all()
        available_products = self.product_reader.list_all(only_available=True)
        recent_movements = self.movement_reader.list_all(limit=10)

        return DashboardSummaryResponse(
            total_products=total_products,
            low_stock_products=low_stock_products,
            total_movements=total_movements,
            available_products=[ProductResponse.model_validate(p) for p in available_products],
            recent_movements=[
                MovementResponse(
                    id=m.id,
                    product_id=m.product_id,
                    product_name=m.product.name if m.product else f"Producto #{m.product_id}",
                    user_id=m.user_id,
                    movement_type=MovementType(m.movement_type),
                    quantity=m.quantity,
                    observation=m.observation,
                    created_at=m.created_at,
                )
                for m in recent_movements
            ],
        )
