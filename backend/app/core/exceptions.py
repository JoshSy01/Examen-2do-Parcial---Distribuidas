"""
Excepciones personalizadas de dominio y aplicación.

SOLID - SRP:
Centraliza las excepciones de negocio para desacoplar las reglas del dominio
de los códigos de respuesta HTTP específicos de FastAPI.
"""


class AppException(Exception):
    """Excepción base controlada de la aplicación."""

    def __init__(
        self,
        message: str,
        status_code: int = 400,
        error_code: str = "APP_ERROR",
    ) -> None:
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(message)


class ProductNotFoundException(AppException):
    """Se lanza cuando el producto solicitado no existe (HTTP 404)."""

    def __init__(self, product_id: int | str) -> None:
        super().__init__(
            message=f"El producto con identificador '{product_id}' no existe.",
            status_code=404,
            error_code="PRODUCT_NOT_FOUND",
        )


class DuplicateProductException(AppException):
    """Se lanza al intentar registrar o renombrar un producto con nombre duplicado (HTTP 409)."""

    def __init__(self, name: str) -> None:
        super().__init__(
            message=f"Ya existe un producto registrado con el nombre '{name}'.",
            status_code=409,
            error_code="DUPLICATE_PRODUCT",
        )


class InsufficientStockException(AppException):
    """Se lanza cuando una salida supera el stock disponible (HTTP 409)."""

    def __init__(self, product_name: str, available: int, requested: int) -> None:
        super().__init__(
            message=(
                f"Stock insuficiente para '{product_name}'. "
                f"Disponible: {available}, solicitado: {requested}."
            ),
            status_code=409,
            error_code="INSUFFICIENT_STOCK",
        )


class InvalidQuantityException(AppException):
    """Se lanza cuando la cantidad de movimiento es <= 0 (HTTP 400)."""

    def __init__(self, quantity: int) -> None:
        super().__init__(
            message=f"La cantidad debe ser mayor a cero (valor recibido: {quantity}).",
            status_code=400,
            error_code="INVALID_QUANTITY",
        )


class InvalidMovementTypeException(AppException):
    """Se lanza cuando el tipo de movimiento no es ENTRADA ni SALIDA (HTTP 400)."""

    def __init__(self, movement_type: str) -> None:
        super().__init__(
            message=f"Tipo de movimiento inválido: '{movement_type}'. Use 'ENTRADA' o 'SALIDA'.",
            status_code=400,
            error_code="INVALID_MOVEMENT_TYPE",
        )


class AuthenticationException(AppException):
    """Se lanza cuando falta el token JWT, es inválido o expiró (HTTP 401)."""

    def __init__(self, message: str = "No autenticado o token inválido/expirado.") -> None:
        super().__init__(
            message=message,
            status_code=401,
            error_code="UNAUTHORIZED",
        )


class AuthorizationException(AppException):
    """Se lanza cuando el usuario autenticado no posee el rol requerido (HTTP 403)."""

    def __init__(
        self,
        message: str = "No tienes permisos suficientes para realizar esta operación.",
    ) -> None:
        super().__init__(
            message=message,
            status_code=403,
            error_code="FORBIDDEN",
        )


class DatabaseConnectionException(AppException):
    """Se lanza ante fallos de conectividad con PostgreSQL (HTTP 503)."""

    def __init__(self) -> None:
        super().__init__(
            message="Error de conexión con la base de datos. Intenta nuevamente más tarde.",
            status_code=503,
            error_code="DATABASE_UNAVAILABLE",
        )
