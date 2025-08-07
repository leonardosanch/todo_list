from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services.task_service import TareaService
from app.schemas.task import TareaCreate, TareaUpdate, TareaResponse, TareaFiltros
from app.db.models import EstadoTarea, PrioridadTarea

router = APIRouter(prefix="/tareas", tags=["Tareas"])


@router.post("/", response_model=TareaResponse, status_code=status.HTTP_201_CREATED)
async def crear_tarea(tarea_data: TareaCreate, db: AsyncSession = Depends(get_db)):
    """Crear nueva tarea"""
    service = TareaService(db)
    return await service.create_tarea(tarea_data)


@router.get("/{tarea_id}", response_model=TareaResponse)
async def obtener_tarea(tarea_id: int, db: AsyncSession = Depends(get_db)):
    """Obtener tarea por ID"""
    service = TareaService(db)
    tarea = await service.get_tarea(tarea_id)

    if not tarea:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarea con ID {tarea_id} no encontrada",
        )

    return tarea


@router.get("/lista/{lista_id}", response_model=List[TareaResponse])
async def obtener_tareas_por_lista(
    lista_id: int,
    estado: Optional[EstadoTarea] = Query(None, description="Filtrar por estado"),
    prioridad: Optional[PrioridadTarea] = Query(
        None, description="Filtrar por prioridad"
    ),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: AsyncSession = Depends(get_db),
):
    """Obtener tareas de una lista con filtros por estado o prioridad (REQUERIMIENTO)"""
    service = TareaService(db)
    filtros = TareaFiltros(estado=estado, prioridad=prioridad)

    return await service.get_tareas_by_lista(
        lista_id=lista_id, filtros=filtros, skip=skip, limit=limit
    )


@router.put("/{tarea_id}", response_model=TareaResponse)
async def actualizar_tarea(
    tarea_id: int, tarea_data: TareaUpdate, db: AsyncSession = Depends(get_db)
):
    """Actualizar tarea"""
    service = TareaService(db)
    tarea = await service.update_tarea(tarea_id, tarea_data)

    if not tarea:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarea con ID {tarea_id} no encontrada",
        )

    return tarea


@router.patch("/{tarea_id}/estado", response_model=TareaResponse)
async def cambiar_estado_tarea(
    tarea_id: int, nuevo_estado: EstadoTarea, db: AsyncSession = Depends(get_db)
):
    """Cambiar el estado de una tarea (REQUERIMIENTO específico)"""
    service = TareaService(db)
    tarea = await service.cambiar_estado_tarea(tarea_id, nuevo_estado)

    if not tarea:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarea con ID {tarea_id} no encontrada",
        )

    return tarea


@router.patch("/{tarea_id}/asignar/{usuario_id}", response_model=TareaResponse)
async def asignar_tarea_usuario(
    tarea_id: int, usuario_id: int, db: AsyncSession = Depends(get_db)
):
    """Asignar tarea a usuario (BONUS)"""
    service = TareaService(db)
    tarea = await service.asignar_tarea(tarea_id, usuario_id)

    if not tarea:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarea con ID {tarea_id} no encontrada",
        )

    return tarea


@router.delete("/{tarea_id}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_tarea(tarea_id: int, db: AsyncSession = Depends(get_db)):
    """Eliminar tarea"""
    service = TareaService(db)
    deleted = await service.delete_tarea(tarea_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tarea con ID {tarea_id} no encontrada",
        )
