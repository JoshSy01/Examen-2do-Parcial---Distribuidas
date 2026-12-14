"""
Configuración centralizada de la aplicación mediante variables de entorno.

SOLID - SRP:
Este módulo tiene una única responsabilidad: cargar, validar y exponer
las variables de configuración sin mezclar lógica de negocio ni acceso a datos.
"""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración tipada de Inventory Manager."""

    # Aplicación
    APP_NAME: str = "Inventory Manager API"
    APP_ENV: str = "development"
    API_V1_PREFIX: str = "/api/v1"
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:8080"

    # Base de datos PostgreSQL (psycopg v3)
    POSTGRES_USER: str = "inventory_user"
    POSTGRES_PASSWORD: str = "inventory_pass"
    POSTGRES_DB: str = "inventory_db"
    POSTGRES_HOST: str = "database"
    POSTGRES_PORT: int = 5432
    DATABASE_URL: str | None = None

    # Keycloak (OIDC / JWT)
    KEYCLOAK_REALM: str = "inventory-realm"
    KEYCLOAK_CLIENT_ID: str = "inventory-frontend"
    KEYCLOAK_INTERNAL_URL: str = "http://keycloak:8080"
    KEYCLOAK_PUBLIC_URL: str = "http://localhost:8081"
    # Permite desactivar validación remota en pruebas unitarias controladas si se inyecta un mock
    AUTH_DISABLED_FOR_TESTS: bool = False

    # Observabilidad (Pydantic Logfire)
    LOGFIRE_TOKEN: str | None = None
    LOGFIRE_SERVICE_NAME: str = "inventory-backend"
    LOGFIRE_ENVIRONMENT: str = "development"
    LOGFIRE_SEND_TO_LOGFIRE: str = "if-token-present"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def sqlalchemy_database_url(self) -> str:
        """Construye la URL de conexión SQLAlchemy usando el driver psycopg v3."""
        if self.DATABASE_URL:
            return self.DATABASE_URL
        return (
            f"postgresql+psycopg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    @property
    def cors_origins_list(self) -> list[str]:
        """Devuelve la lista de orígenes permitidos para CORS."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]

    @property
    def keycloak_jwks_url(self) -> str:
        """Endpoint interno para obtener las llaves públicas JWKS de Keycloak."""
        return (
            f"{self.KEYCLOAK_INTERNAL_URL}/realms/{self.KEYCLOAK_REALM}"
            "/protocol/openid-connect/certs"
        )

    @property
    def keycloak_issuer(self) -> str:
        """Issuer (`iss`) esperado en los tokens JWT emitidos por Keycloak al navegador."""
        return f"{self.KEYCLOAK_PUBLIC_URL}/realms/{self.KEYCLOAK_REALM}"


@lru_cache
def get_settings() -> Settings:
    """Retorna una instancia cacheada de Settings."""
    return Settings()
