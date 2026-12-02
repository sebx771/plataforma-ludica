"""Endpoints REST para la gestión de actividades del docente (H1)."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Response, status

from app.modelos import Docente
from app.rutas.dependencias import SesionDep, docente_actual
from app.servicios import actividades as servicio
from app.servicios.actividades import ActividadEntrada, ActividadSalida

router = APIRouter(prefix="/api/actividades", tags=["Actividades"])

DocenteDep = Annotated[Docente, Depends(docente_actual)]


def _exigir_actividad(actividad: ActividadSalida | None) -> ActividadSalida:
    """Devuelve la actividad o lanza 404 si no existe."""
    if actividad is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return actividad


@router.get("", response_model=list[ActividadSalida])
def listar_actividades(sesion: SesionDep) -> list[ActividadSalida]:
    """Lista las actividades ordenadas por su campo orden junto con sus preguntas."""
    return servicio.listar_actividades(sesion)


@router.post("", response_model=ActividadSalida, status_code=status.HTTP_201_CREATED)
def crear_actividad(
    datos: ActividadEntrada, sesion: SesionDep, _docente: DocenteDep
) -> ActividadSalida:
    """Crea una nueva actividad con sus preguntas."""
    return servicio.crear_actividad(sesion, datos)


@router.get("/{actividad_id}", response_model=ActividadSalida)
def obtener_actividad(actividad_id: int, sesion: SesionDep) -> ActividadSalida:
    """Consulta una actividad específica por su identificador."""
    return _exigir_actividad(servicio.obtener_actividad(sesion, actividad_id))


@router.put("/{actividad_id}", response_model=ActividadSalida)
def actualizar_actividad(
    actividad_id: int,
    datos: ActividadEntrada,
    sesion: SesionDep,
    _docente: DocenteDep,
) -> ActividadSalida:
    """Reemplaza los datos y preguntas de una actividad existente."""
    return _exigir_actividad(servicio.actualizar_actividad(sesion, actividad_id, datos))


@router.delete("/{actividad_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_actividad(
    actividad_id: int, sesion: SesionDep, _docente: DocenteDep
) -> Response:
    """Elimina una actividad y sus preguntas asociadas."""
    if not servicio.eliminar_actividad(sesion, actividad_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Actividad no encontrada.",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
