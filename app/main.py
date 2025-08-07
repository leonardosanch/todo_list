from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.exceptions import TodoAppException
from app.db.base import Base
from app.db.session import engine
from app.api.endpoints import task_lists, tasks, auth, users


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Crear tablas
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown: Limpiar recursos si es necesario
    await engine.dispose()


# Crear aplicación FastAPI
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="API para gestión de listas de tareas con autenticación JWT",
    lifespan=lifespan,
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(TodoAppException)
async def todo_exception_handler(request, exc: TodoAppException):
    return HTTPException(status_code=400, detail=exc.message)


# Incluir routers
app.include_router(task_lists.router, prefix="/api/v1")
app.include_router(tasks.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")  #
app.include_router(users.router, prefix="/api/v1")  #


# Endpoint de salud
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
        "features": ["CRUD Tareas", "JWT Auth", "Email Notifications"],  # ← NUEVO
    }


# Root endpoint
@app.get("/")
async def root():
    return {
        "message": f"Bienvenido a {settings.app_name}",
        "docs": "/docs",
        "health": "/health",
        "auth": "/api/v1/auth",  #
        "users": "/api/v1/users",  #
    }
