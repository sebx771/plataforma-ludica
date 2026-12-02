"""Modelos de datos con SQLModel."""

from datetime import datetime

from sqlalchemy import JSON, Column, DateTime
from sqlmodel import Field, Relationship, SQLModel

from app.servicios.fechas import ahora_colombia


class Clase(SQLModel, table=True):
    """Grupo escolar al que ingresan los niños mediante un código de 6 caracteres."""

    id: int | None = Field(default=None, primary_key=True)
    nombre: str
    codigo: str = Field(max_length=6, unique=True, index=True)

    ninos: list["Nino"] = Relationship(back_populates="clase")


class Nino(SQLModel, table=True):
    """Estudiante identificado por su alias y avatar dentro de una clase."""

    id: int | None = Field(default=None, primary_key=True)
    alias: str
    avatar: str
    clase_id: int = Field(foreign_key="clase.id")

    clase: Clase | None = Relationship(back_populates="ninos")
    intentos: list["Intento"] = Relationship(back_populates="nino")


class Actividad(SQLModel, table=True):
    """Actividad educativa ordenada dentro del curso."""

    id: int | None = Field(default=None, primary_key=True)
    titulo: str
    descripcion: str = Field(default="")
    orden: int

    preguntas: list["Pregunta"] = Relationship(back_populates="actividad")
    intentos: list["Intento"] = Relationship(back_populates="actividad")


class Pregunta(SQLModel, table=True):
    """Pregunta asociada a una actividad, con opciones en formato JSON."""

    id: int | None = Field(default=None, primary_key=True)
    enunciado: str
    opciones: list[str] = Field(sa_column=Column(JSON, nullable=False))
    respuesta_correcta: str
    actividad_id: int = Field(foreign_key="actividad.id")

    actividad: Actividad | None = Relationship(back_populates="preguntas")


class Intento(SQLModel, table=True):
    """Registro de una partida completada por un niño en una actividad."""

    id: int | None = Field(default=None, primary_key=True)
    nino_id: int = Field(foreign_key="nino.id")
    actividad_id: int = Field(foreign_key="actividad.id")
    aciertos: int
    total: int
    duracion_segundos: int
    fecha: datetime = Field(
        default_factory=ahora_colombia,
        sa_column=Column(DateTime, nullable=False),
    )

    nino: Nino | None = Relationship(back_populates="intentos")
    actividad: Actividad | None = Relationship(back_populates="intentos")


class FalloPareja(SQLModel, table=True):
    """Contador de fallos acumulados por niño y pregunta para Memoria de parejas."""

    id: int | None = Field(default=None, primary_key=True)
    nino_id: int = Field(foreign_key="nino.id")
    pregunta_id: int = Field(foreign_key="pregunta.id")
    fallos: int = Field(default=0)


class Docente(SQLModel, table=True):
    """Usuario docente autenticado mediante usuario y hash de contraseña."""

    id: int | None = Field(default=None, primary_key=True)
    usuario: str = Field(unique=True, index=True)
    hash_contrasena: str


__all__ = ["Clase", "Nino", "Actividad", "Pregunta", "Intento", "FalloPareja", "Docente"]
