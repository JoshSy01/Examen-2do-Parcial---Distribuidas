"""Esquemas Pydantic para movimientos de inventario."""

from datetime import datetime
from enum import Enum
from pydantic import BaseModel, ConfigDict, Field


class MovementType(str, Enum):
    """Tipos válidos de movimiento de inventario."""

    ENTRADA = "ENTRADA"
    SALIDA = "SALIDA"


class MovementCreate(BaseModel):
    """Esquema de entrada para registrar una entrada o salida."""

    product_id: int = Field(..., gt=0)
    movement_type: MovementType
    quantity: int = Field(..., gt=0, description="Cantidad estrictamente positiva")
    observation: str | None = Field(default=None, max_length=500)


class MovementResponse(BaseModel):
    """Esquema de respuesta de un movimiento histórico."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    product_name: str
    user_id: str
    movement_type: MovementType
    quantity: int
    observation: str | None
    created_at: datetime
