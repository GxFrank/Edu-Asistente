"""Monitoreo IoT del aula (sensores simulados): temperatura, humedad, CO2 y ruido.

Los datos se generan con un simulador para no depender de hardware. La función
`simular_lectura` tiene la misma forma que un mensaje MQTT/JSON de un ESP32,
así que se puede reemplazar por un suscriptor real sin cambiar el resto.
"""
from __future__ import annotations

import random
import math
from datetime import datetime, timedelta

import pandas as pd

LIMITES = {
    "temperatura": (18.0, 27.0),   # °C
    "humedad": (30.0, 70.0),       # %
    "co2": (400.0, 1000.0),        # ppm (>1000 = mala ventilación)
    "ruido": (30.0, 65.0),         # dB
}


def simular_lectura(rng: random.Random, momento: datetime, ocupacion: float = 0.6) -> dict:
    """Una lectura. `ocupacion` (0-1) sube CO2 y ruido, como en un aula llena."""
    return {
        "timestamp": momento,
        "temperatura": round(rng.gauss(22 + 4 * ocupacion, 1.2), 1),
        "humedad": round(rng.gauss(50, 6), 1),
        "co2": round(rng.gauss(450 + 700 * ocupacion, 80), 0),
        "ruido": round(rng.gauss(40 + 25 * ocupacion, 4), 1),
    }


def generar_serie(n: int = 60, seed: int | None = 42, ocupacion: float = 0.6) -> pd.DataFrame:
    if n < 1 or not 0 <= ocupacion <= 1:
        raise ValueError("Se requiere al menos una lectura y ocupación entre 0 y 1.")
    rng = random.Random(seed)
    inicio = datetime.now() - timedelta(minutes=n)
    filas = [simular_lectura(rng, inicio + timedelta(minutes=i), ocupacion) for i in range(n)]
    return pd.DataFrame(filas).set_index("timestamp")


def evaluar_alertas(lectura: dict) -> list[str]:
    alertas = []
    for variable, (minimo, maximo) in LIMITES.items():
        valor = lectura[variable]
        if not isinstance(valor, (float, int)) or not math.isfinite(valor):
            raise ValueError(f"Lectura no válida: {variable}")
        if valor > maximo:
            alertas.append(f"{variable} alta ({valor})")
        elif valor < minimo:
            alertas.append(f"{variable} baja ({valor})")
    return alertas


def recomendacion(alertas: list[str]) -> str:
    if not alertas:
        return "Condiciones adecuadas para el aprendizaje."
    texto = " ".join(alertas)
    consejos = []
    if "co2" in texto:
        consejos.append("abrir ventanas o ventilar el aula")
    if "temperatura alta" in texto:
        consejos.append("mejorar la ventilación")
    if "ruido" in texto:
        consejos.append("reducir el ruido")
    if "humedad" in texto:
        consejos.append("revisar la humedad")
    if "temperatura baja" in texto:
        consejos.append("abrigar el ambiente")
    return "Sugerencia: " + ", ".join(consejos) + "."
