import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.task_service import TareaService
from app.schemas.task import TareaCreate, TareaUpdate, TareaFiltros
from app.db.models import ListaTarea, Tarea, EstadoTarea, PrioridadTarea, Usuario


@pytest.mark.asyncio
async def test_create_tarea_service(db_session: AsyncSession, sample_lista: ListaTarea):
    """Test crear tarea a través del service"""
    service = TareaService(db_session)

    tarea_data = TareaCreate(
        titulo="Tarea desde Service",
        descripcion="Creada desde service layer",
        estado=EstadoTarea.pendiente,
        prioridad=PrioridadTarea.alta,
        lista_id=sample_lista.id,
    )

    result = await service.create_tarea(tarea_data)

    assert result.titulo == tarea_data.titulo
    assert result.descripcion == tarea_data.descripcion
    assert result.estado == tarea_data.estado
    assert result.prioridad == tarea_data.prioridad
    assert result.lista_id == sample_lista.id
    assert result.id is not None


@pytest.mark.asyncio
async def test_get_tareas_by_lista_sin_filtros(
    db_session: AsyncSession, lista_con_tareas_mixtas: ListaTarea
):
    """Test obtener tareas sin filtros"""
    service = TareaService(db_session)

    results = await service.get_tareas_by_lista(lista_con_tareas_mixtas.id)

    assert len(results) == 3  # 2 completadas + 1 pendiente
    lista_ids = [tarea.lista_id for tarea in results]
    assert all(lid == lista_con_tareas_mixtas.id for lid in lista_ids)


@pytest.mark.asyncio
async def test_filtros_por_estado_service(
    db_session: AsyncSession, lista_con_tareas_mixtas: ListaTarea
):
    """Test filtros por estado en service layer (REQUERIMIENTO)"""
    service = TareaService(db_session)

    # Filtro por completadas
    filtros = TareaFiltros(estado=EstadoTarea.completada)
    results = await service.get_tareas_by_lista(
        lista_con_tareas_mixtas.id, filtros=filtros
    )

    assert len(results) == 2  # 2 completadas
    for tarea in results:
        assert tarea.estado == EstadoTarea.completada

    # Filtro por pendientes
    filtros = TareaFiltros(estado=EstadoTarea.pendiente)
    results = await service.get_tareas_by_lista(
        lista_con_tareas_mixtas.id, filtros=filtros
    )

    assert len(results) == 1  # 1 pendiente
    assert results[0].estado == EstadoTarea.pendiente


@pytest.mark.asyncio
async def test_filtros_por_prioridad_service(
    db_session: AsyncSession, sample_lista: ListaTarea
):
    """Test filtros por prioridad en service layer (REQUERIMIENTO)"""
    service = TareaService(db_session)

    # Crear tareas con diferentes prioridades
    tareas_data = [
        {"titulo": "Tarea Baja", "prioridad": PrioridadTarea.baja},
        {"titulo": "Tarea Media", "prioridad": PrioridadTarea.media},
        {"titulo": "Tarea Alta", "prioridad": PrioridadTarea.alta},
        {"titulo": "Tarea Urgente", "prioridad": PrioridadTarea.urgente},
    ]

    for data in tareas_data:
        tarea = Tarea(
            titulo=data["titulo"], prioridad=data["prioridad"], lista_id=sample_lista.id
        )
        db_session.add(tarea)
    await db_session.commit()

    # Filtrar por prioridad alta
    filtros = TareaFiltros(prioridad=PrioridadTarea.alta)
    results = await service.get_tareas_by_lista(sample_lista.id, filtros=filtros)

    assert len(results) == 1
    assert results[0].prioridad == PrioridadTarea.alta
    assert results[0].titulo == "Tarea Alta"


@pytest.mark.asyncio
async def test_cambiar_estado_tarea_service(
    db_session: AsyncSession, sample_tarea: Tarea
):
    """Test cambiar estado de tarea (REQUERIMIENTO específico)"""
    service = TareaService(db_session)

    # Cambiar de pendiente a completada
    result = await service.cambiar_estado_tarea(sample_tarea.id, EstadoTarea.completada)

    assert result is not None
    assert result.estado == EstadoTarea.completada
    assert result.id == sample_tarea.id


