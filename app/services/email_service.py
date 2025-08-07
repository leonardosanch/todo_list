from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.user_repository import UsuarioRepository
from app.repositories.task_repository import TareaRepository
from app.repositories.task_list_repository import ListaTareaRepository
from app.core.email import (
    create_invitation_email,
    create_task_completion_email,
    create_list_summary_email,
    send_email_async,
)
from app.core.exceptions import NotFoundException


class EmailService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.user_repository = UsuarioRepository(db)
        self.task_repository = TareaRepository(db)
        self.list_repository = ListaTareaRepository(db)

    async def send_task_invitation(self, task_id: int, user_id: int) -> bool:
        """
        Enviar email de invitación cuando se asigna una tarea
        """
        # Obtener datos de la tarea
        task = await self.task_repository.get(task_id)
        if not task:
            raise NotFoundException("Tarea", task_id)

        # Obtener datos del usuario
        user = await self.user_repository.get(user_id)
        if not user:
            raise NotFoundException("Usuario", user_id)

        # Obtener datos de la lista
        lista = await self.list_repository.get(task.lista_id)
        if not lista:
            raise NotFoundException("Lista", task.lista_id)

        # Crear email
        message = create_invitation_email(
            to_email=user.email, task_title=task.titulo, list_name=lista.nombre
        )

        # Enviar email
        success = await send_email_async(message)

        # Log del envío (en producción sería un logger real)
        if success:
            print(
                f"📧 Email de invitación enviado a {user.email} para tarea '{task.titulo}'"
            )
        else:
            print(f"❌ Error enviando email a {user.email}")

        return success

    async def send_task_completion_notification(self, task_id: int) -> bool:
        """
        Enviar notificación cuando se completa una tarea
        """
        # Obtener datos de la tarea
        task = await self.task_repository.get(task_id)
        if not task:
            raise NotFoundException("Tarea", task_id)

        # Si la tarea no está asignada, no enviar email
        if not task.usuario_id:
            return True

        # Obtener datos del usuario asignado
        user = await self.user_repository.get(task.usuario_id)
        if not user:
            return False

        # Obtener datos de la lista
        lista = await self.list_repository.get(task.lista_id)
        if not lista:
            return False

        # Crear email
        message = create_task_completion_email(
            to_email=user.email, task_title=task.titulo, list_name=lista.nombre
        )

        # Enviar email
        success = await send_email_async(message)

        # Log del envío
        if success:
            print(
                f"📧 Email de completitud enviado a {user.email} para tarea '{task.titulo}'"
            )
        else:
            print(f"❌ Error enviando email a {user.email}")

        return success

    async def send_list_summary(self, list_id: int, user_email: str) -> bool:
        """
        Enviar resumen de lista con porcentaje de completitud
        """
        # Obtener lista con porcentaje
        list_data = await self.list_repository.get_with_completion_percentage(list_id)
        if not list_data:
            raise NotFoundException("Lista", list_id)

        lista = list_data["lista"]
        porcentaje = list_data["porcentaje_completitud"]

        # Crear email
        message = create_list_summary_email(
            to_email=user_email,
            list_name=lista.nombre,
            completion_percentage=porcentaje,
        )

        # Enviar email
        success = await send_email_async(message)

        # Log del envío
        if success:
            print(f"📧 Resumen de lista '{lista.nombre}' enviado a {user_email}")
        else:
            print(f"❌ Error enviando resumen a {user_email}")

        return success

    async def notify_task_assignment(self, task_id: int, assigned_user_id: int) -> bool:
        """
        Wrapper para envío de invitación (alias más semántico)
        """
        return await self.send_task_invitation(task_id, assigned_user_id)

    async def simulate_bulk_notifications(self, list_id: int) -> dict:
        """
        Simular envío masivo de notificaciones para una lista
        Útil para demostrar la funcionalidad
        """
        # Obtener todas las tareas de la lista
        tasks = await self.task_repository.get_by_lista_id(list_id)

        notifications_sent = 0
        notifications_failed = 0

        for task in tasks:
            if task.usuario_id:  # Solo si tiene usuario asignado
                success = await self.send_task_invitation(task.id, task.usuario_id)
                if success:
                    notifications_sent += 1
                else:
                    notifications_failed += 1

        return {
            "total_tasks": len(tasks),
            "notifications_sent": notifications_sent,
            "notifications_failed": notifications_failed,
            "success_rate": f"{(notifications_sent / max(len(tasks), 1)) * 100:.1f}%",
        }
