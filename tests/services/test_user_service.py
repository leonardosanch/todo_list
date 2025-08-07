import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime, timezone
from typing import List, Optional
from types import SimpleNamespace

from app.schemas.user import UsuarioResponse, UsuarioCreate, UsuarioUpdate
from app.services.user_service import UsuarioService
from app.core.exceptions import DuplicateException


@pytest.mark.asyncio
async def test_create_usuario_success():
    mock_repo = AsyncMock()
    mock_repo.get_by_email.return_value = None
    mock_repo.get_by_username.return_value = None
    mock_user = SimpleNamespace(
        id=1,
        email="test@example.com",
        nombre_usuario="test",
        activo=True,
        fecha_creacion=datetime.now(timezone.utc),
        __dict__={
            "id": 1,
            "email": "test@example.com",
            "nombre_usuario": "test",
            "activo": True,
            "fecha_creacion": datetime.now(timezone.utc),
        },
    )
    mock_repo.create_user.return_value = mock_user

    with patch(
        "app.services.user_service.UsuarioRepository", return_value=mock_repo
    ), patch("app.services.user_service.get_password_hash", return_value="hashedpass"):

        service = UsuarioService(db=AsyncMock())
        user_data = UsuarioCreate(
            email="test@example.com", nombre_usuario="test", password="123456"
        )
        result = await service.create_usuario(user_data)

        assert result.email == "test@example.com"
        assert result.nombre_usuario == "test"
        mock_repo.create_user.assert_called_once()


@pytest.mark.asyncio
async def test_update_usuario_duplicate_email():
    mock_user = SimpleNamespace(
        id=1,
        email="old@example.com",
        nombre_usuario="old",
        activo=True,
        __dict__={
            "id": 1,
            "email": "old@example.com",
            "nombre_usuario": "old",
            "activo": True,
        },
    )
    mock_repo = AsyncMock()
    mock_repo.get.return_value = mock_user
    mock_repo.get_by_email.return_value = SimpleNamespace(id=2)

    with patch("app.services.user_service.UsuarioRepository", return_value=mock_repo):
        service = UsuarioService(db=AsyncMock())
        update_data = UsuarioUpdate(email="duplicate@example.com")

        with pytest.raises(DuplicateException):
            await service.update_usuario(usuario_id=1, usuario_data=update_data)


@pytest.mark.asyncio
async def test_get_tareas_asignadas_success():
    mock_user = SimpleNamespace(id=1)
    mock_task = SimpleNamespace(
        id=1,
        titulo="Tarea 1",
        descripcion="desc",
        estado="pendiente",
        lista_id=123,
        fecha_creacion=datetime.now(timezone.utc),
        fecha_actualizacion=datetime.now(timezone.utc),
    )

    mock_user_repo = AsyncMock()
    mock_user_repo.get.return_value = mock_user

    mock_task_repo = AsyncMock()
    mock_task_repo.get_by_usuario_id.return_value = [mock_task]

    with patch(
        "app.services.user_service.UsuarioRepository", return_value=mock_user_repo
    ), patch("app.services.user_service.TareaRepository", return_value=mock_task_repo):

        service = UsuarioService(db=AsyncMock())
        result = await service.get_tareas_asignadas(usuario_id=1)

        assert len(result) == 1
        assert result[0].titulo == "Tarea 1"


@pytest.mark.asyncio
async def test_get_usuario_stats():
    mock_user = SimpleNamespace(
        id=1, nombre_usuario="testuser", email="test@example.com", activo=True
    )

    def mock_task_with_estado(estado_value: str):
        estado_mock = MagicMock()
        estado_mock.value = estado_value
        mock_task = SimpleNamespace()
        mock_task.estado = estado_mock
        return mock_task

    mock_tasks = [
        mock_task_with_estado("completada"),
        mock_task_with_estado("pendiente"),
        mock_task_with_estado("en_progreso"),
        mock_task_with_estado("completada"),
    ]

    mock_user_repo = AsyncMock()
    mock_user_repo.get.return_value = mock_user

    mock_task_repo = AsyncMock()
    mock_task_repo.get_by_usuario_id.return_value = mock_tasks

    with patch(
        "app.services.user_service.UsuarioRepository", return_value=mock_user_repo
    ), patch("app.services.user_service.TareaRepository", return_value=mock_task_repo):

        service = UsuarioService(db=AsyncMock())
        stats = await service.get_usuario_stats(usuario_id=1)

        assert stats["completed_tasks"] == 2
        assert stats["pending_tasks"] == 1
        assert stats["in_progress_tasks"] == 1
        assert stats["completion_rate"] == 50.0


@pytest.mark.asyncio
async def test_get_usuario_returns_none_if_not_found():
    mock_repo = AsyncMock()
    mock_repo.get.return_value = None

    with patch("app.services.user_service.UsuarioRepository", return_value=mock_repo):
        service = UsuarioService(db=AsyncMock())
        result = await service.get_usuario(usuario_id=999)
        assert result is None


@pytest.mark.asyncio
async def test_activate_usuario_success():
    mock_user = SimpleNamespace(
        id=1,
        email="test@example.com",
        nombre_usuario="usuario_test",
        activo=True,
        fecha_creacion=datetime.now(timezone.utc),
        __dict__={
            "id": 1,
            "email": "test@example.com",
            "nombre_usuario": "usuario_test",
            "activo": True,
            "fecha_creacion": datetime.now(timezone.utc),
        },
    )
    mock_repo = AsyncMock()
    mock_repo.activate_user.return_value = mock_user

    with patch("app.services.user_service.UsuarioRepository", return_value=mock_repo):
        service = UsuarioService(db=AsyncMock())
        result = await service.activate_usuario(usuario_id=1)
        assert result.activo is True


