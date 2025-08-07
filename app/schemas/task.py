from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from app.db.models import EstadoTarea, PrioridadTarea


class TareaBase(BaseModel):
    titulo: str = Field(..., min_length=1, max_length=200)
    descripcion: Optional[str] = Field(None, max_length=1000)
    estado: EstadoTarea = EstadoTarea.pendiente
    prioridad: PrioridadTarea = PrioridadTarea.media


class TareaCreate(TareaBase):
    lista_id: int
    usuario_id: Optional[int] = None  # Bonus: asignación


class TareaUpdate(BaseModel):
    titulo: Optional[str] = Field(None, min_length=1, max_length=200)
    descripcion: Optional[str] = None
    estado: Optional[EstadoTarea] = None  # REQUERIMIENTO: cambiar estado
    prioridad: Optional[PrioridadTarea] = None
    usuario_id: Optional[int] = None


class TareaResponse(TareaBase):
    id: int
    lista_id: int
    usuario_id: Optional[int] = None
    fecha_creacion: datetime
    fecha_actualizacion: datetime

    model_config = {"from_attributes": True}


# Schema para filtros (REQUERIMIENTO específico)
class TareaFiltros(BaseModel):
    estado: Optional[EstadoTarea] = None
    prioridad: Optional[PrioridadTarea] = None
