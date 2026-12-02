"""Consulta de progreso por niño para el reporte del docente."""

from pydantic import BaseModel
from sqlmodel import Session, select

from app.modelos import Intento, Nino


class FilaReporte(BaseModel):
    """Resumen de progreso de un niño en la plataforma."""

    nino_id: int
    alias: str
    avatar: str
    intentos: int
    actividades_completadas: int
    tiempo_juego_segundos: int


def obtener_reporte(sesion: Session, alias: str | None = None) -> list[FilaReporte]:
    """Devuelve una fila por niño ordenada por alias, filtrable sin distinguir mayúsculas."""
    ninos = sesion.exec(select(Nino).order_by(Nino.alias)).all()
    filtro = alias.strip().lower() if alias else ""
    if filtro:
        ninos = [n for n in ninos if filtro in n.alias.lower()]

    filas: list[FilaReporte] = []
    for nino in ninos:
        assert nino.id is not None
        intentos = sesion.exec(
            select(Intento).where(Intento.nino_id == nino.id)
        ).all()
        filas.append(
            FilaReporte(
                nino_id=nino.id,
                alias=nino.alias,
                avatar=nino.avatar,
                intentos=len(intentos),
                actividades_completadas=len({i.actividad_id for i in intentos}),
                tiempo_juego_segundos=sum(i.duracion_segundos for i in intentos),
            )
        )
    return filas
