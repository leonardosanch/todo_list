from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.db.models import ListaTarea, Tarea, EstadoTarea
from app.repositories.base_repository import BaseRepository


class ListaTareaRepository(BaseRepository[ListaTarea]):
    def __init__(self, db: AsyncSession):
        super().__init__(ListaTarea, db)

    async def get_with_completion_percentage(self, id: int) -> Optional[dict]:
        """Obtener lista con porcentaje de completitud calculado"""
        query = (
            select(
                ListaTarea,
                func.count(Tarea.id).label("total_tareas"),
                func.count(Tarea.id)
                .filter(Tarea.estado == EstadoTarea.completada)
                .label("tareas_completadas"),
            )
            .outerjoin(Tarea)
            .where(ListaTarea.id == id)
            .group_by(ListaTarea.id)
        )

        result = await self.db.execute(query)
        row = result.first()

        if not row:
            return None

        lista, total_tareas, tareas_completadas = row
        porcentaje = (
            (tareas_completadas / total_tareas * 100) if total_tareas > 0 else 0
        )

        return {"lista": lista, "porcentaje_completitud": round(porcentaje, 2)}

    async def get_all_with_completion_percentage(
        self, skip: int = 0, limit: int = 100
    ) -> List[dict]:
        """Obtener todas las listas con porcentaje de completitud"""
        query = (
            select(
                ListaTarea,
                func.count(Tarea.id).label("total_tareas"),
                func.count(Tarea.id)
                .filter(Tarea.estado == EstadoTarea.completada)
                .label("tareas_completadas"),
            )
            .outerjoin(Tarea)
            .group_by(ListaTarea.id)
            .offset(skip)
            .limit(limit)
        )

        result = await self.db.execute(query)
        rows = result.all()

        listas_con_porcentaje = []
        for lista, total_tareas, tareas_completadas in rows:
            porcentaje = (
                (tareas_completadas / total_tareas * 100) if total_tareas > 0 else 0
            )
            listas_con_porcentaje.append(
                {"lista": lista, "porcentaje_completitud": round(porcentaje, 2)}
            )

        return listas_con_porcentaje
