from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.repositories.user_repository import UsuarioRepository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.schemas.user import UsuarioCreate, UsuarioResponse
from app.core.security import (
    verify_password,
    get_password_hash,
    create_access_token,
    create_token_payload,
)
from app.core.exceptions import UnauthorizedException, DuplicateException


class AuthService:
    def __init__(self, db: AsyncSession):
        self.user_repository = UsuarioRepository(db)

    async def register_user(self, register_data: RegisterRequest) -> UsuarioResponse:
        """Registrar nuevo usuario"""

        # Verificar si email ya existe
        existing_user = await self.user_repository.get_by_email(register_data.email)
        if existing_user:
            raise DuplicateException("Email ya está registrado")

        # Verificar si username ya existe
        existing_username = await self.user_repository.get_by_username(
            register_data.nombre_usuario
        )
        if existing_username:
            raise DuplicateException("Nombre de usuario ya está en uso")

        # Crear hash del password
        hashed_password = get_password_hash(register_data.password)

        # Crear usuario
        user_data = {
            "email": register_data.email,
            "nombre_usuario": register_data.nombre_usuario,
            "password_hash": hashed_password,
            "activo": True,
        }

        new_user = await self.user_repository.create_user(user_data)
        return UsuarioResponse(**new_user.__dict__)

    async def authenticate_user(self, login_data: LoginRequest) -> TokenResponse:
        """Autenticar usuario y generar token"""

        # Buscar usuario por email
        user = await self.user_repository.get_by_email(login_data.email)

        if not user:
            raise UnauthorizedException("Email o contraseña incorrectos")

        # Verificar que el usuario esté activo
        if not user.activo:
            raise UnauthorizedException("Usuario inactivo")

        # Verificar password
        if not verify_password(login_data.password, user.password_hash):
            raise UnauthorizedException("Email o contraseña incorrectos")

        # Crear token payload
        token_payload = create_token_payload(user.id, user.email)

        # Generar access token
        access_token = create_access_token(data=token_payload)

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user_id=user.id,
            email=user.email,
        )

    async def get_current_user(self, user_id: int) -> Optional[UsuarioResponse]:
        """Obtener usuario actual por ID (para dependency injection)"""
        user = await self.user_repository.get(user_id)

        if not user:
            return None

        if not user.activo:
            return None

        return UsuarioResponse(**user.__dict__)

    async def refresh_token(self, user_id: int) -> TokenResponse:
        """Refrescar token de usuario"""
        user = await self.user_repository.get(user_id)

        if not user or not user.activo:
            raise UnauthorizedException("Usuario no válido")

        # Crear nuevo token
        token_payload = create_token_payload(user.id, user.email)
        access_token = create_access_token(data=token_payload)

        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user_id=user.id,
            email=user.email,
        )

    async def change_password(
        self, user_id: int, current_password: str, new_password: str
    ) -> bool:
        """Cambiar contraseña de usuario"""
        user = await self.user_repository.get(user_id)

        if not user:
            raise UnauthorizedException("Usuario no encontrado")

        # Verificar password actual
        if not verify_password(current_password, user.password_hash):
            raise UnauthorizedException("Contraseña actual incorrecta")

        # Actualizar con nueva contraseña
        new_password_hash = get_password_hash(new_password)
        updated_user = await self.user_repository.update(
            user_id, {"password_hash": new_password_hash}
        )

        return updated_user is not None
