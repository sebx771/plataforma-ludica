"""Reglas de la mecánica Memoria de parejas."""

from sqlmodel import Session, select

from app.modelos import FalloPareja, Pregunta

MAX_PAREJAS_REPETIDAS = 3


def _obtener_registro(
    sesion: Session, nino_id: int, pregunta_id: int
) -> FalloPareja | None:
    return sesion.exec(
        select(FalloPareja).where(
            FalloPareja.nino_id == nino_id,
            FalloPareja.pregunta_id == pregunta_id,
        )
    ).first()


def fallos_de(sesion: Session, nino_id: int, pregunta_id: int) -> int:
    """Devuelve los fallos acumulados de la pareja para el niño."""
    registro = _obtener_registro(sesion, nino_id, pregunta_id)
    return registro.fallos if registro is not None else 0


def registrar_fallo(sesion: Session, nino_id: int, pregunta_id: int) -> int:
    """Suma 1 al contador de fallos de la pareja para el niño y devuelve el nuevo valor."""
    registro = _obtener_registro(sesion, nino_id, pregunta_id)
    if registro is None:
        registro = FalloPareja(nino_id=nino_id, pregunta_id=pregunta_id, fallos=1)
    else:
        registro.fallos += 1
    sesion.add(registro)
    sesion.commit()
    sesion.refresh(registro)
    return registro.fallos


def registrar_acierto_primer_intento(
    sesion: Session, nino_id: int, pregunta_id: int
) -> int:
    """Resta 1 al contador de fallos sin bajar de 0 y devuelve el nuevo valor."""
    registro = _obtener_registro(sesion, nino_id, pregunta_id)
    if registro is None:
        return 0
    registro.fallos = max(0, registro.fallos - 1)
    sesion.add(registro)
    sesion.commit()
    sesion.refresh(registro)
    return registro.fallos


def seleccionar_parejas(
    sesion: Session, nino_id: int, actividad_id: int
) -> list[int]:
    """Devuelve los id de las preguntas del tablero para el niño."""
    preguntas = sesion.exec(
        select(Pregunta)
        .where(Pregunta.actividad_id == actividad_id)
        .order_by(Pregunta.id)
    ).all()
    base = [p.id for p in preguntas if p.id is not None]
    con_fallos = []
    for pregunta_id in base:
        fallos = fallos_de(sesion, nino_id, pregunta_id)
        if fallos > 0:
            con_fallos.append((fallos, pregunta_id))
    con_fallos.sort(key=lambda item: (-item[0], item[1]))
    repetidas = [pregunta_id for _, pregunta_id in con_fallos[:MAX_PAREJAS_REPETIDAS]]
    return base + repetidas


def al_registrar_intento(sesion: Session, nino_id: int) -> None:
    """Gancho llamado después de guardar cada intento."""
    return None


def progreso(sesion: Session, nino_id: int) -> dict[str, dict[str, int]]:
    """Devuelve las parejas del niño que tienen fallos mayores que 0."""
    registros = sesion.exec(
        select(FalloPareja)
        .where(FalloPareja.nino_id == nino_id, FalloPareja.fallos > 0)
        .order_by(FalloPareja.pregunta_id)
    ).all()
    return {
        "fallos": {str(registro.pregunta_id): registro.fallos for registro in registros}
    }