@pytest.mark.asyncio
async def test_delete_usuario_returns_true():
    mock_user = SimpleNamespace(
        id=1,
        email="test@example.com",
        nombre_usuario="usuario_test",
        activo=False,
        fecha_creacion=datetime.now(timezone.utc),
        __dict__={
            "id": 1,
            "email": "test@example.com",
            "nombre_usuario": "usuario_test",
            "activo": False,
            "fecha_creacion": datetime.now(timezone.utc),
        },
    )
    mock_repo = AsyncMock()
    mock_repo.get.return_value = mock_user
    mock_repo.deactivate_user.return_value = mock_user

    with patch("app.services.user_service.UsuarioRepository", return_value=mock_repo):
        service = UsuarioService(db=AsyncMock())
        result = await service.delete_usuario(usuario_id=1)
        assert result is True


@pytest.mark.asyncio
async def test_search_usuarios():
    mock_user = SimpleNamespace(
        id=1,
        email="user@example.com",
        nombre_usuario="usuario1",
        activo=True,
        fecha_creacion=datetime.now(timezone.utc),
        __dict__={
            "id": 1,
            "email": "user@example.com",
            "nombre_usuario": "usuario1",
            "activo": True,
            "fecha_creacion": datetime.now(timezone.utc),
        },
    )
    mock_repo = AsyncMock()
    mock_repo.get_all.return_value = [mock_user]

    with patch("app.services.user_service.UsuarioRepository", return_value=mock_repo):
        service = UsuarioService(db=AsyncMock())
        results = await service.search_usuarios(query="usuario")
        assert len(results) == 1
        assert results[0].nombre_usuario == "usuario1"


@pytest.mark.asyncio
async def test_get_all_usuarios_success():
    mock_user = SimpleNamespace(
        id=1,
        email="all@example.com",
        nombre_usuario="todos",
        activo=True,
        fecha_creacion=datetime.now(timezone.utc),
        __dict__={
            "id": 1,
            "email": "all@example.com",
            "nombre_usuario": "todos",
            "activo": True,
            "fecha_creacion": datetime.now(timezone.utc),
        },
    )
    mock_repo = AsyncMock()
    mock_repo.get_all.return_value = [mock_user]

    with patch("app.services.user_service.UsuarioRepository", return_value=mock_repo):
        service = UsuarioService(db=AsyncMock())
        result = await service.get_all_usuarios()
        assert len(result) == 1
        assert result[0].email == "all@example.com"


@pytest.mark.asyncio
async def test_get_usuario_by_email_found():
    mock_user = SimpleNamespace(
        id=1,
        email="email@example.com",
        nombre_usuario="emailuser",
        activo=True,
        fecha_creacion=datetime.now(timezone.utc),
        __dict__={
            "id": 1,
            "email": "email@example.com",
            "nombre_usuario": "emailuser",
            "activo": True,
            "fecha_creacion": datetime.now(timezone.utc),
        },
    )
    mock_repo = AsyncMock()
    mock_repo.get_by_email.return_value = mock_user

    with patch("app.services.user_service.UsuarioRepository", return_value=mock_repo):
        service = UsuarioService(db=AsyncMock())
        result = await service.get_usuario_by_email("email@example.com")
        assert result.email == "email@example.com"


@pytest.mark.asyncio
async def test_activate_usuario_updates_repository():
    mock_user = SimpleNamespace(
        id=1,
        email="inactive@example.com",
        nombre_usuario="user",
        activo=True,
        fecha_creacion=datetime.now(timezone.utc),
        __dict__={
            "id": 1,
            "email": "inactive@example.com",
            "nombre_usuario": "user",
            "activo": True,
            "fecha_creacion": datetime.now(timezone.utc),
        },
    )
    mock_repo = AsyncMock()
    mock_repo.get.return_value = mock_user
    mock_repo.activate_user.return_value = mock_user

    with patch("app.services.user_service.UsuarioRepository", return_value=mock_repo):
        service = UsuarioService(db=AsyncMock())
        result = await service.activate_usuario(usuario_id=1)
        assert result.activo is True
        mock_repo.activate_user.assert_called_once_with(1)


@pytest.mark.asyncio
async def test_delete_usuario_deactivates_user():
    mock_user = SimpleNamespace(
        id=1,
        email="delete@example.com",
        nombre_usuario="todelete",
        activo=False,
        fecha_creacion=datetime.now(timezone.utc),
        __dict__={
            "id": 1,
            "email": "delete@example.com",
            "nombre_usuario": "todelete",
            "activo": False,
            "fecha_creacion": datetime.now(timezone.utc),
        },
    )
    mock_repo = AsyncMock()
    mock_repo.get.return_value = mock_user
    mock_repo.deactivate_user.return_value = mock_user

    with patch("app.services.user_service.UsuarioRepository", return_value=mock_repo):
        service = UsuarioService(db=AsyncMock())
        result = await service.delete_usuario(usuario_id=1)
        assert result is True
        mock_repo.deactivate_user.assert_called_once_with(1)
