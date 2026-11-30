"""Páginas HTML de la aplicación."""

from pathlib import Path

from fastapi import APIRouter, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.templating import Jinja2Templates

from app import proyecto

CARPETA_APP = Path(__file__).resolve().parent.parent
plantillas = Jinja2Templates(directory=CARPETA_APP / "templates")

router = APIRouter(include_in_schema=False)


def _contexto_proyecto() -> dict[str, str]:
    """Devuelve los datos comunes del proyecto para todas las vistas HTML."""
    return {
        "aprendiz": proyecto.APRENDIZ,
        "curso": proyecto.CURSO,
        "mecanica": proyecto.MECANICA,
        "version": proyecto.VERSION,
    }


@router.get("/", response_class=HTMLResponse)
def inicio(request: Request):
    """Portada principal con acceso a los roles Niño y Docente."""
    return plantillas.TemplateResponse(request, "inicio.html", _contexto_proyecto())


@router.get("/nino", response_class=HTMLResponse)
def vista_nino(request: Request):
    """Flujo del niño: ingreso por clase/alias/avatar y tablero de Memoria de parejas."""
    return plantillas.TemplateResponse(request, "nino.html", _contexto_proyecto())


@router.get("/docente", response_class=HTMLResponse)
def vista_docente(request: Request):
    """Panel del docente: gestión de actividades y progreso individual."""
    return plantillas.TemplateResponse(request, "docente.html", _contexto_proyecto())


@router.get("/sw.js")
def service_worker():
    """El service worker se sirve desde la raíz para controlar todo el sitio."""
    return FileResponse(
        CARPETA_APP / "static" / "sw.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )
