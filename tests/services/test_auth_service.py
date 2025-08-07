import pytest
from unittest.mock import AsyncMock, patch
from app.services.auth_service import AuthService
from app.schemas.auth import RegisterRequest
from app.schemas.user import UsuarioResponse
from datetime import datetime


@pytest.mark.asyncio
@patch("app.services.auth_service.get_password_hash", return_value="hashedpass")
@patch("app.services.auth_service.UsuarioRepository")
async def test_register_user_success(mock_repo_class, mock_get_hash):
    mock_repo = AsyncMock()
    mock_repo.get_by_email.return_value = None
    mock_repo.get_by_username.return_value = None
    mock_repo.create_user.return_value = AsyncMock(
        id=1,
        email="test@example.com",
        nombre_usuario="leo",
        activo=True,
        fecha_creacion=datetime.utcnow(),  # ✅ requerido por UsuarioResponse
    )
    mock_repo_class.return_value = mock_repo

    service = AuthService(db=AsyncMock())
    register_data = RegisterRequest(
        email="test@example.com", nombre_usuario="leo", password="123456"
    )

    result = await service.register_user(register_data)

    assert isinstance(result, UsuarioResponse)
    assert result.email == "test@example.com"


from app.core.exceptions import DuplicateException, UnauthorizedException


@pytest.mark.asyncio
@patch("app.services.auth_service.UsuarioRepository")
async def test_register_user_email_exists(mock_repo_class):
    mock_repo = AsyncMock()
    mock_repo.get_by_email.return_value = True
    mock_repo_class.return_value = mock_repo

    service = AuthService(db=AsyncMock())
    register_data = RegisterRequest(
        email="test@example.com", nombre_usuario="leo", password="123"
    )

    with pytest.raises(DuplicateException):
        await service.register_user(register_data)


from app.schemas.auth import LoginRequest, TokenResponse


@pytest.mark.asyncio
@patch("app.services.auth_service.verify_password", return_value=True)
@patch("app.services.auth_service.create_access_token", return_value="token123")
@patch("app.services.auth_service.create_token_payload", return_value={"sub": 1})
@patch("app.services.auth_service.UsuarioRepository")
async def test_authenticate_user_success(
    mock_repo_class, mock_payload, mock_token, mock_verify
):
    mock_repo = AsyncMock()
    user_mock = AsyncMock(
        id=1, email="test@example.com", password_hash="hashed", activo=True
    )
    mock_repo.get_by_email.return_value = user_mock
    mock_repo_class.return_value = mock_repo

    service = AuthService(db=AsyncMock())
    login_data = LoginRequest(email="test@example.com", password="123")

    result = await service.authenticate_user(login_data)

    assert isinstance(result, TokenResponse)
    assert result.access_token == "token123"
    assert result.email == "test@example.com"


# 🚨 Agrega esto al final de tu test_auth_service.py

# -------- TESTS ADICIONALES PARA authenticate_user --------


@pytest.mark.asyncio
@patch("app.services.auth_service.UsuarioRepository")
async def test_authenticate_user_email_not_found(mock_repo_class):
    mock_repo = AsyncMock()
    mock_repo.get_by_email.return_value = None
    mock_repo_class.return_value = mock_repo

    service = AuthService(db=AsyncMock())
    login_data = LoginRequest(email="no@existe.com", password="123")

    with pytest.raises(UnauthorizedException, match="Email o contraseña incorrectos"):
        await service.authenticate_user(login_data)


@pytest.mark.asyncio
@patch("app.services.auth_service.UsuarioRepository")
async def test_authenticate_user_inactive(mock_repo_class):
    user_mock = AsyncMock(
        id=1, email="test@example.com", password_hash="hashed", activo=False
    )
    mock_repo = AsyncMock()
    mock_repo.get_by_email.return_value = user_mock
    mock_repo_class.return_value = mock_repo

    service = AuthService(db=AsyncMock())
    login_data = LoginRequest(email="test@example.com", password="123")

    with pytest.raises(UnauthorizedException, match="Usuario inactivo"):
        await service.authenticate_user(login_data)


