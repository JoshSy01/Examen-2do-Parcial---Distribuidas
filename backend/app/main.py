"""
Punto de entrada principal de la API FastAPI - Inventory Manager.

Integra:
- Configuración de CORS para Vue.js.
- Middleware de observabilidad (logs estructurados y métricas Prometheus).
- Instrumentación de Pydantic Logfire (FastAPI + SQLAlchemy).
- Manejadores globales de excepciones.
- Routers de salud, productos, movimientos y dashboard.
"""

import time
import logfire
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.api.routers import dashboard, health, movements, products
from app.core.config import get_settings
from app.core.database import engine
from app.core.exception_handlers import register_exception_handlers
from app.observability.logfire_config import configure_observability
from app.observability.metrics import HTTP_REQUEST_DURATION_SECONDS, HTTP_REQUESTS_TOTAL

settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description=(
        "API REST para Gestión de Inventario con Arquitectura en Capas, "
        "Principios SOLID, Transacciones ACID en PostgreSQL, Keycloak RBAC y Logfire."
    ),
)

# Configurar CORS para permitir solicitudes desde el frontend Vue.js
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializar observabilidad con Logfire (FastAPI + SQLAlchemy)
configure_observability(app=app, engine=engine)

# Registrar manejadores globales de excepciones
register_exception_handlers(app)


@app.middleware("http")
async def observability_middleware(request: Request, call_next):
    """Registra inicio/fin de solicitudes y alimenta métricas de latencia y conteo."""
    start = time.perf_counter()
    path = request.url.path
    method = request.method

    if path not in ("/health", "/metrics"):
        logfire.info("HTTP request started: {method} {path}", method=method, path=path)

    response = await call_next(request)
    duration = time.perf_counter() - start

    HTTP_REQUESTS_TOTAL.labels(
        method=method,
        path=path,
        status_code=str(response.status_code),
    ).inc()
    HTTP_REQUEST_DURATION_SECONDS.labels(method=method, path=path).observe(duration)

    if path not in ("/health", "/metrics"):
        logfire.info(
            "HTTP request completed: {method} {path} -> {status_code}",
            method=method,
            path=path,
            status_code=response.status_code,
            duration_ms=round(duration * 1000, 2),
        )

    return response


# Routers operativos (/health y /metrics en raíz)
app.include_router(health.router)

# Routers de negocio (/api/v1/...)
app.include_router(dashboard.router, prefix=settings.API_V1_PREFIX)
app.include_router(products.router, prefix=settings.API_V1_PREFIX)
app.include_router(movements.router, prefix=settings.API_V1_PREFIX)
