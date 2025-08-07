from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services.auth_service import AuthService
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.schemas.user import UsuarioResponse
from app.api.deps.auth import get_current_active_user
from app.core.exceptions import UnauthorizedException, DuplicateException

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post(
    "/register", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED
)
async def register(register_data: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """Registrar nuevo usuario"""
    try:
        auth_service = AuthService(db)
        return await auth_service.register_user(register_data)
    except DuplicateException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=e.message)


@router.post("/login", response_model=TokenResponse)
async def login(login_data: LoginRequest, db: AsyncSession = Depends(get_db)):
    """Iniciar sesión y obtener token JWT"""
    try:
        auth_service = AuthService(db)
        return await auth_service.authenticate_user(login_data)
    except UnauthorizedException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=e.message,
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.get("/me", response_model=UsuarioResponse)
async def get_current_user_info(
    current_user: UsuarioResponse = Depends(get_current_active_user),
):
    """Obtener información del usuario autenticado"""
    return current_user


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    current_user: UsuarioResponse = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Refrescar token JWT"""
    try:
        auth_service = AuthService(db)
        return await auth_service.refresh_token(current_user.id)
    except UnauthorizedException as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=e.message,
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.post("/change-password", status_code=status.HTTP_200_OK)
async def change_password(
    current_password: str,
    new_password: str,
    current_user: UsuarioResponse = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Cambiar contraseña del usuario actual"""
    try:
        auth_service = AuthService(db)
        success = await auth_service.change_password(
            current_user.id, current_password, new_password
        )

        if success:
            return {"message": "Contraseña cambiada exitosamente"}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error al cambiar la contraseña",
            )

    except UnauthorizedException as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=e.message)


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(current_user: UsuarioResponse = Depends(get_current_active_user)):
    """
    Logout de usuario
    Nota: Con JWT stateless, el logout es principalmente del lado del cliente
    """
    return {
        "message": "Logout exitoso",
        "detail": "Token debe ser eliminado del cliente",
    }
