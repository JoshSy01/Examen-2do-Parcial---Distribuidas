"""
Gestión de la conexión y sesiones de PostgreSQL mediante SQLAlchemy.

SOLID - SRP:
Este módulo se encarga exclusivamente de crear el Engine de SQLAlchemy,
la fábrica de sesiones y la dependencia `get_db` para inyección en FastAPI.
"""

from collections.abc import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    """Clase base declarativa para todos los modelos ORM."""


settings = get_settings()

# Engine configurado con pool_pre_ping para detectar conexiones caídas
# y isolation_level="READ COMMITTED" (estándar en PostgreSQL, compatible con SELECT FOR UPDATE)
engine = create_engine(
    settings.sqlalchemy_database_url,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    """
    Dependencia de FastAPI que provee una sesión transaccional por solicitud.

    ACID - Atomicidad:
    Si ocurre una excepción no controlada antes de finalizar la petición,
    se ejecuta `rollback()` automáticamente para no dejar cambios parciales.
    """
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
