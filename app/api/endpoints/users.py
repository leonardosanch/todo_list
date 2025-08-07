from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.services.user_service import UsuarioService
from app.services.email_service import EmailService
from app.schemas.user import UsuarioCreate, UsuarioUpdate, UsuarioResponse
from app.schemas.task import TareaResponse
from app.api.deps.auth import get_current_active_user
from app.core.exceptions import NotFoundException, DuplicateException

router = APIRouter(prefix="/users", tags=["Usuarios"])


@router.post("/", response_model=UsuarioResponse, status_code=status.HTTP_201_CREATED)
async def crear_usuario(
    usuario_data: UsuarioCreate, db: AsyncSession = Depends(get_db)
):
    """Crear nuevo usuario (admin endpoint)"""
    try:
        service = UsuarioService(db)
        return await service.create_usuario(usuario_data)
    except DuplicateException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=e.message)


@router.get("/me", response_model=UsuarioResponse)
async def obtener_perfil_actual(
    current_user: UsuarioResponse = Depends(get_current_active_user),
):
    """Obtener perfil del usuario autenticado"""
    return current_user


@router.get("/me/tasks", response_model=List[TareaResponse])
async def obtener_mis_tareas(
    current_user: UsuarioResponse = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Obtener tareas asignadas al usuario actual"""
    service = UsuarioService(db)
    return await service.get_tareas_asignadas(current_user.id)


@router.get("/me/stats")
async def obtener_mis_estadisticas(
    current_user: UsuarioResponse = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Obtener estadísticas del usuario actual"""
    service = UsuarioService(db)
    return await service.get_usuario_stats(current_user.id)


@router.put("/me", response_model=UsuarioResponse)
async def actualizar_perfil_actual(
    usuario_data: UsuarioUpdate,
    current_user: UsuarioResponse = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Actualizar perfil del usuario actual"""
    try:
        service = UsuarioService(db)
        updated_user = await service.update_usuario(current_user.id, usuario_data)

        if not updated_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado"
            )

        return updated_user
    except DuplicateException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=e.message)


@router.get("/", response_model=List[UsuarioResponse])
async def obtener_usuarios(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    activos_only: bool = Query(True),
    current_user: UsuarioResponse = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Obtener lista de usuarios (requiere autenticación)"""
    service = UsuarioService(db)
    return await service.get_all_usuarios(
        skip=skip, limit=limit, activos_only=activos_only
    )


@router.get("/search", response_model=List[UsuarioResponse])
async def buscar_usuarios(
    q: str = Query(..., min_length=2, description="Término de búsqueda"),
    limit: int = Query(50, ge=1, le=100),
    current_user: UsuarioResponse = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Buscar usuarios por email o nombre de usuario"""
    service = UsuarioService(db)
    return await service.search_usuarios(query=q, limit=limit)


@router.get("/{usuario_id}", response_model=UsuarioResponse)
async def obtener_usuario(
    usuario_id: int,
    current_user: UsuarioResponse = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Obtener usuario por ID"""
    service = UsuarioService(db)
    usuario = await service.get_usuario(usuario_id)

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Usuario con ID {usuario_id} no encontrado",
        )

    return usuario


@router.get("/{usuario_id}/tasks", response_model=List[TareaResponse])
async def obtener_tareas_usuario(
    usuario_id: int,
    current_user: UsuarioResponse = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Obtener tareas asignadas a un usuario específico"""
    try:
        service = UsuarioService(db)
        return await service.get_tareas_asignadas(usuario_id)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)


@router.get("/{usuario_id}/stats")
async def obtener_estadisticas_usuario(
    usuario_id: int,
    current_user: UsuarioResponse = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Obtener estadísticas de un usuario específico"""
    try:
        service = UsuarioService(db)
        return await service.get_usuario_stats(usuario_id)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)


@router.put("/{usuario_id}", response_model=UsuarioResponse)
async def actualizar_usuario(
    usuario_id: int,
    usuario_data: UsuarioUpdate,
    current_user: UsuarioResponse = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Actualizar usuario específico (admin endpoint)"""
    try:
        service = UsuarioService(db)
        updated_user = await service.update_usuario(usuario_id, usuario_data)

        if not updated_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Usuario con ID {usuario_id} no encontrado",
            )

        return updated_user
    except DuplicateException as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=e.message)


@router.post("/{usuario_id}/activate", response_model=UsuarioResponse)
async def activar_usuario(
    usuario_id: int,
    current_user: UsuarioResponse = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Activar usuario"""
    try:
        service = UsuarioService(db)
        return await service.activate_usuario(usuario_id)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)


@router.post("/{usuario_id}/deactivate", response_model=UsuarioResponse)
async def desactivar_usuario(
    usuario_id: int,
    current_user: UsuarioResponse = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Desactivar usuario"""
    try:
        service = UsuarioService(db)
        return await service.deactivate_usuario(usuario_id)
    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)


@router.post("/{usuario_id}/send-summary/{lista_id}")
async def enviar_resumen_lista(
    usuario_id: int,
    lista_id: int,
    current_user: UsuarioResponse = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Enviar resumen de lista por email a usuario (BONUS: Email ficticio)"""
    try:
        # Obtener usuario
        user_service = UsuarioService(db)
        usuario = await user_service.get_usuario(usuario_id)

        if not usuario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado"
            )

        # Enviar email
        email_service = EmailService(db)
        success = await email_service.send_list_summary(lista_id, usuario.email)

        return {
            "message": "Resumen enviado" if success else "Error enviando resumen",
            "email_sent": success,
            "recipient": usuario.email,
        }

    except NotFoundException as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
