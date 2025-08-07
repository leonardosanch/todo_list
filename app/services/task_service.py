from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.task_repository import TareaRepository
from app.schemas.task import TareaCreate, TareaUpdate, TareaResponse, TareaFiltros
from app.db.models import EstadoTarea, PrioridadTarea


class TareaService:
    def __init__(self, db: AsyncSession):
        self.repository = TareaRepository(db)

    async def create_tarea(self, tarea_data: TareaCreate) -> TareaResponse:
        """Crear nueva tarea"""
        tarea_dict = tarea_data.model_dump()
        tarea_db = await self.repository.create(tarea_dict)
        return TareaResponse(**tarea_db.__dict__)

    async def get_tarea(self, tarea_id: int) -> Optional[TareaResponse]:
        """Obtener tarea por ID"""
        tarea = await self.repository.get(tarea_id)
        if not tarea:
            return None
        return TareaResponse(**tarea.__dict__)

    async def get_tareas_by_lista(
        self,
        lista_id: int,
        filtros: Optional[TareaFiltros] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[TareaResponse]:
        """Obtener tareas de una lista con filtros (REQUERIMIENTO)"""
        estado = filtros.estado if filtros else None
        prioridad = filtros.prioridad if filtros else None

        tareas = await self.repository.get_by_lista_id(
            lista_id=lista_id,
            estado=estado,
            prioridad=prioridad,
            skip=skip,
            limit=limit,
        )

        return [TareaResponse(**tarea.__dict__) for tarea in tareas]

    async def update_tarea(
        self, tarea_id: int, tarea_data: TareaUpdate
    ) -> Optional[TareaResponse]:
        """Actualizar tarea"""
        update_dict = tarea_data.model_dump(exclude_unset=True)
        if not update_dict:
            return await self.get_tarea(tarea_id)

        tarea = await self.repository.update(tarea_id, update_dict)
        if not tarea:
            return None
        return TareaResponse(**tarea.__dict__)

    async def cambiar_estado_tarea(
        self, tarea_id: int, nuevo_estado: EstadoTarea
    ) -> Optional[TareaResponse]:
        """Cambiar estado de una tarea (REQUERIMIENTO específico)"""
        tarea = await self.repository.update_estado(tarea_id, nuevo_estado)
        if not tarea:
            return None
        return TareaResponse(**tarea.__dict__)

    async def asignar_tarea(
        self, tarea_id: int, usuario_id: int
    ) -> Optional[TareaResponse]:
        """Asignar tarea a usuario (bonus)"""
        tarea = await self.repository.update(tarea_id, {"usuario_id": usuario_id})
        if not tarea:
            return None
        return TareaResponse(**tarea.__dict__)

    async def delete_tarea(self, tarea_id: int) -> bool:
        """Eliminar tarea"""
        return await self.repository.delete(tarea_id)
