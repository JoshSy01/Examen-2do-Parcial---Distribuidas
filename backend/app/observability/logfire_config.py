"""
Configuración e instrumentación de Pydantic Logfire y OpenTelemetry.

SOLID - SRP:
Centraliza la inicialización de observabilidad (logs estructurados,
trazas distribuidas y métricas) para FastAPI y SQLAlchemy.
"""

import logfire
from fastapi import FastAPI
from sqlalchemy import Engine

from app.core.config import get_settings


def configure_observability(app: FastAPI, engine: Engine) -> None:
    """
    Inicializa Logfire e instrumenta FastAPI y SQLAlchemy.

    No incluye tokens en el código fuente: toma `LOGFIRE_TOKEN` y
    `LOGFIRE_SEND_TO_LOGFIRE` automáticamente desde las variables de entorno.
    """
    settings = get_settings()

    send_mode = settings.LOGFIRE_SEND_TO_LOGFIRE
    if send_mode not in ("always", "if-token-present", "never"):
        send_mode = "if-token-present"

    logfire.configure(
        service_name=settings.LOGFIRE_SERVICE_NAME,
        environment=settings.LOGFIRE_ENVIRONMENT,
        token=settings.LOGFIRE_TOKEN or None,
        send_to_logfire=send_mode,  # type: ignore[arg-type]
        console=False if settings.APP_ENV == "test" else None,
    )

    # Trazas distribuidas de endpoints HTTP (FastAPI) y consultas SQL (PostgreSQL)
    logfire.instrument_fastapi(app, excluded_urls="/health,/metrics")
    logfire.instrument_sqlalchemy(engine=engine)
