"""
Implementaciones de repositorios de productos.

SOLID - SRP (Single Responsibility Principle):
Esta clase tiene una única responsabilidad: gestionar las consultas
y operaciones de persistencia de productos en la base de datos.

SOLID - LSP (Liskov Substitution Principle):
Tanto `SQLAlchemyProductRepository` como `InMemoryProductRepository` implementan
`ProductReader` y `ProductWriter` respetando exactamente sus contratos.
Cualquier servicio que reciba las abstracciones puede usar cualquiera de las dos
implementaciones sin alterar su comportamiento ni lanzar errores inesperados.
"""

from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.product import Product
from app.repositories.interfaces import ProductReader, ProductWriter


class SQLAlchemyProductRepository(ProductReader, ProductWriter):
    """Repositorio concreto de productos respaldado por PostgreSQL y SQLAlchemy."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, product_id: int) -> Product | None:
        return self.db.get(Product, product_id)

    def get_by_name(self, name: str) -> Product | None:
        stmt = select(Product).where(func.lower(Product.name) == name.strip().lower())
        return self.db.execute(stmt).scalar_one_or_none()

    def list_all(self, only_available: bool = False) -> list[Product]:
        stmt = select(Product).order_by(Product.id.asc())
        if only_available:
            stmt = stmt.where(Product.stock > 0)
        return list(self.db.execute(stmt).scalars().all())

    def count_all(self) -> int:
        stmt = select(func.count(Product.id))
        return int(self.db.execute(stmt).scalar_one())

    def count_low_stock(self) -> int:
        stmt = select(func.count(Product.id)).where(Product.stock <= Product.minimum_stock)
        return int(self.db.execute(stmt).scalar_one())

    def get_by_id_for_update(self, product_id: int) -> Product | None:
        # ACID - Aislamiento:
        # `with_for_update()` emite `SELECT ... FOR UPDATE` en PostgreSQL,
        # bloqueando la fila hasta que la transacción haga COMMIT o ROLLBACK.
        stmt = select(Product).where(Product.id == product_id).with_for_update()
        return self.db.execute(stmt).scalar_one_or_none()

    def create(
        self,
        name: str,
        description: str | None,
        category: str,
        price: Decimal,
        stock: int,
        minimum_stock: int,
    ) -> Product:
        product = Product(
            name=name,
            description=description,
            category=category,
            price=price,
            stock=stock,
            minimum_stock=minimum_stock,
        )
        self.db.add(product)
        self.db.flush()
        self.db.refresh(product)
        return product

    def save(self, product: Product) -> Product:
        self.db.add(product)
        self.db.flush()
        self.db.refresh(product)
        return product

    def delete(self, product: Product) -> None:
        self.db.delete(product)
        self.db.flush()


class InMemoryProductRepository(ProductReader, ProductWriter):
    """
    Implementación en memoria sustituible para pruebas unitarias y demostración de LSP.

    Cumple el Principio de Sustitución de Liskov (LSP): puede reemplazar a
    `SQLAlchemyProductRepository` en `ProductService` o `DashboardService` sin
    modificar una sola línea de los servicios.
    """

    def __init__(self) -> None:
        self._items: dict[int, Product] = {}
        self._seq: int = 1

    def get_by_id(self, product_id: int) -> Product | None:
        return self._items.get(product_id)

    def get_by_name(self, name: str) -> Product | None:
        target = name.strip().lower()
        return next((p for p in self._items.values() if p.name.lower() == target), None)

    def list_all(self, only_available: bool = False) -> list[Product]:
        products = sorted(self._items.values(), key=lambda p: p.id)
        if only_available:
            return [p for p in products if p.stock > 0]
        return products

    def count_all(self) -> int:
        return len(self._items)

    def count_low_stock(self) -> int:
        return sum(1 for p in self._items.values() if p.stock <= p.minimum_stock)

    def get_by_id_for_update(self, product_id: int) -> Product | None:
        return self._items.get(product_id)

    def create(
        self,
        name: str,
        description: str | None,
        category: str,
        price: Decimal,
        stock: int,
        minimum_stock: int,
    ) -> Product:
        now = datetime.now(timezone.utc)
        product = Product(
            id=self._seq,
            name=name,
            description=description,
            category=category,
            price=price,
            stock=stock,
            minimum_stock=minimum_stock,
            created_at=now,
            updated_at=now,
        )
        self._items[self._seq] = product
        self._seq += 1
        return product

    def save(self, product: Product) -> Product:
        product.updated_at = datetime.now(timezone.utc)
        self._items[product.id] = product
        return product

    def delete(self, product: Product) -> None:
        self._items.pop(product.id, None)
