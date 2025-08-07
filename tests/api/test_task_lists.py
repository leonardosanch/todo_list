import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import ListaTarea


@pytest.mark.asyncio
async def test_crear_lista(async_client: AsyncClient, sample_lista_data: dict):
    """Test crear nueva lista de tareas"""
    response = await async_client.post("/api/v1/listas/", json=sample_lista_data)

    assert response.status_code == 201
    data = response.json()
    assert data["nombre"] == sample_lista_data["nombre"]
    assert data["descripcion"] == sample_lista_data["descripcion"]
    assert "id" in data
    assert "fecha_creacion" in data
    assert data["porcentaje_completitud"] == 0.0


@pytest.mark.asyncio
async def test_obtener_lista(async_client: AsyncClient, sample_lista: ListaTarea):
    """Test obtener lista por ID"""
    response = await async_client.get(f"/api/v1/listas/{sample_lista.id}")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == sample_lista.id
    assert data["nombre"] == sample_lista.nombre
    assert data["descripcion"] == sample_lista.descripcion
    assert "porcentaje_completitud" in data


@pytest.mark.asyncio
async def test_obtener_lista_no_existe(async_client: AsyncClient):
    """Test obtener lista que no existe"""
    response = await async_client.get("/api/v1/listas/999")

    assert response.status_code == 404
    assert "no encontrada" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_listar_todas_las_listas(
    async_client: AsyncClient, sample_lista: ListaTarea
):
    """Test obtener todas las listas"""
    response = await async_client.get("/api/v1/listas/")

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert any(item["id"] == sample_lista.id for item in data)


@pytest.mark.asyncio
async def test_actualizar_lista(async_client: AsyncClient, sample_lista: ListaTarea):
    """Test actualizar lista existente"""
    update_data = {
        "nombre": "Lista Actualizada",
        "descripcion": "Descripción actualizada",
    }

    response = await async_client.put(
        f"/api/v1/listas/{sample_lista.id}", json=update_data
    )

    assert response.status_code == 200
    data = response.json()
    assert data["nombre"] == update_data["nombre"]
    assert data["descripcion"] == update_data["descripcion"]
    assert data["id"] == sample_lista.id


@pytest.mark.asyncio
async def test_actualizar_lista_no_existe(async_client: AsyncClient):
    """Test actualizar lista que no existe"""
    update_data = {"nombre": "Lista Inexistente"}

    response = await async_client.put("/api/v1/listas/999", json=update_data)

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_eliminar_lista(async_client: AsyncClient, sample_lista: ListaTarea):
    """Test eliminar lista existente"""
    response = await async_client.delete(f"/api/v1/listas/{sample_lista.id}")

    assert response.status_code == 204

    # Verificar que se eliminó
    get_response = await async_client.get(f"/api/v1/listas/{sample_lista.id}")
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_eliminar_lista_no_existe(async_client: AsyncClient):
    """Test eliminar lista que no existe"""
    response = await async_client.delete("/api/v1/listas/999")

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_porcentaje_completitud_lista_vacia(
    async_client: AsyncClient, sample_lista: ListaTarea
):
    """Test porcentaje de completitud con lista sin tareas"""
    response = await async_client.get(f"/api/v1/listas/{sample_lista.id}")

    assert response.status_code == 200
    data = response.json()
    assert data["porcentaje_completitud"] == 0.0


@pytest.mark.asyncio
async def test_porcentaje_completitud_con_tareas_mixtas(
    async_client: AsyncClient, lista_con_tareas_mixtas: ListaTarea
):
    """Test porcentaje de completitud con tareas en diferentes estados (REQUERIMIENTO)"""
    response = await async_client.get(f"/api/v1/listas/{lista_con_tareas_mixtas.id}")

    assert response.status_code == 200
    data = response.json()
    # 2 completadas de 3 total = 66.67%
    assert data["porcentaje_completitud"] == pytest.approx(66.67, abs=0.01)


@pytest.mark.asyncio
async def test_crear_lista_campos_requeridos(async_client: AsyncClient):
    """Test validación de campos requeridos"""
    # Nombre vacío
    response = await async_client.post("/api/v1/listas/", json={"nombre": ""})
    assert response.status_code == 422

    # Sin nombre
    response = await async_client.post(
        "/api/v1/listas/", json={"descripcion": "Solo descripción"}
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_paginacion_listas(async_client: AsyncClient, sample_lista: ListaTarea):
    """Test paginación en listado de listas"""
    response = await async_client.get("/api/v1/listas/?skip=0&limit=10")

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) <= 10
