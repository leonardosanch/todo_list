from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services.auth_service import AuthService
from app.schemas.user import UsuarioResponse
from app.core.security import extract_user_id_from_token, verify_token
from app.core.exceptions import UnauthorizedException

# Security scheme para JWT
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> UsuarioResponse:
    """
    Dependency para obtener usuario autenticado actual
    Usado en endpoints que requieren autenticación
    """

    # Extraer token del header Authorization
    token = credentials.credentials

    # Verificar que el token sea válido
    if not verify_token(token):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Extraer user_id del token
    user_id = extract_user_id_from_token(token)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token no contiene información de usuario válida",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Obtener usuario de la base de datos
    auth_service = AuthService(db)
    current_user = await auth_service.get_current_user(user_id)

    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado o inactivo",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return current_user


async def get_current_active_user(
    current_user: UsuarioResponse = Depends(get_current_user),
) -> UsuarioResponse:
    """
    Dependency para obtener usuario activo
    Validación adicional de que el usuario esté activo
    """
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuario no autenticado"
        )

    return current_user


async def get_optional_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(
        HTTPBearer(auto_error=False)
    ),
    db: AsyncSession = Depends(get_db),
) -> Optional[UsuarioResponse]:
    """
    Dependency para obtener usuario opcional
    Para endpoints que pueden funcionar con o sin autenticación
    """
    if not credentials:
        return None

    try:
        token = credentials.credentials

        if not verify_token(token):
            return None

        user_id = extract_user_id_from_token(token)
        if not user_id:
            return None

        auth_service = AuthService(db)
        return await auth_service.get_current_user(user_id)

    except Exception:
        return None


def require_roles(*allowed_roles: str):
    """
    Decorator factory para requerir roles específicos
    Uso futuro si se implementa sistema de roles
    """

    def role_checker(current_user: UsuarioResponse = Depends(get_current_active_user)):
        # Implementación futura de roles
        # Por ahora, solo verifica que el usuario esté autenticado
        return current_user

    return role_checker
