import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.task_list_service import ListaTareaService
from app.schemas.task_list import ListaTareaCreate, ListaTareaUpdate
from app.db.models import ListaTarea, Tarea, EstadoTarea, PrioridadTarea


@pytest.mark.asyncio
async def test_create_lista_service(db_session: AsyncSession):
    """Test crear lista a través del service"""
    service = ListaTareaService(db_session)

    lista_data = ListaTareaCreate(
        nombre="Lista desde Service", descripcion="Creada desde service layer"
    )

    result = await service.create_lista(lista_data)

    assert result.nombre == lista_data.nombre
    assert result.descripcion == lista_data.descripcion
    assert result.porcentaje_completitud == 0.0
    assert result.id is not None


@pytest.mark.asyncio
async def test_get_lista_with_percentage_empty(
    db_session: AsyncSession, sample_lista: ListaTarea
):
    """Test obtener lista sin tareas - porcentaje 0%"""
    service = ListaTareaService(db_session)

    result = await service.get_lista(sample_lista.id)

    assert result is not None
    assert result.id == sample_lista.id
    assert result.nombre == sample_lista.nombre
    assert result.porcentaje_completitud == 0.0


@pytest.mark.asyncio
async def test_get_lista_with_percentage_partial(
    db_session: AsyncSession, lista_con_tareas_mixtas: ListaTarea
):
    """Test cálculo de porcentaje con tareas mixtas (REQUERIMIENTO CRÍTICO)"""
    service = ListaTareaService(db_session)

    result = await service.get_lista(lista_con_tareas_mixtas.id)

    assert result is not None
    assert result.id == lista_con_tareas_mixtas.id
    # 2 completadas de 3 total = 66.67%
    assert result.porcentaje_completitud == pytest.approx(66.67, abs=0.01)


@pytest.mark.asyncio
async def test_get_lista_with_percentage_complete(
    db_session: AsyncSession, sample_lista: ListaTarea
):
    """Test lista 100% completada"""
    service = ListaTareaService(db_session)

    # Crear 3 tareas todas completadas
    tareas_completadas = [
        Tarea(
            titulo=f"Tarea Completada {i}",
            estado=EstadoTarea.completada,
            lista_id=sample_lista.id,
        )
        for i in range(1, 4)
    ]

    for tarea in tareas_completadas:
        db_session.add(tarea)
    await db_session.commit()

    result = await service.get_lista(sample_lista.id)

    assert result is not None
    assert result.porcentaje_completitud == 100.0


@pytest.mark.asyncio
async def test_get_all_listas_with_percentages(
    db_session: AsyncSession,
    sample_lista: ListaTarea,
    lista_con_tareas_mixtas: ListaTarea,
):
    """Test obtener todas las listas con sus porcentajes"""
    service = ListaTareaService(db_session)

    results = await service.get_all_listas()

    assert len(results) >= 2

    # Verificar que ambas listas tienen porcentaje calculado
    lista_ids = [lista.id for lista in results]
    assert sample_lista.id in lista_ids
    assert lista_con_tareas_mixtas.id in lista_ids

    # Verificar que todos tienen porcentaje
    for lista in results:
        assert hasattr(lista, "porcentaje_completitud")
        assert 0 <= lista.porcentaje_completitud <= 100


@pytest.mark.asyncio
async def test_update_lista_service(db_session: AsyncSession, sample_lista: ListaTarea):
    """Test actualizar lista manteniendo porcentaje correcto"""
    service = ListaTareaService(db_session)

    # Agregar una tarea completada para tener porcentaje > 0
    tarea = Tarea(
        titulo="Tarea para update test",
        estado=EstadoTarea.completada,
        lista_id=sample_lista.id,
    )
    db_session.add(tarea)
    await db_session.commit()

    # Actualizar lista
    update_data = ListaTareaUpdate(
        nombre="Lista Actualizada", descripcion="Descripción actualizada"
    )

    result = await service.update_lista(sample_lista.id, update_data)

    assert result is not None
    assert result.nombre == update_data.nombre
    assert result.descripcion == update_data.descripcion
    assert result.porcentaje_completitud == 100.0  # 1 de 1 completada


@pytest.mark.asyncio
async def test_delete_lista_service(db_session: AsyncSession, sample_lista: ListaTarea):
    """Test eliminar lista"""
    service = ListaTareaService(db_session)

    result = await service.delete_lista(sample_lista.id)

    assert result is True

    # Verificar que no existe
    deleted_lista = await service.get_lista(sample_lista.id)
    assert deleted_lista is None


@pytest.mark.asyncio
async def test_get_lista_nonexistent(db_session: AsyncSession):
    """Test obtener lista que no existe"""
    service = ListaTareaService(db_session)

    result = await service.get_lista(999)

    assert result is None


@pytest.mark.asyncio
async def test_porcentaje_precision(db_session: AsyncSession, sample_lista: ListaTarea):
    """Test precisión del cálculo de porcentaje"""
    service = ListaTareaService(db_session)

    # Crear 7 tareas: 2 completadas, 5 pendientes = 28.57%
    tareas = []
    for i in range(7):
        estado = EstadoTarea.completada if i < 2 else EstadoTarea.pendiente
        tarea = Tarea(titulo=f"Tarea {i+1}", estado=estado, lista_id=sample_lista.id)
        tareas.append(tarea)

    for tarea in tareas:
        db_session.add(tarea)
    await db_session.commit()

    result = await service.get_lista(sample_lista.id)

    assert result is not None
    # 2/7 = 28.57%
    assert result.porcentaje_completitud == pytest.approx(28.57, abs=0.01)


@pytest.mark.asyncio
async def test_porcentaje_diferentes_estados(
    db_session: AsyncSession, sample_lista: ListaTarea
):
    """Test que solo tareas 'completada' cuentan para el porcentaje"""
    service = ListaTareaService(db_session)

    # Crear tareas en diferentes estados
    estados_tareas = [
        EstadoTarea.pendiente,
        EstadoTarea.en_progreso,
        EstadoTarea.completada,
        EstadoTarea.completada,
    ]

    for i, estado in enumerate(estados_tareas):
        tarea = Tarea(
            titulo=f"Tarea {estado.value} {i+1}",
            estado=estado,
            lista_id=sample_lista.id,
        )
        db_session.add(tarea)

    await db_session.commit()

    result = await service.get_lista(sample_lista.id)

    assert result is not None
    # Solo 2 completadas de 4 total = 50%
    assert result.porcentaje_completitud == 50.0


@pytest.mark.asyncio
async def test_update_lista_partial_data(
    db_session: AsyncSession, sample_lista: ListaTarea
):
    """Test actualización parcial de lista"""
    service = ListaTareaService(db_session)

    # Solo actualizar nombre, no descripción
    update_data = ListaTareaUpdate(nombre="Solo Nombre Nuevo")

    result = await service.update_lista(sample_lista.id, update_data)

    assert result is not None
    assert result.nombre == "Solo Nombre Nuevo"
    assert result.descripcion == sample_lista.descripcion  # Sin cambios
