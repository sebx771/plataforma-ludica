"""Lógica de negocio para ingreso de niños, partidas de memoria e intentos (H3–H6)."""

import random
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from sqlalchemy import func
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from app.modelos import Actividad, Clase, Intento, Nino, Pregunta
from app.servicios.fechas import ahora_colombia

AVATARES_PERMITIDOS: tuple[str, ...] = (
    "colibri",
    "tortuga",
    "delfin",
    "jaguar",
    "buho",
    "rana",
)


class NinoResumen(BaseModel):
    """Datos públicos de un niño sin información personal."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    alias: str
    avatar: str
    clase_id: int


class ClaseNinosSalida(BaseModel):
    """Clase junto con los alias pertenecientes a ella."""

    clase_id: int
    nombre: str
    codigo: str
    ninos: list[NinoResumen]


class ClaseResumen(BaseModel):
    """Resumen básico de una clase y su conteo de niños."""

    id: int
    nombre: str
    codigo: str
    total_ninos: int


class IngresoEntrada(BaseModel):
    """Credenciales lúdicas del niño para entrar a jugar."""

    codigo: str = Field(min_length=1)
    alias: str = Field(min_length=1)
    avatar: str

    @field_validator("codigo", "alias")
    @classmethod
    def validar_no_vacio(cls, valor: str) -> str:
        """Exige texto no vacío."""
        limpio = valor.strip()
        if not limpio:
            raise ValueError("El campo no puede estar vacío.")
        return limpio

    @field_validator("avatar")
    @classmethod
    def validar_avatar(cls, valor: str) -> str:
        """Verifica que el avatar pertenezca a la lista permitida."""
        limpio = valor.strip().lower()
        if limpio not in AVATARES_PERMITIDOS:
            raise ValueError(
                f"Avatar no permitido. Usa uno de: {', '.join(AVATARES_PERMITIDOS)}."
            )
        return limpio


class IngresoSalida(BaseModel):
    """Sesión activa del niño tras validar su ingreso."""

    nino_id: int
    alias: str
    avatar: str
    clase_id: int
    clase_nombre: str
    codigo: str


class CartaTablero(BaseModel):
    """Carta individual del tablero de Memoria de parejas."""

    id_carta: str
    pareja_id: int
    tipo: Literal["enunciado", "respuesta"]
    texto: str


class PartidaSalida(BaseModel):
    """Tablero generado para una actividad de Memoria de parejas."""

    actividad_id: int
    titulo: str
    descripcion: str
    total_parejas: int
    cartas: list[CartaTablero]


class PreguntaJugar(BaseModel):
    """Pregunta sin respuesta correcta para la pantalla de juego."""

    id: int
    enunciado: str
    opciones: list[str]


class ActividadJugarSalida(BaseModel):
    """Datos de una actividad para jugar en el navegador."""

    id: int
    titulo: str
    descripcion: str
    preguntas: list[PreguntaJugar]


class RespuestaEntrada(BaseModel):
    """Respuesta enviada por el niño para una pregunta."""

    pregunta_id: int
    respuesta: str


class RespuestaSalida(BaseModel):
    """Resultado de la verificación en el servidor."""

    correcta: bool
    respuesta_correcta: str


class IntentoEntrada(BaseModel):
    """Resultado de una partida completada por el niño en sesión."""

    actividad_id: int
    aciertos: int = Field(ge=0)
    total: int = Field(ge=1)
    duracion_segundos: int = Field(ge=0)

    @model_validator(mode="after")
    def validar_aciertos(self) -> "IntentoEntrada":
        """Asegura que los aciertos no superen el total de preguntas."""
        if self.aciertos > self.total:
            raise ValueError("Los aciertos no pueden ser mayores que el total.")
        return self


class IntentoSalida(BaseModel):
    """Detalle de un intento registrado."""

    id: int
    actividad_id: int
    aciertos: int
    total: int
    porcentaje: int
    fecha: datetime


class ProgresoSalida(BaseModel):
    """Métricas acumuladas e historial de un niño para el docente."""

    nino_id: int
    alias: str
    avatar: str
    total_intentos: int
    total_aciertos: int
    total_preguntas: int
    porcentaje_aciertos: float
    actividades_completadas: int
    tiempo_juego_segundos: int
    intentos: list[IntentoSalida]


def _buscar_clase_por_codigo(sesion: Session, codigo: str) -> Clase | None:
    """Busca una clase por código sin distinguir mayúsculas/minúsculas."""
    codigo_normalizado = codigo.strip().upper()
    return sesion.exec(
        select(Clase).where(func.upper(Clase.codigo) == codigo_normalizado)
    ).first()


def consultar_clase(sesion: Session, codigo: str) -> ClaseResumen | None:
    """Consulta la información básica de una clase y su total de niños."""
    clase = _buscar_clase_por_codigo(sesion, codigo)
    if clase is None or clase.id is None:
        return None
    total_ninos = len(
        sesion.exec(select(Nino).where(Nino.clase_id == clase.id)).all()
    )
    return ClaseResumen(
        id=clase.id,
        nombre=clase.nombre,
        codigo=clase.codigo,
        total_ninos=total_ninos,
    )


def obtener_ninos_por_codigo(sesion: Session, codigo: str) -> ClaseNinosSalida | None:
    """Obtiene la clase y únicamente los alias de los niños inscritos en ella."""
    clase = _buscar_clase_por_codigo(sesion, codigo)
    if clase is None or clase.id is None:
        return None
    ninos = sesion.exec(
        select(Nino).where(Nino.clase_id == clase.id).order_by(Nino.alias, Nino.id)
    ).all()
    return ClaseNinosSalida(
        clase_id=clase.id,
        nombre=clase.nombre,
        codigo=clase.codigo,
        ninos=[NinoResumen.model_validate(nino) for nino in ninos],
    )


def ingresar_nino(sesion: Session, datos: IngresoEntrada) -> IngresoSalida | None:
    """Valida código de clase y alias de esa clase; actualiza el avatar elegido."""
    clase = _buscar_clase_por_codigo(sesion, datos.codigo)
    if clase is None or clase.id is None:
        return None

    nino = sesion.exec(
        select(Nino).where(Nino.clase_id == clase.id, Nino.alias == datos.alias)
    ).first()
    if nino is None or nino.id is None:
        return None

    nino.avatar = datos.avatar
    sesion.add(nino)
    sesion.commit()
    sesion.refresh(nino)

    return IngresoSalida(
        nino_id=nino.id,
        alias=nino.alias,
        avatar=nino.avatar,
        clase_id=clase.id,
        clase_nombre=clase.nombre,
        codigo=clase.codigo,
    )


def listar_ninos(sesion: Session) -> list[NinoResumen]:
    """Devuelve todos los niños registrados para el selector del docente."""
    ninos = sesion.exec(select(Nino).order_by(Nino.alias, Nino.id)).all()
    return [NinoResumen.model_validate(nino) for nino in ninos]


def armar_partida(sesion: Session, actividad_id: int) -> PartidaSalida | None:
    """Genera las cartas mezcladas (enunciado y respuesta correcta) de una actividad."""
    consulta = (
        select(Actividad)
        .where(Actividad.id == actividad_id)
        .options(selectinload(Actividad.preguntas))
    )
    actividad = sesion.exec(consulta).first()
    if actividad is None or actividad.id is None or not actividad.preguntas:
        return None

    preguntas_seleccionadas = sorted(actividad.preguntas, key=lambda p: p.id or 0)[:6]
    cartas: list[CartaTablero] = []
    for pregunta in preguntas_seleccionadas:
        assert pregunta.id is not None
        cartas.append(
            CartaTablero(
                id_carta=f"e-{pregunta.id}",
                pareja_id=pregunta.id,
                tipo="enunciado",
                texto=pregunta.enunciado,
            )
        )
        cartas.append(
            CartaTablero(
                id_carta=f"r-{pregunta.id}",
                pareja_id=pregunta.id,
                tipo="respuesta",
                texto=pregunta.respuesta_correcta,
            )
        )

    random.shuffle(cartas)
    return PartidaSalida(
        actividad_id=actividad.id,
        titulo=actividad.titulo,
        descripcion=actividad.descripcion,
        total_parejas=len(preguntas_seleccionadas),
        cartas=cartas,
    )


def obtener_actividad_para_jugar(
    sesion: Session, actividad_id: int
) -> ActividadJugarSalida | None:
    """Entrega la actividad y sus preguntas ordenadas sin incluir la respuesta correcta."""
    consulta = (
        select(Actividad)
        .where(Actividad.id == actividad_id)
        .options(selectinload(Actividad.preguntas))
    )
    actividad = sesion.exec(consulta).first()
    if actividad is None or actividad.id is None:
        return None
    preguntas = sorted(actividad.preguntas, key=lambda p: p.id or 0)
    return ActividadJugarSalida(
        id=actividad.id,
        titulo=actividad.titulo,
        descripcion=actividad.descripcion,
        preguntas=[
            PreguntaJugar(
                id=p.id,
                enunciado=p.enunciado,
                opciones=list(p.opciones),
            )
            for p in preguntas
            if p.id is not None
        ],
    )


def verificar_respuesta(
    sesion: Session, actividad_id: int, pregunta_id: int, respuesta: str
) -> RespuestaSalida | None:
    """Verifica si la respuesta corresponde a la pregunta de la actividad."""
    pregunta = sesion.exec(
        select(Pregunta).where(
            Pregunta.id == pregunta_id,
            Pregunta.actividad_id == actividad_id,
        )
    ).first()
    if pregunta is None:
        return None
    return RespuestaSalida(
        correcta=respuesta == pregunta.respuesta_correcta,
        respuesta_correcta=pregunta.respuesta_correcta,
    )


def registrar_intento(
    sesion: Session, nino_id: int, datos: IntentoEntrada
) -> IntentoSalida | None:
    """Guarda un intento del niño en sesión con la hora de Colombia."""
    nino = sesion.get(Nino, nino_id)
    actividad = sesion.get(Actividad, datos.actividad_id)
    if nino is None or actividad is None:
        return None

    intento = Intento(
        nino_id=nino_id,
        actividad_id=datos.actividad_id,
        aciertos=datos.aciertos,
        total=datos.total,
        duracion_segundos=datos.duracion_segundos,
        fecha=ahora_colombia(),
    )
    sesion.add(intento)
    sesion.commit()
    sesion.refresh(intento)
    assert intento.id is not None

    porcentaje = round((intento.aciertos * 100) / intento.total)
    return IntentoSalida(
        id=intento.id,
        actividad_id=intento.actividad_id,
        aciertos=intento.aciertos,
        total=intento.total,
        porcentaje=porcentaje,
        fecha=intento.fecha,
    )


def obtener_progreso_nino(sesion: Session, nino_id: int) -> ProgresoSalida | None:
    """Calcula métricas acumuladas e historial de intentos de un niño."""
    nino = sesion.get(Nino, nino_id)
    if nino is None or nino.id is None:
        return None

    intentos = sesion.exec(
        select(Intento)
        .where(Intento.nino_id == nino_id)
        .order_by(Intento.fecha.desc(), Intento.id.desc())
    ).all()

    total_aciertos = sum(intento.aciertos for intento in intentos)
    total_preguntas = sum(intento.total for intento in intentos)
    porcentaje = round((total_aciertos / total_preguntas) * 100, 1) if total_preguntas > 0 else 0.0
    actividades_completadas = len({intento.actividad_id for intento in intentos})
    tiempo_total = sum(intento.duracion_segundos for intento in intentos)

    historial = [
        IntentoSalida(
            id=intento.id or 0,
            actividad_id=intento.actividad_id,
            aciertos=intento.aciertos,
            total=intento.total,
            porcentaje=round((intento.aciertos * 100) / intento.total)
            if intento.total > 0
            else 0,
            fecha=intento.fecha,
        )
        for intento in intentos
    ]

    return ProgresoSalida(
        nino_id=nino.id,
        alias=nino.alias,
        avatar=nino.avatar,
        total_intentos=len(intentos),
        total_aciertos=total_aciertos,
        total_preguntas=total_preguntas,
        porcentaje_aciertos=porcentaje,
        actividades_completadas=actividades_completadas,
        tiempo_juego_segundos=tiempo_total,
        intentos=historial,
    )
