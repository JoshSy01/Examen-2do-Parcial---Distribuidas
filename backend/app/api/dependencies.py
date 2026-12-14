"""
Inyección de dependencias de FastAPI para repositorios y servicios.

SOLID - DIP (Dependency Inversion Principle):
Este módulo ensambla las implementaciones concretas de SQLAlchemy y las inyecta
en los servicios, los cuales solo conocen las interfaces abstractas.
"""

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.repositories.movement_repository import SQLAlchemyMovementRepository
from app.repositories.product_repository import SQLAlchemyProductRepository
from app.services.dashboard_service import DashboardService
from app.services.movement_service import MovementService
from app.services.product_service import ProductService


def get_product_service(db: Session = Depends(get_db)) -> ProductService:
    """Provee ProductService con su repositorio SQLAlchemy inyectado."""
    repo = SQLAlchemyProductRepository(db)
    return ProductService(db=db, reader=repo, writer=repo)


def get_movement_service(db: Session = Depends(get_db)) -> MovementService:
    """Provee MovementService con repositorios de productos y movimientos."""
    product_repo = SQLAlchemyProductRepository(db)
    movement_repo = SQLAlchemyMovementRepository(db)
    return MovementService(
        db=db,
        product_writer=product_repo,
        movement_writer=movement_repo,
        movement_reader=movement_repo,
    )


def get_dashboard_service(db: Session = Depends(get_db)) -> DashboardService:
    """Provee DashboardService usando únicamente interfaces de lectura (ISP)."""
    product_repo = SQLAlchemyProductRepository(db)
    movement_repo = SQLAlchemyMovementRepository(db)
    return DashboardService(product_reader=product_repo, movement_reader=movement_repo)
