"""Endpoints REST para la entrada y sesión del niño."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status

from app.modelos import Nino
from app.rutas.dependencias import SesionDep, nino_actual
from app.servicios import ninos as servicio
from app.servicios.ninos import IngresoEntrada, NinoSalida

router = APIRouter(tags=["Niños"])


@router.get("/api/clases/{codigo}/ninos", response_model=list[NinoSalida])
def listar_ninos(codigo: str, sesion: SesionDep) -> list[NinoSalida]:
    """Lista los niños de la clase indicada ordenados por id."""
    ninos = servicio.listar_ninos_clase(sesion, codigo)
    if ninos is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Código de clase no encontrado.",
        )
    return ninos


@router.post("/api/ingreso", response_model=NinoSalida)
def ingresar(datos: IngresoEntrada, request: Request, sesion: SesionDep) -> NinoSalida:
    """Guarda el avatar elegido y abre la sesión del niño."""
    nino = servicio.ingresar_nino(sesion, datos.codigo, datos.nino_id, datos.avatar)
    if nino is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="La clase no existe o el niño no pertenece a ella.",
        )
    request.session["nino_id"] = nino.id
    return nino


@router.get("/api/yo", response_model=NinoSalida)
def yo(nino: Annotated[Nino, Depends(nino_actual)]) -> NinoSalida:
    """Devuelve los datos del niño de la sesión actual."""
    return NinoSalida.model_validate(nino)


@router.post("/api/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir(request: Request) -> Response:
    """Cierra la sesión del niño."""
    request.session.pop("nino_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
