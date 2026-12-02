"""Páginas HTML de la aplicación."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, Request, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app import proyecto
from app.modelos import Docente, Nino
from app.rutas.dependencias import SesionDep
from app.servicios import actividades as servicio_actividades
from app.servicios import docentes as servicio_docentes
from app.servicios import ninos as servicio_ninos
from app.servicios import reporte as servicio_reporte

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


@router.get("/entrar", response_class=HTMLResponse)
def pagina_entrar(request: Request):
    """Formulario para ingresar el código de la clase."""
    return plantillas.TemplateResponse(
        request, "entrar.html", {**_contexto_proyecto(), "aviso": None}
    )


@router.post("/entrar")
def enviar_codigo(codigo: Annotated[str, Form()]) -> RedirectResponse:
    """Redirige a la selección de alias y avatar con el código en mayúsculas."""
    codigo_limpio = codigo.strip().upper()
    return RedirectResponse(
        url=f"/entrar/{codigo_limpio}", status_code=status.HTTP_303_SEE_OTHER
    )


@router.get("/entrar/{codigo}", response_class=HTMLResponse)
def pagina_elegir(request: Request, codigo: str, sesion: SesionDep):
    """Muestra los alias de la clase y los avatares disponibles."""
    codigo_limpio = codigo.strip().upper()
    ninos = servicio_ninos.listar_ninos_clase(sesion, codigo_limpio)
    if ninos is None:
        return plantillas.TemplateResponse(
            request,
            "entrar.html",
            {
                **_contexto_proyecto(),
                "aviso": f"No encontramos una clase con el código {codigo_limpio}.",
            },
        )
    return plantillas.TemplateResponse(
        request,
        "elegir.html",
        {
            **_contexto_proyecto(),
            "codigo": codigo_limpio,
            "ninos": ninos,
            "avatares": servicio_ninos.AVATARES_PERMITIDOS,
        },
    )


@router.post("/entrar/{codigo}")
def procesar_ingreso(
    request: Request,
    codigo: str,
    nino_id: Annotated[int, Form()],
    avatar: Annotated[str, Form()],
    sesion: SesionDep,
) -> RedirectResponse:
    """Guarda el avatar, abre la sesión del niño y redirige a /juego."""
    codigo_limpio = codigo.strip().upper()
    nino = servicio_ninos.ingresar_nino(sesion, codigo_limpio, nino_id, avatar)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    request.session["nino_id"] = nino.id
    return RedirectResponse(url="/juego", status_code=status.HTTP_303_SEE_OTHER)


def _nino_en_sesion(request: Request, sesion: SesionDep) -> Nino | None:
    """Devuelve el niño en sesión o None si no ha ingresado."""
    nino_id = request.session.get("nino_id")
    if not isinstance(nino_id, int):
        return None
    return sesion.get(Nino, nino_id)


@router.get("/juego", response_class=HTMLResponse)
def pagina_juego(request: Request, sesion: SesionDep):
    """Pantalla principal del niño con su saludo, avatar y lista de actividades."""
    nino = _nino_en_sesion(request, sesion)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    actividades = servicio_actividades.listar_actividades(sesion)
    return plantillas.TemplateResponse(
        request,
        "juego.html",
        {**_contexto_proyecto(), "nino": nino, "actividades": actividades},
    )


@router.get("/juego/{actividad_id}", response_class=HTMLResponse)
def pagina_jugar(request: Request, actividad_id: int, sesion: SesionDep):
    """Pantalla para jugar una actividad específica."""
    nino = _nino_en_sesion(request, sesion)
    if nino is None:
        return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)
    actividad = servicio_actividades.obtener_actividad(sesion, actividad_id)
    if actividad is None:
        return RedirectResponse(url="/juego", status_code=status.HTTP_303_SEE_OTHER)
    return plantillas.TemplateResponse(
        request,
        "jugar.html",
        {**_contexto_proyecto(), "nino": nino, "actividad": actividad},
    )


@router.post("/salir")
def salir_juego(request: Request) -> RedirectResponse:
    """Cierra la sesión del niño y redirige a /entrar."""
    request.session.pop("nino_id", None)
    return RedirectResponse(url="/entrar", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/nino", response_class=HTMLResponse)
def vista_nino(request: Request):
    """Flujo del niño: ingreso por clase/alias/avatar y tablero de Memoria de parejas."""
    return plantillas.TemplateResponse(request, "nino.html", _contexto_proyecto())


def _docente_en_sesion(request: Request, sesion: SesionDep) -> Docente | None:
    """Devuelve el docente en sesión o None si no ha ingresado."""
    docente_id = request.session.get("docente_id")
    if not isinstance(docente_id, int):
        return None
    return sesion.get(Docente, docente_id)


@router.get("/docente/reporte", response_class=HTMLResponse)
def pagina_docente_reporte(
    request: Request, sesion: SesionDep, alias: str | None = None
):
    """Página del reporte de progreso para el docente autenticado."""
    docente = _docente_en_sesion(request, sesion)
    if docente is None:
        return RedirectResponse(
            url="/docente/ingreso", status_code=status.HTTP_303_SEE_OTHER
        )
    filas = servicio_reporte.obtener_reporte(sesion, alias)
    return plantillas.TemplateResponse(
        request,
        "reporte.html",
        {**_contexto_proyecto(), "filas": filas, "alias": alias or ""},
    )


@router.get("/docente/ingreso", response_class=HTMLResponse)
def pagina_docente_ingreso(request: Request):
    """Formulario de ingreso para el docente."""
    return plantillas.TemplateResponse(
        request, "docente_ingreso.html", {**_contexto_proyecto(), "aviso": None}
    )


@router.post("/docente/ingreso")
def procesar_docente_ingreso(
    request: Request,
    usuario: Annotated[str, Form()],
    contrasena: Annotated[str, Form()],
    sesion: SesionDep,
):
    """Autentica al docente y redirige al reporte si las credenciales son válidas."""
    docente = servicio_docentes.autenticar(sesion, usuario, contrasena)
    if docente is None or docente.id is None:
        return plantillas.TemplateResponse(
            request,
            "docente_ingreso.html",
            {**_contexto_proyecto(), "aviso": "Usuario o contraseña incorrectos."},
            status_code=status.HTTP_401_UNAUTHORIZED,
        )
    request.session["docente_id"] = docente.id
    return RedirectResponse(url="/docente/reporte", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/docente/salir")
def salir_docente_pagina(request: Request) -> RedirectResponse:
    """Cierra la sesión del docente y redirige a /docente/ingreso."""
    request.session.pop("docente_id", None)
    return RedirectResponse(url="/docente/ingreso", status_code=status.HTTP_303_SEE_OTHER)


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
