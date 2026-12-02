"""Registro e inicio de sesión local para EduAsistente."""
from __future__ import annotations

import hashlib
import secrets
import re
from datetime import datetime
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[2]
ARCHIVO_USUARIOS = RAIZ / "data" / "usuarios.txt"


def _normalizar_correo(correo: str) -> str:
    return correo.strip().lower()


def _leer_usuarios() -> list[dict[str, str]]:
    if not ARCHIVO_USUARIOS.exists():
        return []

    usuarios = []
    for linea in ARCHIVO_USUARIOS.read_text(encoding="utf-8").splitlines():
        if not linea.strip():
            continue
        partes = linea.split("|")
        if len(partes) == 5:
            usuarios.append(
                {
                    "nombre": partes[0],
                    "correo": partes[1],
                    "salt": partes[2],
                    "hash": partes[3],
                    "creado": partes[4],
                }
            )
    return usuarios


def _codificar_password(password: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        100_000,
    ).hex()


def validar_datos(nombre: str, correo: str, password: str) -> str | None:
    if any(c in nombre + correo for c in "|\r\n"):
        return "Nombre y correo no pueden contener saltos de línea ni el carácter |."
    if len(nombre.strip()) < 2:
        return "Ingresa tu nombre completo."
    if not re.fullmatch(r"[^\s@|]+@[^\s@|]+\.[^\s@|]+", correo):
        return "Ingresa un correo válido."
    if len(password) < 6:
        return "La contraseña debe tener al menos 6 caracteres."
    return None


def registrar_usuario(nombre: str, correo: str, password: str) -> tuple[bool, str]:
    nombre = nombre.strip()
    correo = _normalizar_correo(correo)
    error = validar_datos(nombre, correo, password)
    if error:
        return False, error

    if any(u["correo"] == correo for u in _leer_usuarios()):
        return False, "Ya existe una cuenta con ese correo."

    salt = secrets.token_hex(16)
    password_hash = _codificar_password(password, salt)
    creado = datetime.now().strftime("%Y-%m-%d %H:%M")
    ARCHIVO_USUARIOS.parent.mkdir(parents=True, exist_ok=True)
    with ARCHIVO_USUARIOS.open("a", encoding="utf-8") as archivo:
        archivo.write(f"{nombre}|{correo}|{salt}|{password_hash}|{creado}\n")
    return True, "Cuenta creada correctamente."


def iniciar_sesion(correo: str, password: str) -> dict[str, str] | None:
    correo = _normalizar_correo(correo)
    for usuario in _leer_usuarios():
        if usuario["correo"] == correo:
            if secrets.compare_digest(
                _codificar_password(password, usuario["salt"]),
                usuario["hash"],
            ):
                return {k: usuario[k] for k in ("nombre", "correo")}
            return None
    return None
