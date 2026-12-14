# Observabilidad con Pydantic Logfire y OpenTelemetry — Inventory Manager

El backend implementa los **tres pilares de la observabilidad** utilizando **Pydantic Logfire** (basado en OpenTelemetry) y un endpoint **Prometheus `/metrics`**.

---

## 1. Configuración mediante variables de entorno

En `.env` (sin guardar tokens en el código fuente):
```env
LOGFIRE_TOKEN=<tu-token-de-escritura>
LOGFIRE_PROJECT_NAME=starter-project
LOGFIRE_SERVICE_NAME=inventory-backend
LOGFIRE_ENVIRONMENT=development
LOGFIRE_SEND_TO_LOGFIRE=if-token-present
```

La inicialización se realiza en [logfire_config.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/observability/logfire_config.py):
- `logfire.instrument_fastapi(app)`
- `logfire.instrument_sqlalchemy(engine=engine)`

---

## 2. Los tres pilares implementados

### A. Logs estructurados
- Inicio y finalización de cada solicitud HTTP ([main.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/main.py)).
- Creación, actualización y eliminación de productos ([product_service.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/services/product_service.py)).
- Registro de entradas y salidas de inventario ([movement_service.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/services/movement_service.py)).
- Errores de negocio, excepciones inesperadas y fallos de autenticación/autorización ([exception_handlers.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do Parcial/inventory-manager/backend/app/core/exception_handlers.py), [security.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/core/security.py)).

### B. Trazas distribuidas (Traces)
Permiten seguir la cascada completa:
`Vue.js → FastAPI → Service → Repository → PostgreSQL`
- FastAPI genera el span raíz de la petición HTTP.
- `MovementService` abre el span personalizado `inventory.register_movement`.
- SQLAlchemy instrumenta automáticamente cada consulta (`SELECT ... FOR UPDATE`, `UPDATE products`, `INSERT INTO movements`).

### C. Métricas (Metrics)
Disponibles en `http://localhost:8000/metrics` (formato Prometheus, [metrics.py](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/backend/app/observability/metrics.py)):
- `inventory_http_requests_total`
- `inventory_http_request_duration_seconds`
- `inventory_errors_total`
- `inventory_movements_total`
- `inventory_movement_duration_seconds`

---

## 3. Cómo visualizar y demostrar en exposición

1. Ingresa al proyecto en Pydantic Logfire: `https://logfire-us.pydantic.dev/josh-sy01/starter-project`.
2. Desde el frontend Vue.js, registra una **Entrada** o **Salida** de inventario.
3. En **Logfire Live View**:
   - Muestra el registro de la solicitud HTTP `POST /api/v1/movements`.
   - Expande la traza para mostrar el span `inventory.register_movement` y las sentencias SQL ejecutadas en PostgreSQL (`SELECT ... FOR UPDATE`, `UPDATE`, `INSERT`).
4. Abre `http://localhost:8000/metrics` en el navegador para mostrar en vivo los contadores e histogramas actualizados.
