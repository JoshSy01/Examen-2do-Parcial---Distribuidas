"""
Métricas de aplicación con Prometheus Client (complemento de OpenTelemetry/Logfire).

Registra:
- Cantidad total de solicitudes HTTP por método, ruta y código de estado.
- Latencia de solicitudes HTTP.
- Cantidad de errores por código de error.
- Cantidad y duración de operaciones de inventario (ENTRADA / SALIDA).
"""

from prometheus_client import Counter, Histogram

HTTP_REQUESTS_TOTAL = Counter(
    "inventory_http_requests_total",
    "Total de solicitudes HTTP procesadas",
    ["method", "path", "status_code"],
)

HTTP_REQUEST_DURATION_SECONDS = Histogram(
    "inventory_http_request_duration_seconds",
    "Duración de solicitudes HTTP en segundos",
    ["method", "path"],
)

ERRORS_TOTAL = Counter(
    "inventory_errors_total",
    "Total de errores de negocio, autenticación o servidor",
    ["error_code", "status_code"],
)

INVENTORY_MOVEMENTS_TOTAL = Counter(
    "inventory_movements_total",
    "Total de movimientos de inventario registrados",
    ["movement_type"],
)

MOVEMENT_DURATION_SECONDS = Histogram(
    "inventory_movement_duration_seconds",
    "Duración del registro transaccional de movimientos en segundos",
    ["movement_type"],
)
