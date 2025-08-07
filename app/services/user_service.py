from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.user_repository import UsuarioRepository
from app.repositories.task_repository import TareaRepository
from app.schemas.user import UsuarioCreate, UsuarioUpdate, UsuarioResponse
from app.schemas.task import TareaResponse
from app.core.security import get_password_hash
from app.core.exceptions import NotFoundException, DuplicateException


class UsuarioService:
    def __init__(self, db: AsyncSession):
        self.user_repository = UsuarioRepository(db)
        self.task_repository = TareaRepository(db)

    async def create_usuario(self, usuario_data: UsuarioCreate) -> UsuarioResponse:
        """Crear nuevo usuario"""

        # Verificar email único
        existing_email = await self.user_repository.get_by_email(usuario_data.email)
        if existing_email:
            raise DuplicateException("Email ya está registrado")

        # Verificar username único
        existing_username = await self.user_repository.get_by_username(
            usuario_data.nombre_usuario
        )
        if existing_username:
            raise DuplicateException("Nombre de usuario ya está en uso")

        # Preparar datos con password hasheado
        user_dict = usuario_data.model_dump()
        user_dict["password_hash"] = get_password_hash(user_dict.pop("password"))
        user_dict["activo"] = True

        # Crear usuario
        new_user = await self.user_repository.create_user(user_dict)
        return UsuarioResponse(**new_user.__dict__)

    async def get_usuario(self, usuario_id: int) -> Optional[UsuarioResponse]:
        """Obtener usuario por ID"""
        user = await self.user_repository.get(usuario_id)
        if not user:
            return None
        return UsuarioResponse(**user.__dict__)

    async def get_usuario_by_email(self, email: str) -> Optional[UsuarioResponse]:
        """Obtener usuario por email"""
        user = await self.user_repository.get_by_email(email)
        if not user:
            return None
        return UsuarioResponse(**user.__dict__)

    async def get_all_usuarios(
        self, skip: int = 0, limit: int = 100, activos_only: bool = True
    ) -> List[UsuarioResponse]:
        """Obtener todos los usuarios"""
        users = await self.user_repository.get_all(skip=skip, limit=limit)

        # Filtrar solo activos si se requiere
        if activos_only:
            users = [user for user in users if user.activo]

        return [UsuarioResponse(**user.__dict__) for user in users]

    async def update_usuario(
        self, usuario_id: int, usuario_data: UsuarioUpdate
    ) -> Optional[UsuarioResponse]:
        """Actualizar usuario"""

        # Verificar que el usuario existe
        existing_user = await self.user_repository.get(usuario_id)
        if not existing_user:
            raise NotFoundException("Usuario", usuario_id)

        update_dict = usuario_data.model_dump(exclude_unset=True)

        # Verificar email único si se está actualizando
        if "email" in update_dict and update_dict["email"] != existing_user.email:
            existing_email = await self.user_repository.get_by_email(
                update_dict["email"]
            )
            if existing_email and existing_email.id != usuario_id:
                raise DuplicateException("Email ya está registrado")

        # Verificar username único si se está actualizando
        if (
            "nombre_usuario" in update_dict
            and update_dict["nombre_usuario"] != existing_user.nombre_usuario
        ):
            existing_username = await self.user_repository.get_by_username(
                update_dict["nombre_usuario"]
            )
            if existing_username and existing_username.id != usuario_id:
                raise DuplicateException("Nombre de usuario ya está en uso")

        # Actualizar usuario
        updated_user = await self.user_repository.update(usuario_id, update_dict)
        if not updated_user:
            return None

        return UsuarioResponse(**updated_user.__dict__)

    async def activate_usuario(self, usuario_id: int) -> Optional[UsuarioResponse]:
        """Activar usuario"""
        user = await self.user_repository.activate_user(usuario_id)
        if not user:
            raise NotFoundException("Usuario", usuario_id)
        return UsuarioResponse(**user.__dict__)

    async def deactivate_usuario(self, usuario_id: int) -> Optional[UsuarioResponse]:
        """Desactivar usuario"""
        user = await self.user_repository.deactivate_user(usuario_id)
        if not user:
            raise NotFoundException("Usuario", usuario_id)
        return UsuarioResponse(**user.__dict__)

    async def delete_usuario(self, usuario_id: int) -> bool:
        """Eliminar usuario (soft delete - desactivar)"""
        user = await self.deactivate_usuario(usuario_id)
        return user is not None

    async def get_tareas_asignadas(self, usuario_id: int) -> List[TareaResponse]:
        """Obtener todas las tareas asignadas a un usuario"""

        # Verificar que el usuario existe
        user = await self.user_repository.get(usuario_id)
        if not user:
            raise NotFoundException("Usuario", usuario_id)

        # Obtener tareas asignadas
        tasks = await self.task_repository.get_by_usuario_id(usuario_id)
        return [TareaResponse(**task.__dict__) for task in tasks]

    async def get_usuario_stats(self, usuario_id: int) -> dict:
        """Obtener estadísticas de un usuario"""

        # Verificar que el usuario existe
        user = await self.user_repository.get(usuario_id)
        if not user:
            raise NotFoundException("Usuario", usuario_id)

        # Obtener tareas asignadas
        tasks = await self.task_repository.get_by_usuario_id(usuario_id)

        # Calcular estadísticas
        total_tasks = len(tasks)
        completed_tasks = len(
            [task for task in tasks if task.estado.value == "completada"]
        )
        pending_tasks = len(
            [task for task in tasks if task.estado.value == "pendiente"]
        )
        in_progress_tasks = len(
            [task for task in tasks if task.estado.value == "en_progreso"]
        )

        completion_rate = (
            (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        )

        return {
            "user_id": usuario_id,
            "username": user.nombre_usuario,
            "email": user.email,
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "pending_tasks": pending_tasks,
            "in_progress_tasks": in_progress_tasks,
            "completion_rate": round(completion_rate, 2),
            "is_active": user.activo,
        }

    async def search_usuarios(
        self, query: str, limit: int = 50
    ) -> List[UsuarioResponse]:
        """Buscar usuarios por email o nombre de usuario"""
        users = await self.user_repository.get_all(limit=limit)

        # Filtro simple por email o nombre de usuario
        query_lower = query.lower()
        filtered_users = [
            user
            for user in users
            if (
                query_lower in user.email.lower()
                or query_lower in user.nombre_usuario.lower()
            )
            and user.activo
        ]

        return [UsuarioResponse(**user.__dict__) for user in filtered_users]
