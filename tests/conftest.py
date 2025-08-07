import asyncio
import pytest
import pytest_asyncio
from typing import AsyncGenerator
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.base import Base
from app.db.session import get_db
from app.db.models import Usuario, ListaTarea, Tarea, EstadoTarea, PrioridadTarea
from app.core.security import get_password_hash

# Test database URL (SQLite in-memory)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

# Test engine
test_engine = create_async_engine(TEST_DATABASE_URL, echo=False, future=True)

# Test session factory
TestAsyncSessionLocal = sessionmaker(
    test_engine, class_=AsyncSession, expire_on_commit=False
)


@pytest_asyncio.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    """Crear sesión de base de datos para testing"""

    # Crear tablas
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Crear sesión
    async with TestAsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

    # Limpiar tablas después del test
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def async_client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    """Cliente HTTP async para testing endpoints"""

    # Override de la dependency de DB
    app.dependency_overrides[get_db] = lambda: db_session

    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        yield client

    # Limpiar overrides
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def sample_usuario(db_session: AsyncSession) -> Usuario:
    """Usuario de prueba"""
    usuario = Usuario(
        email="test@example.com",
        nombre_usuario="testuser",
        password_hash=get_password_hash("testpassword123"),
        activo=True,
    )
    db_session.add(usuario)
    await db_session.commit()
    await db_session.refresh(usuario)
    return usuario


@pytest_asyncio.fixture
async def sample_lista(db_session: AsyncSession) -> ListaTarea:
    """Lista de tareas de prueba"""
    lista = ListaTarea(
        nombre="Lista de Prueba", descripcion="Descripción de prueba para testing"
    )
    db_session.add(lista)
    await db_session.commit()
    await db_session.refresh(lista)
    return lista


@pytest_asyncio.fixture
async def sample_tarea(db_session: AsyncSession, sample_lista: ListaTarea) -> Tarea:
    """Tarea de prueba"""
    tarea = Tarea(
        titulo="Tarea de Prueba",
        descripcion="Descripción de tarea de prueba",
        estado=EstadoTarea.pendiente,
        prioridad=PrioridadTarea.media,
        lista_id=sample_lista.id,
    )
    db_session.add(tarea)
    await db_session.commit()
    await db_session.refresh(tarea)
    return tarea


@pytest_asyncio.fixture
async def sample_tarea_completada(
    db_session: AsyncSession, sample_lista: ListaTarea
) -> Tarea:
    """Tarea completada de prueba"""
    tarea = Tarea(
        titulo="Tarea Completada",
        descripcion="Tarea ya completada",
        estado=EstadoTarea.completada,
        prioridad=PrioridadTarea.alta,
        lista_id=sample_lista.id,
    )
    db_session.add(tarea)
    await db_session.commit()
    await db_session.refresh(tarea)
    return tarea


@pytest_asyncio.fixture
async def lista_con_tareas_mixtas(db_session: AsyncSession) -> ListaTarea:
    """Lista con tareas en diferentes estados para testing de porcentaje"""

    # Crear nueva lista independiente
    lista = ListaTarea(
        nombre="Lista Mixta Para Porcentaje",
        descripcion="Lista para testing de cálculo de porcentaje",
    )
    db_session.add(lista)
    await db_session.commit()
    await db_session.refresh(lista)

    # 2 tareas completadas, 1 pendiente = 66.67% completitud
    tareas = [
        Tarea(
            titulo="Tarea 1 Completada",
            estado=EstadoTarea.completada,
            lista_id=lista.id,
        ),
        Tarea(
            titulo="Tarea 2 Completada",
            estado=EstadoTarea.completada,
            lista_id=lista.id,
        ),
        Tarea(
            titulo="Tarea 3 Pendiente",
            estado=EstadoTarea.pendiente,
            lista_id=lista.id,
        ),
    ]

    for tarea in tareas:
        db_session.add(tarea)

    await db_session.commit()
    await db_session.refresh(lista)
    return lista


@pytest.fixture(scope="session")
def event_loop():
    """Event loop para testing async"""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


# Sample data para requests
@pytest.fixture
def sample_lista_data():
    """Datos de prueba para crear lista"""
    return {
        "nombre": "Nueva Lista de Prueba",
        "descripcion": "Descripción de nueva lista",
    }


@pytest.fixture
def sample_tarea_data():
    """Datos de prueba para crear tarea"""
    return {
        "titulo": "Nueva Tarea de Prueba",
        "descripcion": "Descripción de nueva tarea",
        "estado": "pendiente",
        "prioridad": "media",
        "lista_id": 1,  # Se actualiza en el test
    }
