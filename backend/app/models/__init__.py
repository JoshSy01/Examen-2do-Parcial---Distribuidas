"""Exportación centralizada de modelos para Alembic y SQLAlchemy."""

from app.models.movement import Movement
from app.models.product import Product

__all__ = ["Product", "Movement"]
