"""Esquemas Pydantic para validación de entrada y serialización de productos."""

from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProductBase(BaseModel):
    """Campos comunes de un producto."""

    name: str = Field(..., min_length=1, max_length=150, description="Nombre único del producto")
    description: str | None = Field(default=None, max_length=1000)
    category: str = Field(..., min_length=1, max_length=100)
    price: Decimal = Field(..., gt=0, description="Precio unitario positivo")
    minimum_stock: int = Field(default=5, ge=0, description="Umbral de stock bajo")

    @field_validator("name", "category")
    @classmethod
    def strip_non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("El campo no puede estar vacío.")
        return cleaned


class ProductCreate(ProductBase):
    """Esquema para crear un nuevo producto."""

    stock: int = Field(default=0, ge=0, description="Stock inicial no negativo")


class ProductUpdate(BaseModel):
    """Esquema para actualizar parcialmente un producto existente."""

    name: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = Field(default=None, max_length=1000)
    category: str | None = Field(default=None, min_length=1, max_length=100)
    price: Decimal | None = Field(default=None, gt=0)
    stock: int | None = Field(default=None, ge=0)
    minimum_stock: int | None = Field(default=None, ge=0)

    @field_validator("name", "category")
    @classmethod
    def strip_optional(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("El campo no puede estar vacío.")
        return cleaned


class ProductResponse(BaseModel):
    """Esquema de respuesta de producto."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    category: str
    price: Decimal
    stock: int
    minimum_stock: int
    created_at: datetime
    updated_at: datetime
