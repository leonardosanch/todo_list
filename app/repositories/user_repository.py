from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models import Usuario
from app.repositories.base_repository import BaseRepository


class UsuarioRepository(BaseRepository[Usuario]):
    def __init__(self, db: AsyncSession):
        super().__init__(Usuario, db)

    async def get_by_email(self, email: str) -> Optional[Usuario]:
        """Buscar usuario por email (para login)"""
        result = await self.db.execute(select(Usuario).where(Usuario.email == email))
        return result.scalar_one_or_none()

    async def get_by_username(self, nombre_usuario: str) -> Optional[Usuario]:
        """Buscar usuario por nombre de usuario"""
        result = await self.db.execute(
            select(Usuario).where(Usuario.nombre_usuario == nombre_usuario)
        )
        return result.scalar_one_or_none()

    async def create_user(self, user_data: dict) -> Usuario:
        """Crear usuario con validación de unicidad"""
        return await self.create(user_data)

    async def activate_user(self, user_id: int) -> Optional[Usuario]:
        """Activar usuario"""
        return await self.update(user_id, {"activo": True})

    async def deactivate_user(self, user_id: int) -> Optional[Usuario]:
        """Desactivar usuario"""
        return await self.update(user_id, {"activo": False})
