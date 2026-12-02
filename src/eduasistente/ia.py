"""Módulo de IA generativa y prompt engineering (API de OpenAI).

Si no hay OPENAI_API_KEY, funciona en "modo demo" con respuestas locales
para que el prototipo nunca falle durante la sustentación.
"""
from __future__ import annotations

import os

SYSTEM_PROMPT = (
    "Eres EduAsistente, un tutor para estudiantes de educación superior en Perú. "
    "Reglas: 1) responde siempre en español claro; 2) adapta la explicación al nivel "
    "indicado; 3) no des la respuesta final de un ejercicio sin antes guiar con pistas "
    "cuando el modo sea 'Guiar'; 4) usa ejemplos de la vida cotidiana peruana; "
    "5) si no estás seguro, dilo; 6) máximo 200 palabras."
)

MODOS = {
    "Explicar": (
        "Explica el tema paso a paso, con una analogía y un ejemplo corto. "
        "Termina con una pregunta de comprobación."
    ),
    "Guiar": (
        "No resuelvas el ejercicio. Da 3 pistas progresivas (de menos a más ayuda) "
        "y pide al estudiante que intente el siguiente paso."
    ),
    "Quiz": (
        "Genera 3 preguntas de opción múltiple (A-D) sobre el tema, "
        "indica la correcta al final en una línea separada."
    ),
}

NIVELES = ["Básico", "Intermedio", "Avanzado"]


def construir_mensajes(modo: str, tema: str, pregunta: str, nivel: str, historial=None):
    """Arma la lista de mensajes (prompt engineering con rol, contexto y formato)."""
    if modo not in MODOS:
        raise ValueError(f"Modo desconocido: {modo}")
    instruccion = (
        f"Modo: {modo}. {MODOS[modo]}\n"
        f"Nivel del estudiante: {nivel}.\n"
        f"Tema/curso: {tema}.\n"
        f"Consulta del estudiante: {pregunta}"
    )
    mensajes = [{"role": "system", "content": SYSTEM_PROMPT}]
    mensajes += [m for m in list(historial or [])[-6:]
                 if m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str)]
    mensajes.append({"role": "user", "content": instruccion})
    return mensajes


def hay_api() -> bool:
    return bool(os.getenv("OPENAI_API_KEY", "").strip())


def _llamar_openai(mensajes, temperatura: float = 0.3) -> str:
    from openai import OpenAI  # import diferido: no se exige en modo demo

    cliente = OpenAI(api_key=os.getenv("OPENAI_API_KEY"), timeout=20.0, max_retries=0)
    resp = cliente.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=mensajes,
        temperature=temperatura,
        max_completion_tokens=500,
    )
    texto = (resp.choices[0].message.content or "").strip()
    if not texto:
        raise ValueError("Respuesta vacía del proveedor")
    return texto


def comprobar_conexion() -> tuple[bool, str]:
    if not hay_api():
        return False, "Falta OPENAI_API_KEY en .env o PowerShell. La app puede usarse en modo demo."
    try:
        _llamar_openai([{"role": "user", "content": "Responde solamente OK."}])
        return True, "Conexión verificada: el modelo respondió correctamente."
    except Exception as exc:
        return False, f"No se pudo verificar OpenAI ({type(exc).__name__}). Revisa clave, saldo, modelo y conexión."


def _respuesta_demo(modo: str, tema: str, pregunta: str, nivel: str) -> str:
    if "fracci" in (tema + pregunta).lower():
        if modo == "Quiz":
            return ("(Modo demo local) Quiz de fracciones:\n"
                    "1) ¿Cuánto es 1/2 + 1/4? A) 2/6 B) 3/4 C) 1/8 D) 1/4\n"
                    "2) ¿Cuál equivale a 2/4? A) 1/2 B) 2/8 C) 4/2 D) 1/4\n"
                    "3) ¿Cuánto es 3/4 de 20? A) 5 B) 10 C) 15 D) 18\n"
                    "Respuestas: 1-B, 2-A, 3-C. Explica cómo llegaste a cada respuesta.")
        if modo == "Explicar":
            return ("(Modo demo local) Una fracción representa partes iguales de un todo. "
                    "En 3/4, el 4 indica en cuántas partes se divide el todo y el 3 cuántas tomas. "
                    "Si una pizza se divide en 4 partes y comes 3, comiste 3/4. "
                    "Para sumar 1/2 + 1/4, convierte 1/2 en 2/4: el resultado es 3/4. "
                    "¿Cuánto quedaría de esa pizza? Esta es una lección fija, no una respuesta de OpenAI.")
    if modo == "Quiz":
        return (
            f"(Modo demo) Quiz de {tema}:\n"
            "Sin conexión no hay un banco local para este tema. Prueba Matemática: fracciones "
            "o configura OpenAI para generar un cuestionario personalizado."
        )
    if modo == "Guiar":
        return (
            f"(Modo demo) Pistas para '{pregunta}' (nivel {nivel}):\n"
            "1) Identifica qué datos te da el problema.\n"
            "2) Piensa qué fórmula o concepto de {0} aplica.\n"
            "3) Intenta el primer paso y cuéntame qué obtuviste.".format(tema)
        )
    return (
        f"(Modo demo) Explicación de '{pregunta}' en {tema}, nivel {nivel}: "
        "define el concepto, relaciónalo con un ejemplo cotidiano y verifica con una "
        "pregunta. Configura OPENAI_API_KEY para respuestas generadas por IA."
    )


def responder(modo: str, tema: str, pregunta: str, nivel: str = "Básico", historial=None) -> str:
    """Devuelve la respuesta del tutor (API real o modo demo)."""
    if not pregunta or not pregunta.strip():
        return "Escribe tu pregunta para que pueda ayudarte."
    mensajes = construir_mensajes(modo, tema, pregunta.strip(), nivel, historial)
    if not hay_api():
        return _respuesta_demo(modo, tema, pregunta, nivel)
    try:
        return _llamar_openai(mensajes)
    except Exception as exc:  # red caída, clave inválida, límite de gasto...
        return (f"OpenAI no disponible ({type(exc).__name__}); revisa clave, saldo y conexión.\n\n"
                + _respuesta_demo(modo, tema, pregunta, nivel))


def retroalimentacion(estudiante: dict) -> str:
    """Genera un mensaje breve y motivador para un estudiante (usado por el bot)."""
    prompt_usuario = (
        "Redacta retroalimentación de máximo 60 palabras, tono empático y concreto, "
        "con 1 fortaleza y 1 acción de mejora.\n"
        f"Estudiante: {estudiante['nombre']}. Promedio: {estudiante['promedio']:.1f}/20. "
        f"Asistencia: {estudiante['asistencia']}%. Curso: {estudiante['curso']}."
    )
    if not hay_api():
        if estudiante["asistencia"] < 70:
            return "Agenda una tutoría y recupera tu asistencia: está por debajo del 70%. Revisa también los temas con menor nota."
        if estudiante["promedio"] >= 14:
            return "¡Buen trabajo! Mantén tu ritmo y ayuda a compañeros que lo necesiten."
        if estudiante["promedio"] >= 11:
            return "Vas aprobando. Refuerza los temas con menor nota y practica 20 min diarios."
        return "Tu rendimiento necesita atención. Agenda una tutoría y prioriza asistir a clases."
    try:
        return _llamar_openai(
            [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": prompt_usuario}]
        )
    except Exception:
        return "Agenda una tutoría para revisar tu avance."
