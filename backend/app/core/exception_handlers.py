"""
Manejadores globales de excepciones para FastAPI.

Garantizan respuestas JSON uniformes con códigos HTTP adecuados,
registran el evento en Logfire/métricas y nunca exponen contraseñas,
tokens ni detalles internos sensibles al cliente.
"""

import logfire
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, OperationalError, SQLAlchemyError

from app.core.exceptions import AppException
from app.observability.metrics import ERRORS_TOTAL


def _error_response(status_code: int, error_code: str, message: str, details=None) -> JSONResponse:
    """Construye una respuesta de error estándar y segura."""
    payload: dict = {
        "error": {
            "code": error_code,
            "message": message,
        }
    }
    if details is not None:
        payload["error"]["details"] = details
    return JSONResponse(status_code=status_code, content=payload)


def register_exception_handlers(app: FastAPI) -> None:
    """Registra todos los manejadores globales en la instancia de FastAPI."""

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
        # Excepciones de negocio esperadas (404, 409, 400, 401, 403)
        ERRORS_TOTAL.labels(error_code=exc.error_code, status_code=str(exc.status_code)).inc()
        logfire.warn(
            "Business or security exception: {error_code}",
            error_code=exc.error_code,
            status_code=exc.status_code,
            path=request.url.path,
            detail=exc.message,
        )
        return _error_response(exc.status_code, exc.error_code, exc.message)

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        # Errores de validación de Pydantic en body/query/path (422)
        ERRORS_TOTAL.labels(error_code="VALIDATION_ERROR", status_code="422").inc()
        sanitized = [
            {
                "field": ".".join(str(loc) for loc in err.get("loc", [])),
                "message": err.get("msg", "Valor inválido"),
            }
            for err in exc.errors()
        ]
        logfire.warn(
            "Request validation error on {path}",
            path=request.url.path,
            errors=sanitized,
        )
        return _error_response(
            422,
            "VALIDATION_ERROR",
            "Los datos enviados no cumplen con el formato esperado.",
            details=sanitized,
        )

    @app.exception_handler(OperationalError)
    async def db_operational_exception_handler(
        request: Request, exc: OperationalError
    ) -> JSONResponse:
        # Fallo de red o caída de PostgreSQL (no exponer DSN ni credenciales)
        ERRORS_TOTAL.labels(error_code="DATABASE_UNAVAILABLE", status_code="503").inc()
        logfire.error(
            "PostgreSQL connection error on {path}",
            path=request.url.path,
            exc_info=False,
        )
        return _error_response(
            503,
            "DATABASE_UNAVAILABLE",
            "No fue posible conectar con la base de datos PostgreSQL.",
        )

    @app.exception_handler(IntegrityError)
    async def db_integrity_exception_handler(
        request: Request, exc: IntegrityError
    ) -> JSONResponse:
        # Respaldo ante violaciones de restricciones UNIQUE o CHECK en PostgreSQL
        ERRORS_TOTAL.labels(error_code="DATABASE_INTEGRITY_ERROR", status_code="409").inc()
        logfire.warn(
            "PostgreSQL integrity constraint violated on {path}",
            path=request.url.path,
        )
        return _error_response(
            409,
            "DATABASE_INTEGRITY_ERROR",
            "La operación viola una restricción de integridad en la base de datos.",
        )

    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_exception_handler(
        request: Request, exc: SQLAlchemyError
    ) -> JSONResponse:
        ERRORS_TOTAL.labels(error_code="DATABASE_ERROR", status_code="500").inc()
        logfire.error("Unexpected SQLAlchemy error on {path}", path=request.url.path)
        return _error_response(
            500,
            "DATABASE_ERROR",
            "Ocurrió un error al procesar la operación en la base de datos.",
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        # Última línea de defensa: nunca filtrar trazas internas ni secretos al cliente
        ERRORS_TOTAL.labels(error_code="INTERNAL_SERVER_ERROR", status_code="500").inc()
        logfire.error(
            "Unhandled exception on {path}: {exc_type}",
            path=request.url.path,
            exc_type=type(exc).__name__,
        )
        return _error_response(
            500,
            "INTERNAL_SERVER_ERROR",
            "Ocurrió un error interno inesperado en el servidor.",
        )
