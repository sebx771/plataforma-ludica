"""Endpoints REST para la pantalla de juego, respuestas e intentos."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from app.modelos import Nino
from app.rutas.dependencias import SesionDep, nino_actual
from app.servicios import juego as servicio
from app.servicios import mecanica
from app.servicios.juego import (
    ActividadJugarSalida,
    ClaseResumen,
    IntentoEntrada,
    IntentoSalida,
    NinoResumen,
    PartidaSalida,
    ProgresoSalida,
    RespuestaEntrada,
    RespuestaSalida,
)

router = APIRouter(tags=["Juego"])

NinoDep = Annotated[Nino, Depends(nino_actual)]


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


@router.get("/api/actividades/{actividad_id}/jugar", response_model=ActividadJugarSalida)
def jugar_actividad(
    actividad_id: int, _nino: NinoDep, sesion: SesionDep
) -> ActividadJugarSalida:
    """Entrega las preguntas de la actividad sin incluir la respuesta correcta."""
    actividad = servicio.obtener_actividad_para_jugar(sesion, actividad_id)
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return actividad


@router.post("/api/actividades/{actividad_id}/respuestas", response_model=RespuestaSalida)
def responder_pregunta(
    actividad_id: int,
    datos: RespuestaEntrada,
    _nino: NinoDep,
    sesion: SesionDep,
) -> RespuestaSalida:
    """Verifica en el servidor si la respuesta elegida es correcta."""
    resultado = servicio.verificar_respuesta(
        sesion, actividad_id, datos.pregunta_id, datos.respuesta
    )
    if resultado is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pregunta no encontrada en esta actividad.",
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
def crear_intento(
    datos: IntentoEntrada, nino: NinoDep, sesion: SesionDep
) -> IntentoSalida:
    """Registra un intento completado por el niño de la sesión."""
    assert nino.id is not None
    intento = servicio.registrar_intento(sesion, nino.id, datos)
    if intento is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    mecanica.al_registrar_intento(sesion, nino.id)
    return intento


@router.get("/api/progreso")
def obtener_progreso(nino: NinoDep, sesion: SesionDep) -> dict:
    """Devuelve el estado de la mecánica para el niño en sesión."""
    assert nino.id is not None
    return mecanica.progreso(sesion, nino.id)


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
