"""Endpoints específicos de la mecánica Memoria de parejas."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlmodel import select

from app.modelos import Actividad, Nino, Pregunta
from app.rutas.dependencias import SesionDep, nino_actual
from app.servicios import mecanica

router = APIRouter(tags=["Memoria"])

NinoDep = Annotated[Nino, Depends(nino_actual)]


class ResultadoMemoriaEntrada(BaseModel):
    """Resultado de una pareja durante la partida de memoria."""

    pregunta_id: int
    primer_intento: bool


class ResultadoMemoriaSalida(BaseModel):
    """Contador actualizado de fallos para la pregunta."""

    pregunta_id: int
    fallos: int


class ParejaTablero(BaseModel):
    """Elemento de pareja incluido en el tablero."""

    pregunta_id: int
    enunciado: str
    respuesta: str


class TableroSalida(BaseModel):
    """Tablero ordenado de parejas para la actividad."""

    parejas: list[ParejaTablero]


@router.post("/api/memoria/resultado", response_model=ResultadoMemoriaSalida)
def registrar_resultado_memoria(
    datos: ResultadoMemoriaEntrada, nino: NinoDep, sesion: SesionDep
) -> ResultadoMemoriaSalida:
    """Registra un fallo o un acierto al primer intento para una pregunta."""
    assert nino.id is not None
    pregunta = sesion.get(Pregunta, datos.pregunta_id)
    if pregunta is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pregunta no encontrada.",
        )
    if datos.primer_intento:
        fallos = mecanica.registrar_acierto_primer_intento(
            sesion, nino.id, datos.pregunta_id
        )
    else:
        fallos = mecanica.registrar_fallo(sesion, nino.id, datos.pregunta_id)
    return ResultadoMemoriaSalida(pregunta_id=datos.pregunta_id, fallos=fallos)


@router.get("/api/actividades/{actividad_id}/tablero", response_model=TableroSalida)
def obtener_tablero(
    actividad_id: int, nino: NinoDep, sesion: SesionDep
) -> TableroSalida:
    """Devuelve las parejas del tablero en el orden definido por seleccionar_parejas."""
    assert nino.id is not None
    actividad = sesion.get(Actividad, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    ids_parejas = mecanica.seleccionar_parejas(sesion, nino.id, actividad_id)
    preguntas_por_id = {
        p.id: p
        for p in sesion.exec(
            select(Pregunta).where(Pregunta.actividad_id == actividad_id)
        ).all()
        if p.id is not None
    }
    parejas = [
        ParejaTablero(
            pregunta_id=pid,
            enunciado=preguntas_por_id[pid].enunciado,
            respuesta=preguntas_por_id[pid].respuesta_correcta,
        )
        for pid in ids_parejas
        if pid in preguntas_por_id
    ]
    return TableroSalida(parejas=parejas)
