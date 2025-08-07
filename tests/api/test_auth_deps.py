import pytest
from fastapi import HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime

from app.api.deps.auth import (
    get_current_user,
    get_current_active_user,
    get_optional_current_user,
    security,
)
from app.schemas.user import UsuarioResponse
from app.core.exceptions import UnauthorizedException


@pytest.fixture
def mock_db():
    return AsyncMock()


@pytest.fixture
def test_user():
    return UsuarioResponse(
        id=1,
        email="test@example.com",
        nombre_usuario="testuser",  # Campo requerido según el error
        activo=True,  # Campo requerido según el error
        fecha_creacion=datetime.now(),  # Campo requerido según el error
        # Agrega otros campos que tu UsuarioResponse requiera
    )


# Tests para get_current_user
@pytest.mark.asyncio
async def test_get_current_user_valid_token(mock_db, test_user):
    # Mock de credenciales con token válido
    mock_credentials = HTTPAuthorizationCredentials(
        scheme="Bearer", credentials="valid_token"
    )

    # Mock de las funciones dependientes
    with patch("app.api.deps.auth.verify_token", return_value=True), patch(
        "app.api.deps.auth.extract_user_id_from_token", return_value=1
    ), patch("app.api.deps.auth.AuthService") as mock_auth_service:

        mock_auth_service.return_value.get_current_user = AsyncMock(
            return_value=test_user
        )

        # Llamar a la dependencia
        result = await get_current_user(mock_credentials, mock_db)

        assert result == test_user


@pytest.mark.asyncio
async def test_get_current_user_invalid_token(mock_db):
    mock_credentials = HTTPAuthorizationCredentials(
        scheme="Bearer", credentials="invalid_token"
    )

    with patch("app.api.deps.auth.verify_token", return_value=False):
        with pytest.raises(HTTPException) as exc_info:
            await get_current_user(mock_credentials, mock_db)

        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
        assert "Token inválido o expirado" in str(exc_info.value.detail)


@pytest.mark.asyncio
async def test_get_current_user_missing_user_id(mock_db):
    mock_credentials = HTTPAuthorizationCredentials(
        scheme="Bearer", credentials="valid_but_no_user_token"
    )

    with patch("app.api.deps.auth.verify_token", return_value=True), patch(
        "app.api.deps.auth.extract_user_id_from_token", return_value=None
    ):

        with pytest.raises(HTTPException) as exc_info:
            await get_current_user(mock_credentials, mock_db)

        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
        assert "Token no contiene información" in str(exc_info.value.detail)


@pytest.mark.asyncio
async def test_get_current_user_not_found(mock_db):
    mock_credentials = HTTPAuthorizationCredentials(
        scheme="Bearer", credentials="valid_token"
    )

    with patch("app.api.deps.auth.verify_token", return_value=True), patch(
        "app.api.deps.auth.extract_user_id_from_token", return_value=1
    ), patch("app.api.deps.auth.AuthService") as mock_auth_service:

        mock_auth_service.return_value.get_current_user = AsyncMock(return_value=None)

        with pytest.raises(HTTPException) as exc_info:
            await get_current_user(mock_credentials, mock_db)

        assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED
        assert "Usuario no encontrado" in str(exc_info.value.detail)


# Tests para get_current_active_user
@pytest.mark.asyncio
async def test_get_current_active_user_valid(test_user):
    result = await get_current_active_user(test_user)
    assert result == test_user


@pytest.mark.asyncio
async def test_get_current_active_user_none():
    with pytest.raises(HTTPException) as exc_info:
        await get_current_active_user(None)

    assert exc_info.value.status_code == status.HTTP_401_UNAUTHORIZED


# Tests para get_optional_current_user
@pytest.mark.asyncio
async def test_get_optional_current_user_with_credentials(mock_db, test_user):
    mock_credentials = HTTPAuthorizationCredentials(
        scheme="Bearer", credentials="valid_token"
    )

    with patch("app.api.deps.auth.verify_token", return_value=True), patch(
        "app.api.deps.auth.extract_user_id_from_token", return_value=1
    ), patch("app.api.deps.auth.AuthService") as mock_auth_service:

        mock_auth_service.return_value.get_current_user = AsyncMock(
            return_value=test_user
        )

        result = await get_optional_current_user(mock_credentials, mock_db)
        assert result == test_user


@pytest.mark.asyncio
async def test_get_optional_current_user_no_credentials(mock_db):
    result = await get_optional_current_user(None, mock_db)
    assert result is None


@pytest.mark.asyncio
async def test_get_optional_current_user_invalid_token(mock_db):
    mock_credentials = HTTPAuthorizationCredentials(
        scheme="Bearer", credentials="invalid_token"
    )

    with patch("app.api.deps.auth.verify_token", return_value=False):
        result = await get_optional_current_user(mock_credentials, mock_db)
        assert result is None


# Tests para require_roles
def test_require_roles_decorator(test_user):
    from app.api.deps.auth import require_roles

    decorator = require_roles("admin")
    result = decorator(test_user)
    assert result == test_user