@pytest.mark.asyncio
@patch("app.services.auth_service.verify_password", return_value=False)
@patch("app.services.auth_service.UsuarioRepository")
async def test_authenticate_user_wrong_password(mock_repo_class, mock_verify):
    user_mock = AsyncMock(
        id=1, email="test@example.com", password_hash="hashed", activo=True
    )
    mock_repo = AsyncMock()
    mock_repo.get_by_email.return_value = user_mock
    mock_repo_class.return_value = mock_repo

    service = AuthService(db=AsyncMock())
    login_data = LoginRequest(email="test@example.com", password="wrong")

    with pytest.raises(UnauthorizedException, match="Email o contraseña incorrectos"):
        await service.authenticate_user(login_data)


# -------- TESTS PARA refresh_token --------


@pytest.mark.asyncio
@patch("app.services.auth_service.create_token_payload", return_value={"sub": 1})
@patch("app.services.auth_service.create_access_token", return_value="token123")
@patch("app.services.auth_service.UsuarioRepository")
async def test_refresh_token_success(mock_repo_class, mock_create_token, mock_payload):
    user_mock = AsyncMock(id=1, email="test@example.com", activo=True)
    mock_repo = AsyncMock()
    mock_repo.get.return_value = user_mock
    mock_repo_class.return_value = mock_repo

    service = AuthService(db=AsyncMock())
    result = await service.refresh_token(user_id=1)

    assert isinstance(result, TokenResponse)
    assert result.access_token == "token123"


@pytest.mark.asyncio
@patch("app.services.auth_service.UsuarioRepository")
async def test_refresh_token_invalid_user(mock_repo_class):
    user_mock = AsyncMock(activo=False)
    mock_repo = AsyncMock()
    mock_repo.get.return_value = user_mock
    mock_repo_class.return_value = mock_repo

    service = AuthService(db=AsyncMock())
    with pytest.raises(UnauthorizedException, match="Usuario no válido"):
        await service.refresh_token(user_id=1)


# -------- TESTS PARA change_password --------


@pytest.mark.asyncio
@patch("app.services.auth_service.verify_password", return_value=True)
@patch("app.services.auth_service.get_password_hash", return_value="hashed_new")
@patch("app.services.auth_service.UsuarioRepository")
async def test_change_password_success(mock_repo_class, mock_get_hash, mock_verify):
    user_mock = AsyncMock(
        id=1, email="test@example.com", password_hash="hashed_old", activo=True
    )
    mock_repo = AsyncMock()
    mock_repo.get.return_value = user_mock
    mock_repo.update.return_value = user_mock
    mock_repo_class.return_value = mock_repo

    service = AuthService(db=AsyncMock())
    result = await service.change_password(1, "oldpass", "newpass")

    assert result is True


@pytest.mark.asyncio
@patch("app.services.auth_service.verify_password", return_value=False)
@patch("app.services.auth_service.UsuarioRepository")
async def test_change_password_wrong_current(mock_repo_class, mock_verify):
    user_mock = AsyncMock(password_hash="wronghash", activo=True)
    mock_repo = AsyncMock()
    mock_repo.get.return_value = user_mock
    mock_repo_class.return_value = mock_repo

    service = AuthService(db=AsyncMock())
    with pytest.raises(UnauthorizedException, match="Contraseña actual incorrecta"):
        await service.change_password(1, "badpass", "newpass")


@pytest.mark.asyncio
@patch("app.services.auth_service.UsuarioRepository")
async def test_change_password_user_not_found(mock_repo_class):
    mock_repo = AsyncMock()
    mock_repo.get.return_value = None
    mock_repo_class.return_value = mock_repo

    service = AuthService(db=AsyncMock())
    with pytest.raises(UnauthorizedException, match="Usuario no encontrado"):
        await service.change_password(1, "oldpass", "newpass")
