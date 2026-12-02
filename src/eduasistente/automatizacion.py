"""Bot de automatización (RPA): lee notas/asistencia, detecta riesgo y genera reportes y correos."""
from __future__ import annotations

import os
import smtplib
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

import pandas as pd

from . import ia

UMBRAL_NOTA = 11      # escala vigesimal: 11 aprueba
UMBRAL_ASISTENCIA = 70  # % mínimo recomendado


def cargar_estudiantes(ruta) -> pd.DataFrame:
    df = pd.read_csv(ruta)
    requeridas = {"id", "nombre", "curso", "correo", "nota1", "nota2", "nota3", "asistencia"}
    faltan = requeridas - set(df.columns)
    if faltan:
        raise ValueError(f"Faltan columnas en el CSV: {sorted(faltan)}")
    if df.empty:
        raise ValueError("El CSV no contiene estudiantes.")
    if len(df) > 5000:
        raise ValueError("El máximo por archivo es 5000 estudiantes.")
    for columna in ("id", "nombre", "curso", "correo"):
        if df[columna].isna().any():
            raise ValueError(f"Hay valores vacíos en {columna}.")
        df[columna] = df[columna].astype(str).str.strip()
        if df[columna].eq("").any() or df[columna].str.contains(r"[\r\n]", regex=True).any():
            raise ValueError(f"Hay valores vacíos o saltos de línea en {columna}.")
    if df["id"].duplicated().any():
        raise ValueError("Los identificadores deben ser únicos.")
    if not df["correo"].str.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+").all():
        raise ValueError("Hay correos con formato inválido.")
    for columna in ("nota1", "nota2", "nota3", "asistencia"):
        df[columna] = pd.to_numeric(df[columna], errors="coerce")
        maximo = 100 if columna == "asistencia" else 20
        if not df[columna].between(0, maximo).all():
            raise ValueError(f"{columna} debe contener números entre 0 y {maximo}, sin vacíos.")
    return df


def calcular_resumen(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    promedio_exacto = out[["nota1", "nota2", "nota3"]].mean(axis=1)
    out["promedio"] = promedio_exacto.round(2)
    out["riesgo"] = (promedio_exacto < UMBRAL_NOTA) | (out["asistencia"] < UMBRAL_ASISTENCIA)
    out["estado"] = out["riesgo"].map({True: "En riesgo", False: "Normal"})
    return out


def generar_correo(fila: dict, retro: str) -> EmailMessage:
    msg = EmailMessage()
    msg["To"] = fila["correo"]
    msg["From"] = os.getenv("SMTP_USER", "eduasistente@ejemplo.edu.pe")
    msg["Subject"] = f"Seguimiento académico - {fila['curso']}"
    msg.set_content(
        f"Hola {fila['nombre']},\n\n"
        f"Tu promedio actual en {fila['curso']} es {fila['promedio']:.1f}/20 "
        f"y tu asistencia es {fila['asistencia']}%.\n\n"
        f"{retro}\n\nSaludos,\nEduAsistente"
    )
    return msg


def _enviar_smtp(msg: EmailMessage) -> None:
    with smtplib.SMTP(os.environ["SMTP_HOST"], int(os.getenv("SMTP_PORT", "587")), timeout=15) as srv:
        srv.starttls()
        srv.login(os.environ["SMTP_USER"], os.environ["SMTP_PASS"])
        srv.send_message(msg)


def ejecutar_bot(ruta_csv, carpeta_salida="salidas", usar_ia: bool = False, enviar: bool = False) -> dict:
    """Flujo completo: lee CSV -> calcula -> reporte CSV -> correos para estudiantes en riesgo."""
    df = calcular_resumen(cargar_estudiantes(ruta_csv))
    salida = Path(carpeta_salida) / datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    (salida / "correos").mkdir(parents=True, exist_ok=True)

    sello = datetime.now().strftime("%Y%m%d_%H%M%S")
    reporte = salida / f"reporte_{sello}.csv"
    # Neutraliza fórmulas al abrir CSV de origen externo en hojas de cálculo.
    exportable = df.copy()
    for columna in exportable.select_dtypes(include=["object", "str"]).columns:
        exportable[columna] = exportable[columna].map(
            lambda v: "'" + v if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")) else v)
    exportable.to_csv(reporte, index=False, encoding="utf-8-sig")

    enviados, guardados = 0, 0
    smtp_ok = all(os.getenv(k) for k in ("SMTP_HOST", "SMTP_USER", "SMTP_PASS"))
    errores = []
    for indice, fila in enumerate(df[df["riesgo"]].to_dict("records"), 1):
        retro = ia.retroalimentacion(fila) if usar_ia else "Agenda una tutoría."
        msg = generar_correo(fila, retro)
        (salida / "correos" / f"correo_{indice:04d}.txt").write_text(
            f"Para: {msg['To']}\nAsunto: {msg['Subject']}\n\n{msg.get_content()}", encoding="utf-8")
        guardados += 1
        if enviar:
            if not smtp_ok:
                errores.append(f"Correo {indice}: falta configuración SMTP; borrador conservado.")
            else:
                try:
                    _enviar_smtp(msg)
                    enviados += 1
                except (OSError, smtplib.SMTPException, ValueError):
                    errores.append(f"Correo {indice}: envío fallido; borrador conservado.")

    return {
        "reporte": str(reporte),
        "total": len(df),
        "en_riesgo": int(df["riesgo"].sum()),
        "correos_enviados": enviados,
        "correos_guardados": guardados,
        "tabla": df,
        "carpeta": str(salida),
        "errores": errores,
    }


if __name__ == "__main__":
    base = Path(__file__).resolve().parents[2]
    r = ejecutar_bot(base / "data" / "estudiantes.csv", base / "salidas")
    print(f"Total: {r['total']} | En riesgo: {r['en_riesgo']} | Reporte: {r['reporte']}")
