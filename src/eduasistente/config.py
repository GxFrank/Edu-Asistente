"""Configuración local compartida; las variables del sistema tienen prioridad."""
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[2]


def cargar_configuracion(ruta=None):
    return load_dotenv(ruta or RAIZ / ".env", override=False)
