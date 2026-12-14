# Inventory Manager — Sistema de Gestión de Inventario

Aplicación web full-stack para gestión de inventario diseñada con fines académicos para demostrar **Arquitectura en Capas**, **Principios SOLID**, **Propiedades ACID en PostgreSQL**, **Manejo Centralizado de Excepciones**, **Autenticación OIDC/RBAC con Keycloak**, **Observabilidad con Pydantic Logfire** y **Contenedores Docker**.

---

## Problemática que resuelve

Centraliza el control de productos, existencias y movimientos de entrada/salida de una bodega, eliminando registros manuales inconsistentes, previniendo ventas sin stock mediante bloqueos transaccionales (`SELECT FOR UPDATE`) y garantizando trazabilidad por usuario autenticado.

---

## Tecnologías utilizadas

- **Frontend**: Vue.js 3, Vite, JavaScript, Vue Router, Axios, `keycloak-js` (Authorization Code + PKCE).
- **Backend**: Python 3.12, FastAPI, SQLAlchemy 2, Pydantic v2, Psycopg 3, Alembic, PyJWT, Pytest.
- **Base de datos**: PostgreSQL 16.
- **Autenticación**: Keycloak 26 (OpenID Connect / JWT / RBAC).
- **Observabilidad**: Pydantic Logfire (OpenTelemetry para FastAPI y SQLAlchemy) + Prometheus `/metrics`.
- **Contenedores**: Docker y Docker Compose.

---

## Arquitectura

```text
Vue.js 3 (PKCE) ──JWT──▶ FastAPI (Routers → Services → Repositories) ──▶ PostgreSQL 16
       │                        │
       ▼                        ▼
   Keycloak 26          Pydantic Logfire + /metrics
```

---

## Requisitos previos

- Docker y Docker Compose v2+

---

## Configuración e instalación

1. Copia el archivo de variables de entorno:
   ```bash
   cp .env.example .env
   ```
2. Edita `.env` con tus contraseñas locales y tu `LOGFIRE_TOKEN` (opcional si solo quieres ejecución local sin envío remoto).
3. Inicia todos los servicios:
   ```bash
   docker compose up --build
   ```
4. Para detener los servicios conservando los datos de PostgreSQL:
   ```bash
   docker compose down
   ```

---

## Accesos y credenciales de demostración

- **Frontend Vue.js**: http://localhost:5173
- **Swagger UI (FastAPI)**: http://localhost:8000/docs
- **Healthcheck**: http://localhost:8000/health
- **Métricas Prometheus**: http://localhost:8000/metrics
- **Keycloak Admin Console**: http://localhost:8081 (usuario configurado en `KEYCLOAK_ADMIN` / `KEYCLOAK_ADMIN_PASSWORD`)

### Usuarios del Realm `inventory-realm` (importado automáticamente)
| Usuario | Contraseña | Rol | Permisos |
|---|---|---|---|
| `admin` | `admin123` | `ADMINISTRADOR` | CRUD completo de productos, movimientos, historial y dashboard |
| `operador` | `operador123` | `OPERADOR` | Consultar productos/dashboard/historial y registrar entradas y salidas |

---

## Ejecución de pruebas automatizadas (Pytest)

Las pruebas utilizan una base de datos independiente (`inventory_test_db`) para no alterar los datos de desarrollo:

```bash
docker compose exec backend pytest -v
```

---

## Documentación adicional

- [Principios SOLID](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/docs/DOCUMENTACION_SOLID.md)
- [Demostración ACID](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/docs/ACID_DEMO.md)
- [Observabilidad con Logfire](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/docs/OBSERVABILIDAD.md)
- [Guía de Exposición (15 min)](file:///c:/Users/justi/Documents/Universidad/Aplicaciones%20Distribuidas/Unidad%202/Examen%202do%20Parcial/inventory-manager/docs/GUIA_EXPOSICION.md)
