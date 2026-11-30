"""Lógica de negocio y esquemas Pydantic para la gestión de actividades (H1)."""

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from app.modelos import Actividad, Pregunta


class PreguntaEntrada(BaseModel):
    """Datos de entrada y validación de una pregunta de actividad."""

    enunciado: str = Field(min_length=1)
    opciones: list[str] = Field(min_length=3, max_length=4)
    respuesta_correcta: str

    @model_validator(mode="after")
    def validar_respuesta_en_opciones(self) -> "PreguntaEntrada":
        """Exige que la respuesta correcta forme parte de las opciones."""
        if self.respuesta_correcta not in self.opciones:
            raise ValueError("La respuesta correcta debe estar incluida en las opciones.")
        return self


class ActividadEntrada(BaseModel):
    """Datos de entrada y validación para crear o actualizar una actividad."""

    titulo: str = Field(min_length=1)
    descripcion: str = ""
    orden: int
    preguntas: list[PreguntaEntrada] = Field(min_length=5)

    @field_validator("titulo")
    @classmethod
    def validar_titulo_no_vacio(cls, valor: str) -> str:
        """Rechaza títulos compuestos únicamente por espacios en blanco."""
        if not valor.strip():
            raise ValueError("El título de la actividad no puede estar vacío.")
        return valor


class PreguntaSalida(BaseModel):
    """Representación pública de una pregunta."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    enunciado: str
    opciones: list[str]
    respuesta_correcta: str
    actividad_id: int


class ActividadSalida(BaseModel):
    """Representación pública de una actividad junto con sus preguntas."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    titulo: str
    descripcion: str
    orden: int
    preguntas: list[PreguntaSalida]


def _agregar_preguntas(
    sesion: Session, actividad_id: int, preguntas: list[PreguntaEntrada]
) -> None:
    """Inserta en la sesión las preguntas asociadas a una actividad."""
    for pregunta in preguntas:
        sesion.add(
            Pregunta(
                enunciado=pregunta.enunciado,
                opciones=pregunta.opciones,
                respuesta_correcta=pregunta.respuesta_correcta,
                actividad_id=actividad_id,
            )
        )


def _serializar_actividad(actividad: Actividad) -> ActividadSalida:
    """Convierte un modelo Actividad con sus preguntas al esquema de salida."""
    return ActividadSalida.model_validate(actividad)


def listar_actividades(sesion: Session) -> list[ActividadSalida]:
    """Devuelve todas las actividades ordenadas por su campo orden."""
    consulta = (
        select(Actividad)
        .options(selectinload(Actividad.preguntas))
        .order_by(Actividad.orden, Actividad.id)
    )
    actividades = sesion.exec(consulta).all()
    return [_serializar_actividad(actividad) for actividad in actividades]


def obtener_actividad(sesion: Session, actividad_id: int) -> ActividadSalida | None:
    """Obtiene una actividad con sus preguntas por identificador."""
    consulta = (
        select(Actividad)
        .where(Actividad.id == actividad_id)
        .options(selectinload(Actividad.preguntas))
    )
    actividad = sesion.exec(consulta).first()
    if actividad is None:
        return None
    return _serializar_actividad(actividad)


def crear_actividad(sesion: Session, datos: ActividadEntrada) -> ActividadSalida:
    """Crea una actividad junto con sus preguntas y retorna el registro creado."""
    actividad = Actividad(
        titulo=datos.titulo,
        descripcion=datos.descripcion,
        orden=datos.orden,
    )
    sesion.add(actividad)
    sesion.flush()
    assert actividad.id is not None
    _agregar_preguntas(sesion, actividad.id, datos.preguntas)
    sesion.commit()
    return obtener_actividad(sesion, actividad.id)  # type: ignore[return-value]


def actualizar_actividad(
    sesion: Session, actividad_id: int, datos: ActividadEntrada
) -> ActividadSalida | None:
    """Reemplaza los datos y preguntas de una actividad existente."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return None

    actividad.titulo = datos.titulo
    actividad.descripcion = datos.descripcion
    actividad.orden = datos.orden

    preguntas_actuales = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == actividad_id)
    ).all()
    for pregunta in preguntas_actuales:
        sesion.delete(pregunta)
    sesion.flush()

    _agregar_preguntas(sesion, actividad_id, datos.preguntas)
    sesion.commit()
    sesion.expire(actividad, ["preguntas"])
    return obtener_actividad(sesion, actividad_id)


def eliminar_actividad(sesion: Session, actividad_id: int) -> bool:
    """Elimina una actividad y todas sus preguntas asociadas."""
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        return False

    preguntas = sesion.exec(
        select(Pregunta).where(Pregunta.actividad_id == actividad_id)
    ).all()
    for pregunta in preguntas:
        sesion.delete(pregunta)
    sesion.flush()

    sesion.delete(actividad)
    sesion.commit()
    return True
