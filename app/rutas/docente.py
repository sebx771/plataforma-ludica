"""Endpoints REST para autenticación y reporte del docente."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from pydantic import BaseModel

from app.modelos import Docente
from app.rutas.dependencias import SesionDep, docente_actual
from app.servicios import docentes as servicio
from app.servicios import reporte as servicio_reporte
from app.servicios.reporte import FilaReporte

router = APIRouter(tags=["Docente"])

DocenteDep = Annotated[Docente, Depends(docente_actual)]


class DocenteIngresoEntrada(BaseModel):
    """Credenciales para iniciar sesión como docente."""

    usuario: str
    contrasena: str


class DocenteIngresoSalida(BaseModel):
    """Respuesta al iniciar sesión como docente."""

    usuario: str


@router.post("/api/docente/ingreso", response_model=DocenteIngresoSalida)
def ingresar_docente(
    datos: DocenteIngresoEntrada, request: Request, sesion: SesionDep
) -> DocenteIngresoSalida:
    """Valida credenciales del docente y abre su sesión."""
    docente = servicio.autenticar(sesion, datos.usuario, datos.contrasena)
    if docente is None or docente.id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos.",
        )
    request.session["docente_id"] = docente.id
    return DocenteIngresoSalida(usuario=docente.usuario)


@router.post("/api/docente/salida", status_code=status.HTTP_204_NO_CONTENT)
def salir_docente(request: Request) -> Response:
    """Cierra la sesión del docente."""
    request.session.pop("docente_id", None)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/api/reporte", response_model=list[FilaReporte])
def obtener_reporte(
    _docente: DocenteDep, sesion: SesionDep, alias: str | None = None
) -> list[FilaReporte]:
    """Devuelve el progreso acumulado de cada niño, filtrable por alias."""
    return servicio_reporte.obtener_reporte(sesion, alias)
