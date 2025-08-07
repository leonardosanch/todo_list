from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models import Tarea, EstadoTarea, PrioridadTarea
from app.repositories.base_repository import BaseRepository


class TareaRepository(BaseRepository[Tarea]):
    def __init__(self, db: AsyncSession):
        super().__init__(Tarea, db)

    async def get_by_lista_id(
        self,
        lista_id: int,
        estado: Optional[EstadoTarea] = None,
        prioridad: Optional[PrioridadTarea] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Tarea]:
        """Obtener tareas de una lista con filtros opcionales"""
        query = select(Tarea).where(Tarea.lista_id == lista_id)

        # Aplicar filtros si se proporcionan
        if estado:
            query = query.where(Tarea.estado == estado)
        if prioridad:
            query = query.where(Tarea.prioridad == prioridad)

        query = query.offset(skip).limit(limit)

        result = await self.db.execute(query)
        return result.scalars().all()

    async def update_estado(
        self, id: int, nuevo_estado: EstadoTarea
    ) -> Optional[Tarea]:
        """Cambiar estado de una tarea (REQUERIMIENTO específico)"""
        return await self.update(id, {"estado": nuevo_estado})

    async def get_by_usuario_id(self, usuario_id: int) -> List[Tarea]:
        """Obtener tareas asignadas a un usuario (bonus)"""
        result = await self.db.execute(
            select(Tarea).where(Tarea.usuario_id == usuario_id)
        )
        return result.scalars().all()
