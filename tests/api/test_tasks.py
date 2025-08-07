import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import ListaTarea, Tarea, EstadoTarea, PrioridadTarea


@pytest.mark.asyncio
async def test_crear_tarea(
    async_client: AsyncClient, sample_lista: ListaTarea, sample_tarea_data: dict
):
    """Test crear nueva tarea"""
    # Actualizar lista_id con la lista real
    sample_tarea_data["lista_id"] = sample_lista.id

    response = await async_client.post("/api/v1/tareas/", json=sample_tarea_data)

    assert response.status_code == 201
    data = response.json()
    assert data["titulo"] == sample_tarea_data["titulo"]
    assert data["descripcion"] == sample_tarea_data["descripcion"]
    assert data["estado"] == sample_tarea_data["estado"]
    assert data["prioridad"] == sample_tarea_data["prioridad"]
    assert data["lista_id"] == sample_lista.id
    assert "id" in data
    assert "fecha_creacion" in data


@pytest.mark.asyncio
async def test_obtener_tarea(async_client: AsyncClient, sample_tarea: Tarea):
    """Test obtener tarea por ID"""
    response = await async_client.get(f"/api/v1/tareas/{sample_tarea.id}")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == sample_tarea.id
    assert data["titulo"] == sample_tarea.titulo
    assert data["descripcion"] == sample_tarea.descripcion
    assert data["lista_id"] == sample_tarea.lista_id


@pytest.mark.asyncio
async def test_obtener_tarea_no_existe(async_client: AsyncClient):
    """Test obtener tarea que no existe"""
    response = await async_client.get("/api/v1/tareas/999")

    assert response.status_code == 404
    assert "no encontrada" in response.json()["detail"].lower()


@pytest.mark.asyncio
async def test_obtener_tareas_por_lista(
    async_client: AsyncClient, sample_lista: ListaTarea, sample_tarea: Tarea
):
    """Test obtener todas las tareas de una lista"""
    response = await async_client.get(f"/api/v1/tareas/lista/{sample_lista.id}")

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    assert any(item["id"] == sample_tarea.id for item in data)


@pytest.mark.asyncio
async def test_filtros_por_estado(
    async_client: AsyncClient, lista_con_tareas_mixtas: ListaTarea
):
    """Test filtros por estado (REQUERIMIENTO)"""
    # Filtrar por completadas
    response = await async_client.get(
        f"/api/v1/tareas/lista/{lista_con_tareas_mixtas.id}?estado=completada"
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2  # 2 completadas
    for tarea in data:
        assert tarea["estado"] == "completada"

    # Filtrar por pendientes
    response = await async_client.get(
        f"/api/v1/tareas/lista/{lista_con_tareas_mixtas.id}?estado=pendiente"
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1  # 1 pendiente
    assert data[0]["estado"] == "pendiente"


@pytest.mark.asyncio
async def test_filtros_por_prioridad(
    async_client: AsyncClient, db_session: AsyncSession, sample_lista: ListaTarea
):
    """Test filtros por prioridad (REQUERIMIENTO)"""
    # Crear tareas con diferentes prioridades
    tarea_alta = Tarea(
        titulo="Tarea Prioridad Alta",
        prioridad=PrioridadTarea.alta,
        lista_id=sample_lista.id,
    )
    tarea_media = Tarea(
        titulo="Tarea Prioridad Media",
        prioridad=PrioridadTarea.media,
        lista_id=sample_lista.id,
    )

    db_session.add_all([tarea_alta, tarea_media])
    await db_session.commit()

    # Filtrar por prioridad alta
    response = await async_client.get(
        f"/api/v1/tareas/lista/{sample_lista.id}?prioridad=alta"
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["prioridad"] == "alta"


@pytest.mark.asyncio
async def test_cambiar_estado_tarea(async_client: AsyncClient, sample_tarea: Tarea):
    """Test cambiar estado de una tarea (REQUERIMIENTO específico)"""
    nuevo_estado = "completada"

    response = await async_client.patch(
        f"/api/v1/tareas/{sample_tarea.id}/estado?nuevo_estado={nuevo_estado}"
    )

    assert response.status_code == 200
    data = response.json()
    assert data["estado"] == nuevo_estado
    assert data["id"] == sample_tarea.id


@pytest.mark.asyncio
async def test_actualizar_tarea(async_client: AsyncClient, sample_tarea: Tarea):
    """Test actualizar tarea completa"""
    update_data = {
        "titulo": "Tarea Actualizada",
        "descripcion": "Descripción actualizada",
        "estado": "en_progreso",
        "prioridad": "alta",
    }

    response = await async_client.put(
        f"/api/v1/tareas/{sample_tarea.id}", json=update_data
    )

    assert response.status_code == 200
    data = response.json()
    assert data["titulo"] == update_data["titulo"]
    assert data["descripcion"] == update_data["descripcion"]
    assert data["estado"] == update_data["estado"]
    assert data["prioridad"] == update_data["prioridad"]


@pytest.mark.asyncio
async def test_asignar_tarea_usuario(
    async_client: AsyncClient, sample_tarea: Tarea, sample_usuario
):
    """Test asignar tarea a usuario (BONUS)"""
    response = await async_client.patch(
        f"/api/v1/tareas/{sample_tarea.id}/asignar/{sample_usuario.id}"
    )

    assert response.status_code == 200
    data = response.json()
    assert data["usuario_id"] == sample_usuario.id


@pytest.mark.asyncio
async def test_eliminar_tarea(async_client: AsyncClient, sample_tarea: Tarea):
    """Test eliminar tarea"""
    response = await async_client.delete(f"/api/v1/tareas/{sample_tarea.id}")

    assert response.status_code == 204

    # Verificar que se eliminó
    get_response = await async_client.get(f"/api/v1/tareas/{sample_tarea.id}")
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_paginacion_tareas(
    async_client: AsyncClient, sample_lista: ListaTarea, sample_tarea: Tarea
):
    """Test paginación en listado de tareas"""
    response = await async_client.get(
        f"/api/v1/tareas/lista/{sample_lista.id}?skip=0&limit=10"
    )

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) <= 10


@pytest.mark.asyncio
async def test_crear_tarea_campos_requeridos(
    async_client: AsyncClient, sample_lista: ListaTarea
):
    """Test validación de campos requeridos"""
    # Sin título
    response = await async_client.post(
        "/api/v1/tareas/",
        json={"lista_id": sample_lista.id, "descripcion": "Solo descripción"},
    )
    assert response.status_code == 422

    # Sin lista_id
    response = await async_client.post("/api/v1/tareas/", json={"titulo": "Sin lista"})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_estados_validos(async_client: AsyncClient, sample_tarea: Tarea):
    """Test validación de estados válidos"""
    # Estado inválido
    response = await async_client.patch(
        f"/api/v1/tareas/{sample_tarea.id}/estado?nuevo_estado=estado_invalido"
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_filtros_combinados(
    async_client: AsyncClient, db_session: AsyncSession, sample_lista: ListaTarea
):
    """Test filtros combinados estado + prioridad"""
    # Crear tarea específica: completada + alta prioridad
    tarea_especifica = Tarea(
        titulo="Tarea Completada Alta Prioridad",
        estado=EstadoTarea.completada,
        prioridad=PrioridadTarea.alta,
        lista_id=sample_lista.id,
    )
    db_session.add(tarea_especifica)
    await db_session.commit()

    # Filtrar por ambos criterios
    response = await async_client.get(
        f"/api/v1/tareas/lista/{sample_lista.id}?estado=completada&prioridad=alta"
    )

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["estado"] == "completada"
    assert data[0]["prioridad"] == "alta"
