from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.task_list_repository import ListaTareaRepository
from app.schemas.task_list import ListaTareaCreate, ListaTareaUpdate, ListaTareaResponse
from app.core.exceptions import NotFoundException


class ListaTareaService:
    def __init__(self, db: AsyncSession):
        self.repository = ListaTareaRepository(db)

    async def create_lista(self, lista_data: ListaTareaCreate) -> ListaTareaResponse:
        """Crear nueva lista de tareas"""
        lista_dict = lista_data.model_dump()
        lista_db = await self.repository.create(lista_dict)

        # Retornar con porcentaje inicial 0
        return ListaTareaResponse(**lista_db.__dict__, porcentaje_completitud=0.0)

    async def get_lista(self, lista_id: int) -> Optional[ListaTareaResponse]:
        """Obtener lista con porcentaje de completitud"""
        result = await self.repository.get_with_completion_percentage(lista_id)

        if not result:
            return None

        lista = result["lista"]
        porcentaje = result["porcentaje_completitud"]

        return ListaTareaResponse(**lista.__dict__, porcentaje_completitud=porcentaje)

    async def get_all_listas(
        self, skip: int = 0, limit: int = 100
    ) -> List[ListaTareaResponse]:
        """Obtener todas las listas con porcentaje"""
        results = await self.repository.get_all_with_completion_percentage(skip, limit)

        return [
            ListaTareaResponse(
                **result["lista"].__dict__,
                porcentaje_completitud=result["porcentaje_completitud"]
            )
            for result in results
        ]

    async def update_lista(
        self, lista_id: int, lista_data: ListaTareaUpdate
    ) -> Optional[ListaTareaResponse]:
        """Actualizar lista"""
        update_dict = lista_data.model_dump(exclude_unset=True)
        if not update_dict:
            return await self.get_lista(lista_id)

        await self.repository.update(lista_id, update_dict)
        return await self.get_lista(lista_id)

    async def delete_lista(self, lista_id: int) -> bool:
        """Eliminar lista"""
        return await self.repository.delete(lista_id)
