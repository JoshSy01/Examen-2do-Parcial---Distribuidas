"""
Servicio de negocio para la gestión de productos.

SOLID - SRP:
Esta clase tiene una única responsabilidad: orquestar las reglas de negocio
del CRUD de productos (unicidad por nombre, validación de existencia y logs).

SOLID - DIP:
Recibe abstracciones (`ProductReader` y `ProductWriter`) por inyección de
dependencias en lugar de instanciar directamente `SQLAlchemyProductRepository`.
"""

import logfire
from sqlalchemy.orm import Session

from app.core.exceptions import DuplicateProductException, ProductNotFoundException
from app.models.product import Product
from app.repositories.interfaces import ProductReader, ProductWriter
from app.schemas.product import ProductCreate, ProductUpdate


class ProductService:
    """Lógica de negocio para operaciones CRUD sobre productos."""

    def __init__(
        self,
        db: Session | None,
        reader: ProductReader,
        writer: ProductWriter,
    ) -> None:
        self.db = db
        self.reader = reader
        self.writer = writer

    def _commit(self) -> None:
        if self.db is not None:
            self.db.commit()

    def _rollback(self) -> None:
        if self.db is not None:
            self.db.rollback()

    def list_products(self, only_available: bool = False) -> list[Product]:
        return self.reader.list_all(only_available=only_available)

    def get_product(self, product_id: int) -> Product:
        product = self.reader.get_by_id(product_id)
        if product is None:
            raise ProductNotFoundException(product_id)
        return product

    def create_product(self, payload: ProductCreate, actor: str) -> Product:
        existing = self.reader.get_by_name(payload.name)
        if existing is not None:
            raise DuplicateProductException(payload.name)

        try:
            product = self.writer.create(
                name=payload.name,
                description=payload.description,
                category=payload.category,
                price=payload.price,
                stock=payload.stock,
                minimum_stock=payload.minimum_stock,
            )
            self._commit()
        except Exception:
            self._rollback()
            raise

        logfire.info(
            "Product created: {product_name}",
            product_id=product.id,
            product_name=product.name,
            stock=product.stock,
            actor=actor,
        )
        return product

    def update_product(self, product_id: int, payload: ProductUpdate, actor: str) -> Product:
        product = self.get_product(product_id)

        if payload.name is not None and payload.name.lower() != product.name.lower():
            duplicate = self.reader.get_by_name(payload.name)
            if duplicate is not None and duplicate.id != product.id:
                raise DuplicateProductException(payload.name)

        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(product, field, value)

        try:
            updated = self.writer.save(product)
            self._commit()
        except Exception:
            self._rollback()
            raise

        logfire.info(
            "Product updated: {product_name}",
            product_id=updated.id,
            product_name=updated.name,
            actor=actor,
        )
        return updated

    def delete_product(self, product_id: int, actor: str) -> None:
        product = self.get_product(product_id)
        product_name = product.name
        try:
            self.writer.delete(product)
            self._commit()
        except Exception:
            self._rollback()
            raise

        logfire.info(
            "Product deleted: {product_name}",
            product_id=product_id,
            product_name=product_name,
            actor=actor,
        )
