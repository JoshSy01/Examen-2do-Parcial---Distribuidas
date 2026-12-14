"""
Estrategias de cálculo para tipos de movimientos de inventario.

SOLID - OCP (Open/Closed Principle):
El sistema está abierto a la extensión (nuevos tipos de movimiento como
DEVOLUCION o AJUSTE) pero cerrado a la modificación: `MovementService`
no necesita cambiar sus condicionales cuando se agrega una nueva operación.
"""

from abc import ABC, abstractmethod

from app.core.exceptions import InsufficientStockException, InvalidMovementTypeException


class MovementOperationStrategy(ABC):
    """Contrato abstracto para calcular el nuevo stock tras un movimiento."""

    @abstractmethod
    def apply(self, product_name: str, current_stock: int, quantity: int) -> int:
        """Calcula y valida el nuevo stock resultante."""


class EntryOperationStrategy(MovementOperationStrategy):
    """Operación de entrada: incrementa el stock disponible."""

    def apply(self, product_name: str, current_stock: int, quantity: int) -> int:
        return current_stock + quantity


class ExitOperationStrategy(MovementOperationStrategy):
    """Operación de salida: valida stock suficiente y descuenta unidades."""

    def apply(self, product_name: str, current_stock: int, quantity: int) -> int:
        if quantity > current_stock:
            raise InsufficientStockException(
                product_name=product_name,
                available=current_stock,
                requested=quantity,
            )
        return current_stock - quantity


MOVEMENT_STRATEGIES: dict[str, MovementOperationStrategy] = {
    "ENTRADA": EntryOperationStrategy(),
    "SALIDA": ExitOperationStrategy(),
}


def get_movement_strategy(movement_type: str) -> MovementOperationStrategy:
    """Resuelve la estrategia correspondiente al tipo de movimiento."""
    strategy = MOVEMENT_STRATEGIES.get(movement_type)
    if strategy is None:
        raise InvalidMovementTypeException(movement_type)
    return strategy
