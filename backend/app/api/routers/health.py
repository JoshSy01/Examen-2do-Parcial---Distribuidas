"""
Router de salud del sistema y exposición de métricas Prometheus.

SOLID - SRP:
Expone únicamente endpoints operativos (/health y /metrics) sin lógica de negocio.
"""

from fastapi import APIRouter, Depends, Response
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_db

router = APIRouter(tags=["Observability & Health"])


@router.get("/health", summary="Verificar estado de la API y PostgreSQL")
def health_check(db: Session = Depends(get_db)) -> dict[str, str]:
    """Ejecuta una consulta mínima en PostgreSQL para confirmar conectividad."""
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


@router.get("/metrics", summary="Métricas en formato Prometheus", include_in_schema=True)
def prometheus_metrics() -> Response:
    """Expone métricas HTTP, de errores y de movimientos para Prometheus."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
