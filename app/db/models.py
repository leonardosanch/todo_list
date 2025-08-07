from datetime import datetime
from enum import Enum as PyEnum
from typing import Optional

from sqlalchemy import DateTime, String, Text, Boolean, Integer, ForeignKey, Enum
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    pass


class EstadoTarea(PyEnum):
    pendiente = "pendiente"
    en_progreso = "en_progreso"
    completada = "completada"


class PrioridadTarea(PyEnum):
    baja = "baja"
    media = "media"
    alta = "alta"
    urgente = "urgente"


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )
    nombre_usuario: Mapped[str] = mapped_column(
        String(100), unique=True, index=True, nullable=False
    )
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    activo: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    fecha_actualizacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relaciones
    tareas_asignadas: Mapped[list["Tarea"]] = relationship(
        "Tarea", back_populates="asignada_a", lazy="selectin"
    )


class ListaTarea(Base):
    __tablename__ = "listas_tareas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    nombre: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    descripcion: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    fecha_actualizacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relaciones
    tareas: Mapped[list["Tarea"]] = relationship(
        "Tarea", back_populates="lista", cascade="all, delete-orphan", lazy="selectin"
    )


class Tarea(Base):
    __tablename__ = "tareas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    titulo: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    descripcion: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    estado: Mapped[EstadoTarea] = mapped_column(
        Enum(EstadoTarea), default=EstadoTarea.pendiente, nullable=False
    )
    prioridad: Mapped[PrioridadTarea] = mapped_column(
        Enum(PrioridadTarea), default=PrioridadTarea.media, nullable=False
    )
    fecha_creacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    fecha_actualizacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Foreign Keys
    lista_id: Mapped[int] = mapped_column(
        ForeignKey("listas_tareas.id"), nullable=False
    )
    usuario_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("usuarios.id"), nullable=True
    )

    # Relaciones
    lista: Mapped["ListaTarea"] = relationship("ListaTarea", back_populates="tareas")
    asignada_a: Mapped[Optional["Usuario"]] = relationship(
        "Usuario", back_populates="tareas_asignadas"
    )
