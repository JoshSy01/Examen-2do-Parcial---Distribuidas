"""
Seguridad, validación de tokens JWT de Keycloak y control de acceso RBAC.

SOLID - SRP:
Gestiona únicamente la verificación criptográfica de tokens OIDC emitidos
por Keycloak y la extracción de roles del usuario autenticado.
"""

from dataclasses import dataclass
from functools import lru_cache
from typing import Callable

import jwt
import logfire
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient

from app.core.config import get_settings
from app.core.exceptions import AuthenticationException, AuthorizationException

bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class CurrentUser:
    """Representa al usuario autenticado extraído del JWT de Keycloak."""

    sub: str
    username: str
    roles: set[str]

    @property
    def actor_label(self) -> str:
        """Identificador legible y trazable para auditoría de movimientos."""
        return self.username or self.sub


@lru_cache
def get_jwk_client(jwks_url: str) -> PyJWKClient:
    """Cliente cacheado para consultar las llaves públicas JWKS de Keycloak."""
    return PyJWKClient(jwks_url, cache_keys=True, lifespan=300)


def decode_keycloak_token(token: str) -> CurrentUser:
    """
    Valida la firma RS256, expiración e issuer del token JWT contra Keycloak.
    Nunca registra ni expone el token en claro en los logs ni en errores.
    """
    settings = get_settings()
    try:
        jwk_client = get_jwk_client(settings.keycloak_jwks_url)
        signing_key = jwk_client.get_signing_key_from_jwt(token)

        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            issuer=settings.keycloak_issuer,
            options={"verify_aud": False},
        )
    except jwt.ExpiredSignatureError as exc:
        logfire.warn("Authentication failed: expired JWT token")
        raise AuthenticationException("Tu sesión ha expirado. Inicia sesión nuevamente.") from exc
    except jwt.InvalidIssuerError as exc:
        logfire.warn("Authentication failed: invalid JWT issuer")
        raise AuthenticationException("Token emitido por un proveedor no autorizado.") from exc
    except jwt.PyJWTError as exc:
        logfire.warn("Authentication failed: invalid JWT signature or format")
        raise AuthenticationException("Token de autenticación inválido.") from exc
    except Exception as exc:
        logfire.error("Unexpected error validating JWT against Keycloak JWKS")
        raise AuthenticationException("No fue posible verificar la identidad con Keycloak.") from exc

    sub = str(payload.get("sub") or payload.get("preferred_username") or "")
    username = str(payload.get("preferred_username") or sub)
    if not sub:
        raise AuthenticationException("El token no contiene identificador de usuario.")

    # Extraer roles de realm_access y resource_access (Keycloak)
    realm_roles = set(payload.get("realm_access", {}).get("roles", []))
    client_roles = set(
        payload.get("resource_access", {})
        .get(settings.KEYCLOAK_CLIENT_ID, {})
        .get("roles", [])
    )
    roles = realm_roles | client_roles

    return CurrentUser(sub=sub, username=username, roles=roles)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> CurrentUser:
    """Dependencia FastAPI que exige un Bearer token válido."""
    if credentials is None or credentials.scheme.lower() != "bearer" or not credentials.credentials:
        logfire.warn("Authentication failed: missing Authorization Bearer header")
        raise AuthenticationException("Se requiere un token de autenticación válido.")

    return decode_keycloak_token(credentials.credentials)


def require_roles(*allowed_roles: str) -> Callable[[CurrentUser], CurrentUser]:
    """
    Fábrica de dependencias para RBAC en el backend.
    Verifica que el usuario autenticado posea al menos uno de los roles permitidos.
    """

    def role_checker(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
        if not any(role in user.roles for role in allowed_roles):
            logfire.warn(
                "Authorization denied for user {username}",
                username=user.username,
                required_roles=list(allowed_roles),
                user_roles=sorted(user.roles),
            )
            raise AuthorizationException(
                f"Acceso denegado. Se requiere rol: {', '.join(allowed_roles)}."
            )
        return user

    return role_checker
