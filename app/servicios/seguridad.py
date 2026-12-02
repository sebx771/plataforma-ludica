"""Utilidades de hash y verificación de contraseñas con PBKDF2-SHA256."""

import hashlib
import hmac
import secrets

ITERACIONES_PBKDF2 = 600_000


def generar_hash(contrasena: str) -> str:
    """Genera un hash PBKDF2-SHA256 con sal aleatoria de 16 bytes."""
    sal = secrets.token_hex(16)
    derivado = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        sal.encode("utf-8"),
        ITERACIONES_PBKDF2,
    ).hex()
    return f"pbkdf2_sha256${ITERACIONES_PBKDF2}${sal}${derivado}"


def verificar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    """Verifica una contraseña contra el hash almacenado usando comparación constante."""
    partes = hash_guardado.split("$")
    if len(partes) != 4 or partes[0] != "pbkdf2_sha256":
        return False
    _, iteraciones_str, sal, hash_esperado = partes
    try:
        iteraciones = int(iteraciones_str)
    except ValueError:
        return False
    derivado = hashlib.pbkdf2_hmac(
        "sha256",
        contrasena.encode("utf-8"),
        sal.encode("utf-8"),
        iteraciones,
    ).hex()
    return hmac.compare_digest(derivado, hash_esperado)
