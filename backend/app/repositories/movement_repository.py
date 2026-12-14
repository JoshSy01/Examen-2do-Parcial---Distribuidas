"""
Implementación SQLAlchemy del repositorio de movimientos.

SOLID - SRP:
Gestiona únicamente las consultas y el almacenamiento de registros
en la tabla `movements`.
"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.movement import Movement
from app.repositories.interfaces import MovementReader, MovementWriter


class SQLAlchemyMovementRepository(MovementReader, MovementWriter):
    """Repositorio de movimientos sobre PostgreSQL."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def list_all(self, limit: int | None = None) -> list[Movement]:
        stmt = (
            select(Movement)
            .options(joinedload(Movement.product))
            .order_by(Movement.created_at.desc(), Movement.id.desc())
        )
        if limit is not None:
            stmt = stmt.limit(limit)
        return list(self.db.execute(stmt).scalars().all())

    def count_all(self) -> int:
        stmt = select(func.count(Movement.id))
        return int(self.db.execute(stmt).scalar_one())

    def create(
        self,
        product_id: int,
        user_id: str,
        movement_type: str,
        quantity: int,
        observation: str | None,
    ) -> Movement:
        movement = Movement(
            product_id=product_id,
            user_id=user_id,
            movement_type=movement_type,
            quantity=quantity,
            observation=observation,
        )
        self.db.add(movement)
        self.db.flush()
        self.db.refresh(movement)
        return movement
