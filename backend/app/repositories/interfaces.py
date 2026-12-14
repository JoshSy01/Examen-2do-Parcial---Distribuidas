"""
Abstracciones (interfaces) de acceso a datos para el inventario.

SOLID - ISP (Interface Segregation Principle):
En lugar de definir una única interfaz gigante con todos los métodos del sistema,
se segregan interfaces pequeñas y específicas (ProductReader, ProductWriter,
MovementReader, MovementWriter). Así, un servicio de solo lectura como
DashboardService depende únicamente de los métodos de lectura.

SOLID - DIP (Dependency Inversion Principle):
Los servicios de negocio dependen de estas abstracciones y no de las
implementaciones concretas de SQLAlchemy.
"""

from abc import ABC, abstractmethod
from decimal import Decimal

from app.models.movement import Movement
from app.models.product import Product


class ProductReader(ABC):
    """Interfaz segregada exclusivamente para operaciones de lectura de productos."""

    @abstractmethod
    def get_by_id(self, product_id: int) -> Product | None:
        """Obtiene un producto por su ID."""

    @abstractmethod
    def get_by_name(self, name: str) -> Product | None:
        """Obtiene un producto por su nombre único."""

    @abstractmethod
    def list_all(self, only_available: bool = False) -> list[Product]:
        """Lista todos los productos o solo los que tienen stock > 0."""

    @abstractmethod
    def count_all(self) -> int:
        """Retorna el total de productos registrados."""

    @abstractmethod
    def count_low_stock(self) -> int:
        """Retorna la cantidad de productos con stock <= minimum_stock."""


class ProductWriter(ABC):
    """Interfaz segregada exclusivamente para operaciones de escritura y bloqueo."""

    @abstractmethod
    def get_by_id_for_update(self, product_id: int) -> Product | None:
        """
        Obtiene un producto bloqueando su fila (SELECT FOR UPDATE) dentro de la
        transacción actual para garantizar aislamiento ante concurrencia.
        """

    @abstractmethod
    def create(
        self,
        name: str,
        description: str | None,
        category: str,
        price: Decimal,
        stock: int,
        minimum_stock: int,
    ) -> Product:
        """Crea y persiste un nuevo producto."""

    @abstractmethod
    def save(self, product: Product) -> Product:
        """Persiste cambios sobre una instancia existente."""

    @abstractmethod
    def delete(self, product: Product) -> None:
        """Elimina un producto."""


class MovementReader(ABC):
    """Interfaz segregada para consulta de historial de movimientos."""

    @abstractmethod
    def list_all(self, limit: int | None = None) -> list[Movement]:
        """Lista los movimientos ordenados del más reciente al más antiguo."""

    @abstractmethod
    def count_all(self) -> int:
        """Retorna el total de movimientos registrados."""


class MovementWriter(ABC):
    """Interfaz segregada para registro de nuevos movimientos."""

    @abstractmethod
    def create(
        self,
        product_id: int,
        user_id: str,
        movement_type: str,
        quantity: int,
        observation: str | None,
    ) -> Movement:
        """Registra un movimiento en la sesión actual."""
