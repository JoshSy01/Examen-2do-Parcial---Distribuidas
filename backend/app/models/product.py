"""
Modelo ORM de Producto.

SOLID - SRP:
Define exclusivamente la estructura relacional y las restricciones de integridad
de la tabla `products` en PostgreSQL.
"""

from datetime import datetime
from decimal import Decimal
from sqlalchemy import CheckConstraint, DateTime, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Product(Base):
    """Entidad de inventario que representa un producto almacenado."""

    __tablename__ = "products"

    # ACID - Consistencia:
    # Las restricciones CHECK garantizan a nivel de base de datos que nunca
    # existan precios <= 0 ni stock negativo, sin importar qué cliente acceda.
    __table_args__ = (
        CheckConstraint("price > 0", name="ck_products_price_positive"),
        CheckConstraint("stock >= 0", name="ck_products_stock_non_negative"),
        CheckConstraint("minimum_stock >= 0", name="ck_products_minimum_stock_non_negative"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    price: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    stock: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    minimum_stock: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    # Relación 1:N con los movimientos del producto
    movements: Mapped[list["Movement"]] = relationship(
        "Movement",
        back_populates="product",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
