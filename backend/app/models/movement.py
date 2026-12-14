"""
Modelo ORM de Movimiento de Inventario.

SOLID - SRP:
Representa únicamente el registro histórico de entradas y salidas
de inventario en la tabla `movements`.
"""

from datetime import datetime
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Movement(Base):
    """Registro inmutable de una entrada o salida de inventario."""

    __tablename__ = "movements"

    # ACID - Consistencia:
    # Garantiza cantidades estrictamente positivas y tipos de movimiento válidos.
    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_movements_quantity_positive"),
        CheckConstraint(
            "movement_type IN ('ENTRADA', 'SALIDA')",
            name="ck_movements_valid_type",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    # Identificador del usuario autenticado en Keycloak (sin almacenar contraseñas locales)
    user_id: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    movement_type: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    observation: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
    )

    product: Mapped["Product"] = relationship("Product", back_populates="movements")
