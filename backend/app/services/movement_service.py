"""
Servicio de negocio para movimientos de inventario (Entradas y Salidas).

SOLID - SRP:
Administra exclusivamente el registro de movimientos y la actualización
transaccional del stock.

SOLID - OCP:
Delega el cálculo de stock a `get_movement_strategy`, permitiendo extender
nuevos tipos de movimiento sin modificar este servicio.

SOLID - DIP:
Depende de las abstracciones `ProductWriter`, `MovementWriter` y `MovementReader`.
"""

import time
import logfire
from sqlalchemy.orm import Session

from app.core.exceptions import InvalidQuantityException, ProductNotFoundException
from app.observability.metrics import INVENTORY_MOVEMENTS_TOTAL, MOVEMENT_DURATION_SECONDS
from app.repositories.interfaces import MovementReader, MovementWriter, ProductWriter
from app.schemas.movement import MovementCreate, MovementResponse, MovementType
from app.services.movement_strategies import get_movement_strategy


class MovementService:
    """Orquesta entradas y salidas garantizando propiedades ACID en PostgreSQL."""

    def __init__(
        self,
        db: Session,
        product_writer: ProductWriter,
        movement_writer: MovementWriter,
        movement_reader: MovementReader,
    ) -> None:
        self.db = db
        self.product_writer = product_writer
        self.movement_writer = movement_writer
        self.movement_reader = movement_reader

    def register_movement(
        self,
        payload: MovementCreate,
        user_id: str,
        simulate_error: bool = False,
    ) -> MovementResponse:
        """
        Registra un movimiento y actualiza el stock dentro de una única transacción.

        ACID:
        - Atomicidad: Actualización de stock + inserción de movimiento ocurren juntas;
          si algo falla (incluido `simulate_error=True`), `rollback()` revierte todo.
        - Consistencia: Valida cantidad > 0, stock >= 0 y restricciones CHECK en BD.
        - Aislamiento: Usa `SELECT ... FOR UPDATE` para evitar condiciones de carrera.
        - Durabilidad: `commit()` persiste en el volumen de PostgreSQL.
        """
        start_time = time.perf_counter()

        if payload.quantity <= 0:
            raise InvalidQuantityException(payload.quantity)

        with logfire.span(
            "inventory.register_movement",
            product_id=payload.product_id,
            movement_type=payload.movement_type.value,
            quantity=payload.quantity,
            user_id=user_id,
        ):
            try:
                # 1. Bloquear fila del producto (SELECT FOR UPDATE) -> Aislamiento
                product = self.product_writer.get_by_id_for_update(payload.product_id)
                if product is None:
                    raise ProductNotFoundException(payload.product_id)

                # 2. Calcular nuevo stock según estrategia (OCP)
                strategy = get_movement_strategy(payload.movement_type.value)
                new_stock = strategy.apply(
                    product_name=product.name,
                    current_stock=product.stock,
                    quantity=payload.quantity,
                )

                # 3. Actualizar stock en la transacción abierta
                product.stock = new_stock
                self.product_writer.save(product)

                # 4. Insertar registro histórico de movimiento en la misma transacción
                movement = self.movement_writer.create(
                    product_id=product.id,
                    user_id=user_id,
                    movement_type=payload.movement_type.value,
                    quantity=payload.quantity,
                    observation=payload.observation,
                )

                # Hook controlado para demostrar Atomicidad/Rollback en exposición o tests
                if simulate_error:
                    raise RuntimeError("Fallo simulado tras actualizar stock para probar ROLLBACK.")

                # 5. Confirmar ambos cambios atómicamente -> Atomicidad y Durabilidad
                self.db.commit()
            except Exception:
                self.db.rollback()
                raise

        duration = time.perf_counter() - start_time
        INVENTORY_MOVEMENTS_TOTAL.labels(movement_type=payload.movement_type.value).inc()
        MOVEMENT_DURATION_SECONDS.labels(movement_type=payload.movement_type.value).observe(
            duration
        )

        logfire.info(
            "Inventory movement registered: {movement_type} x{quantity} for {product_name}",
            movement_id=movement.id,
            product_id=product.id,
            product_name=product.name,
            movement_type=payload.movement_type.value,
            quantity=payload.quantity,
            new_stock=product.stock,
            user_id=user_id,
            duration_ms=round(duration * 1000, 2),
        )

        return MovementResponse(
            id=movement.id,
            product_id=movement.product_id,
            product_name=product.name,
            user_id=movement.user_id,
            movement_type=MovementType(movement.movement_type),
            quantity=movement.quantity,
            observation=movement.observation,
            created_at=movement.created_at,
        )

    def list_movements(self, limit: int | None = None) -> list[MovementResponse]:
        movements = self.movement_reader.list_all(limit=limit)
        return [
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
            for m in movements
        ]
