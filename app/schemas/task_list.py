from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class ListaTareaBase(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=200)
    descripcion: Optional[str] = Field(None, max_length=1000)


class ListaTareaCreate(ListaTareaBase):
    pass


class ListaTareaUpdate(BaseModel):
    nombre: Optional[str] = Field(None, min_length=1, max_length=200)
    descripcion: Optional[str] = Field(None, max_length=1000)


class ListaTareaResponse(ListaTareaBase):
    id: int
    fecha_creacion: datetime
    fecha_actualizacion: datetime
    porcentaje_completitud: float = Field(..., ge=0, le=100)

    model_config = {"from_attributes": True}