@pytest.mark.asyncio
async def test_update_tarea_service(db_session: AsyncSession, sample_tarea: Tarea):
    """Test actualizar tarea completa"""
    service = TareaService(db_session)

    update_data = TareaUpdate(
        titulo="Tarea Actualizada Service",
        descripcion="Nueva descripción",
        estado=EstadoTarea.en_progreso,
        prioridad=PrioridadTarea.urgente,
    )

    result = await service.update_tarea(sample_tarea.id, update_data)

    assert result is not None
    assert result.titulo == update_data.titulo
    assert result.descripcion == update_data.descripcion
    assert result.estado == update_data.estado
    assert result.prioridad == update_data.prioridad


@pytest.mark.asyncio
async def test_asignar_tarea_service(
    db_session: AsyncSession, sample_tarea: Tarea, sample_usuario: Usuario
):
    """Test asignar tarea a usuario (BONUS)"""
    service = TareaService(db_session)

    result = await service.asignar_tarea(sample_tarea.id, sample_usuario.id)

    assert result is not None
    assert result.usuario_id == sample_usuario.id
    assert result.id == sample_tarea.id


@pytest.mark.asyncio
async def test_delete_tarea_service(db_session: AsyncSession, sample_tarea: Tarea):
    """Test eliminar tarea"""
    service = TareaService(db_session)

    result = await service.delete_tarea(sample_tarea.id)

    assert result is True

    # Verificar que no existe
    deleted_tarea = await service.get_tarea(sample_tarea.id)
    assert deleted_tarea is None


@pytest.mark.asyncio
async def test_filtros_combinados_service(
    db_session: AsyncSession, sample_lista: ListaTarea
):
    """Test filtros combinados estado + prioridad"""
    service = TareaService(db_session)

    # Crear tareas específicas
    tareas_test = [
        {
            "titulo": "Completada Alta",
            "estado": EstadoTarea.completada,
            "prioridad": PrioridadTarea.alta,
        },
        {
            "titulo": "Completada Media",
            "estado": EstadoTarea.completada,
            "prioridad": PrioridadTarea.media,
        },
        {
            "titulo": "Pendiente Alta",
            "estado": EstadoTarea.pendiente,
            "prioridad": PrioridadTarea.alta,
        },
    ]

    for data in tareas_test:
        tarea = Tarea(
            titulo=data["titulo"],
            estado=data["estado"],
            prioridad=data["prioridad"],
            lista_id=sample_lista.id,
        )
        db_session.add(tarea)
    await db_session.commit()

    # Filtrar por completadas + prioridad alta
    filtros = TareaFiltros(estado=EstadoTarea.completada, prioridad=PrioridadTarea.alta)
    results = await service.get_tareas_by_lista(sample_lista.id, filtros=filtros)

    assert len(results) == 1
    assert results[0].titulo == "Completada Alta"
    assert results[0].estado == EstadoTarea.completada
    assert results[0].prioridad == PrioridadTarea.alta


@pytest.mark.asyncio
async def test_paginacion_service(db_session: AsyncSession, sample_lista: ListaTarea):
    """Test paginación en service layer"""
    service = TareaService(db_session)

    # Crear 5 tareas
    for i in range(5):
        tarea = Tarea(titulo=f"Tarea Paginación {i+1}", lista_id=sample_lista.id)
        db_session.add(tarea)
    await db_session.commit()

    # Primera página (2 elementos)
    results_page1 = await service.get_tareas_by_lista(sample_lista.id, skip=0, limit=2)
    assert len(results_page1) == 2

    # Segunda página (2 elementos)
    results_page2 = await service.get_tareas_by_lista(sample_lista.id, skip=2, limit=2)
    assert len(results_page2) == 2

    # Verificar que son diferentes
    ids_page1 = [t.id for t in results_page1]
    ids_page2 = [t.id for t in results_page2]
    assert not any(id in ids_page2 for id in ids_page1)


@pytest.mark.asyncio
async def test_get_tarea_nonexistent(db_session: AsyncSession):
    """Test obtener tarea que no existe"""
    service = TareaService(db_session)

    result = await service.get_tarea(999)

    assert result is None


@pytest.mark.asyncio
async def test_cambiar_estado_tarea_nonexistent(db_session: AsyncSession):
    """Test cambiar estado de tarea que no existe"""
    service = TareaService(db_session)

    result = await service.cambiar_estado_tarea(999, EstadoTarea.completada)

    assert result is None
