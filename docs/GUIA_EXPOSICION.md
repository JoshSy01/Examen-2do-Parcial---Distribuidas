# Guía de Exposición (Máximo 15 Minutos) — Inventory Manager

Planificación paso a paso con comandos y operaciones exactas para defender el proyecto.

---

## 1. Presentación del problema y funcionalidades (1 min)
- **Problema**: Las pequeñas bodegas suelen llevar inventarios en hojas de cálculo propensas a errores, sin control de concurrencia, sin trazabilidad de quién modificó el stock y sin control de roles.
- **Solución**: **Inventory Manager**, aplicación web con autenticación centralizada (Keycloak), transacciones ACID en PostgreSQL, arquitectura limpia SOLID y observabilidad completa con Logfire.

---

## 2. Arquitectura y tecnologías (2 min)
- Mostrar el diagrama de flujo:
  `Vue.js 3 (PKCE) → FastAPI (Routers → Services → Repositories) → PostgreSQL`
  con **Keycloak** para OIDC/JWT y **Pydantic Logfire** para trazas/logs/métricas.
- Mencionar que las contraseñas nunca se guardan en la base de datos del inventario; solo se almacena el identificador del usuario autenticado en Keycloak.

---

## 3. Levantamiento de Docker y verificación de contenedores (1 min)
```bash
docker compose ps
```
Mostrar los 4 servicios activos (`inventory-postgres`, `inventory-keycloak`, `inventory-backend`, `inventory-frontend`) y verificar salud:
- Abrir `http://localhost:8000/health` (`{"status":"ok","database":"connected"}`).
- Abrir `http://localhost:8000/docs` (Swagger UI).

---

## 4. Demostración de autenticación y roles (2 min)
1. Abrir `http://localhost:5173`.
2. Iniciar sesión con `operador` / `operador123` (redirige a Keycloak con Authorization Code + PKCE).
3. Mostrar que la interfaz oculta "Nuevo Producto", "Editar" y "Eliminar".
4. **Prueba de seguridad real en backend**: intentar crear un producto vía Swagger o `curl` con el token de `operador` → FastAPI responde **403 Forbidden**.
5. Cerrar sesión e iniciar sesión con `admin` / `admin123`.

---

## 5. Demostración de CRUD y movimientos de inventario (2 min)
1. Con `admin`, ir a **+ Nuevo Producto** y registrar `"Monitor Dell 24"` (precio `250`, stock `10`, mínimo `3`).
2. Ir a **Entradas y Salidas**, registrar una **ENTRADA** de `5` unidades (stock sube a `15`) y luego una **SALIDA** de `3` unidades (stock baja a `12`).
3. Ir a **Historial** y **Dashboard** para mostrar la trazabilidad (`admin`, fecha, tipo, observación).

---

## 6. Demostración de propiedades ACID y excepciones (3 min)
1. **Consistencia + Excepción 409**: intentar una salida de `50` unidades desde la UI → muestra notificación clara de stock insuficiente y el stock sigue en `12`.
2. **Atomicidad (Rollback)**: ejecutar desde Swagger (`POST /api/v1/movements?simulate_error=true`) o `curl` → devuelve `500` y el stock sigue intacto en `12`.
3. **Aislamiento (Concurrencia) + Pytest**:
   ```bash
   docker compose exec backend pytest -v
   ```
   Señalar `test_concurrent_exits_prevent_overselling` (5 hilos simultáneos usando `SELECT FOR UPDATE`).
4. **Durabilidad**: explicar el volumen `inventory_postgres_data` (opcional: `docker compose restart database` y recargar).

---

## 7. Demostración de logs, métricas y trazas en Logfire (2 min)
1. Abrir **Logfire** (`https://logfire-us.pydantic.dev/josh-sy01/starter-project`).
2. Mostrar una traza reciente de `POST /api/v1/movements` expandiendo:
   - Solicitud HTTP FastAPI → span `inventory.register_movement` → consultas SQLAlchemy a PostgreSQL.
3. Abrir `http://localhost:8000/metrics` para mostrar los contadores Prometheus (`inventory_http_requests_total`, `inventory_movements_total`, `inventory_errors_total`).

---

## 8. Explicación de SOLID y conclusiones (2 min)
Apoyarse en [DOCUMENTACION_SOLID.md](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/docs/DOCUMENTACION_SOLID.md):
- **S**: `ProductService` vs `ProductRepository` vs `MovementService`.
- **O**: `MovementOperationStrategy` (`ENTRADA`, `SALIDA`) extensible sin tocar `MovementService`.
- **L**: `SQLAlchemyProductRepository` sustituible por `InMemoryProductRepository`.
- **I**: `ProductReader` / `ProductWriter` segregados (`DashboardService` solo usa lectura).
- **D**: Servicios dependen de abstracciones inyectadas desde `dependencies.py`.
