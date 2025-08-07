from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services.task_list_service import ListaTareaService
from app.schemas.task_list import ListaTareaCreate, ListaTareaUpdate, ListaTareaResponse

router = APIRouter(prefix="/listas", tags=["Listas de Tareas"])


@router.post(
    "/", response_model=ListaTareaResponse, status_code=status.HTTP_201_CREATED
)
async def crear_lista(lista_data: ListaTareaCreate, db: AsyncSession = Depends(get_db)):
    """Crear nueva lista de tareas"""
    service = ListaTareaService(db)
    return await service.create_lista(lista_data)


@router.get("/{lista_id}", response_model=ListaTareaResponse)
async def obtener_lista(lista_id: int, db: AsyncSession = Depends(get_db)):
    """Obtener lista por ID con porcentaje de completitud"""
    service = ListaTareaService(db)
    lista = await service.get_lista(lista_id)

    if not lista:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Lista con ID {lista_id} no encontrada",
        )

    return lista


@router.get("/", response_model=List[ListaTareaResponse])
async def obtener_listas(
    skip: int = 0, limit: int = 100, db: AsyncSession = Depends(get_db)
):
    """Obtener todas las listas con porcentaje de completitud"""
    service = ListaTareaService(db)
    return await service.get_all_listas(skip=skip, limit=limit)


@router.put("/{lista_id}", response_model=ListaTareaResponse)
async def actualizar_lista(
    lista_id: int, lista_data: ListaTareaUpdate, db: AsyncSession = Depends(get_db)
):
    """Actualizar lista de tareas"""
    service = ListaTareaService(db)
    lista = await service.update_lista(lista_id, lista_data)

    if not lista:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Lista con ID {lista_id} no encontrada",
        )

    return lista


@router.delete("/{lista_id}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_lista(lista_id: int, db: AsyncSession = Depends(get_db)):
    """Eliminar lista de tareas"""
    service = ListaTareaService(db)
    deleted = await service.delete_lista(lista_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Lista con ID {lista_id} no encontrada",
        )
