"""Lógica de negocio para la entrada del niño con código de clase, alias y avatar."""

from typing import Literal

from pydantic import BaseModel, ConfigDict
from sqlalchemy import func
from sqlmodel import Session, select

from app.modelos import Clase, Nino

AVATARES_PERMITIDOS: tuple[str, ...] = (
    "colibri",
    "tortuga",
    "delfin",
    "jaguar",
    "buho",
    "rana",
)

AvatarPermitido = Literal["colibri", "tortuga", "delfin", "jaguar", "buho", "rana"]


class NinoSalida(BaseModel):
    """Representación pública de un niño."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    alias: str
    avatar: str


class IngresoEntrada(BaseModel):
    """Datos requeridos para abrir sesión como niño."""

    codigo: str
    nino_id: int
    avatar: AvatarPermitido


def buscar_clase_por_codigo(sesion: Session, codigo: str) -> Clase | None:
    """Busca una clase por su código sin distinguir mayúsculas o minúsculas."""
    codigo_limpio = codigo.strip().upper()
    if not codigo_limpio:
        return None
    return sesion.exec(
        select(Clase).where(func.upper(Clase.codigo) == codigo_limpio)
    ).first()


def listar_ninos_clase(sesion: Session, codigo: str) -> list[NinoSalida] | None:
    """Lista los niños de una clase ordenados por id, o None si la clase no existe."""
    clase = buscar_clase_por_codigo(sesion, codigo)
    if clase is None or clase.id is None:
        return None
    ninos = sesion.exec(
        select(Nino).where(Nino.clase_id == clase.id).order_by(Nino.id)
    ).all()
    return [NinoSalida.model_validate(nino) for nino in ninos]


def ingresar_nino(
    sesion: Session, codigo: str, nino_id: int, avatar: str
) -> NinoSalida | None:
    """Valida que el niño pertenezca a la clase, guarda su avatar y devuelve sus datos."""
    if avatar not in AVATARES_PERMITIDOS:
        return None
    clase = buscar_clase_por_codigo(sesion, codigo)
    if clase is None or clase.id is None:
        return None
    nino = sesion.exec(
        select(Nino).where(Nino.id == nino_id, Nino.clase_id == clase.id)
    ).first()
    if nino is None or nino.id is None:
        return None
    nino.avatar = avatar
    sesion.add(nino)
    sesion.commit()
    sesion.refresh(nino)
    return NinoSalida.model_validate(nino)
