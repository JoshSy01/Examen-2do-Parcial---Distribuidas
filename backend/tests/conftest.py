"""
Configuración de Pytest con base de datos PostgreSQL de pruebas independiente.

Garantiza que las pruebas nunca modifiquen los datos reales de desarrollo.
"""

import os
from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker

# Desactivar envío remoto de Logfire durante las pruebas automatizadas
os.environ.setdefault("APP_ENV", "test")
os.environ.setdefault("LOGFIRE_SEND_TO_LOGFIRE", "never")

import app.models  # noqa: E402, F401
from app.core.database import Base, get_db  # noqa: E402
from app.core.security import CurrentUser, get_current_user  # noqa: E402
from app.main import app  # noqa: E402


def _get_test_db_url() -> str:
    if os.getenv("TEST_DATABASE_URL"):
        return os.environ["TEST_DATABASE_URL"]
    user = os.getenv("POSTGRES_USER", "inventory_user")
    password = os.getenv("POSTGRES_PASSWORD", "inventory_pass")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    return f"postgresql+psycopg://{user}:{password}@{host}:{port}/inventory_test_db"


TEST_DATABASE_URL = _get_test_db_url()


def _ensure_test_database_exists() -> None:
    """Crea la base de datos `inventory_test_db` si aún no existe."""
    url = make_url(TEST_DATABASE_URL)
    db_name = url.database
    admin_url = url.set(database="postgres")
    admin_engine = create_engine(admin_url, isolation_level="AUTOCOMMIT")
    try:
        with admin_engine.connect() as conn:
            exists = conn.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :name"),
                {"name": db_name},
            ).scalar()
            if not exists:
                conn.execute(text(f'CREATE DATABASE "{db_name}"'))
    finally:
        admin_engine.dispose()


_ensure_test_database_exists()
test_engine = create_engine(TEST_DATABASE_URL, pool_pre_ping=True)
TestingSessionLocal = sessionmaker(bind=test_engine, autocommit=False, autoflush=False)


@pytest.fixture(autouse=True)
def clean_database() -> Generator[None, None, None]:
    """Recrea las tablas limpias antes de cada prueba."""
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    yield
    app.dependency_overrides.clear()


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


def _override_db() -> Generator[Session, None, None]:
    session = TestingSessionLocal()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


@pytest.fixture()
def admin_client() -> TestClient:
    app.dependency_overrides[get_db] = _override_db
    app.dependency_overrides[get_current_user] = lambda: CurrentUser(
        sub="admin-sub-001",
        username="admin",
        roles={"ADMINISTRADOR"},
    )
    return TestClient(app, raise_server_exceptions=False)


@pytest.fixture()
def operator_client() -> TestClient:
    app.dependency_overrides[get_db] = _override_db
    app.dependency_overrides[get_current_user] = lambda: CurrentUser(
        sub="operador-sub-002",
        username="operador",
        roles={"OPERADOR"},
    )
    return TestClient(app)


@pytest.fixture()
def unauth_client() -> TestClient:
    app.dependency_overrides[get_db] = _override_db
    app.dependency_overrides.pop(get_current_user, None)
    return TestClient(app)
