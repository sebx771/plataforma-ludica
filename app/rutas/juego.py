"""Endpoints REST para ingreso del niño, tablero de juego, intentos y progreso."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session

from app.db import obtener_sesion
from app.servicios import juego as servicio
from app.servicios.juego import (
    ClaseResumen,
    IntentoEntrada,
    IntentoSalida,
    NinoResumen,
    PartidaSalida,
    ProgresoSalida,
)

router = APIRouter(tags=["Juego"])

SesionDep = Annotated[Session, Depends(obtener_sesion)]


@router.get("/api/clases/{codigo}", response_model=ClaseResumen, tags=["Clases"])
def consultar_clase(codigo: str, sesion: SesionDep) -> ClaseResumen:
    """Consulta la información básica de una clase por su código."""
    resultado = servicio.consultar_clase(sesion, codigo)
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Código de clase no encontrado.",
        )
    return resultado


@router.get("/api/actividades/{actividad_id}/partida", response_model=PartidaSalida)
def obtener_partida(actividad_id: int, sesion: SesionDep) -> PartidaSalida:
    """Arma el tablero de cartas mezcladas para una actividad."""
    partida = servicio.armar_partida(sesion, actividad_id)
    if partida is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada o sin preguntas.",
        )
    return partida


@router.post("/api/intentos", response_model=IntentoSalida, status_code=status.HTTP_201_CREATED)
def crear_intento(datos: IntentoEntrada, sesion: SesionDep) -> IntentoSalida:
    """Registra un intento completado por un niño."""
    intento = servicio.registrar_intento(sesion, datos)
    if intento is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Niño o actividad no encontrados.",
        )
    return intento


@router.get("/api/ninos", response_model=list[NinoResumen])
def listar_ninos(sesion: SesionDep) -> list[NinoResumen]:
    """Lista los alias de niños disponibles para consulta del docente."""
    return servicio.listar_ninos(sesion)


@router.get("/api/ninos/{nino_id}/progreso", response_model=ProgresoSalida)
def consultar_progreso(nino_id: int, sesion: SesionDep) -> ProgresoSalida:
    """Devuelve métricas acumuladas e historial de intentos de un niño."""
    progreso = servicio.obtener_progreso_nino(sesion, nino_id)
    if progreso is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Niño no encontrado.",
        )
    return progreso
