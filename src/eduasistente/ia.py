"""Tutor con Gemini u OpenAI y respuestas locales cuando no hay API disponible."""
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


def proveedor_actual() -> str:
    proveedor = os.getenv("AI_PROVIDER", "").strip().lower()
    if proveedor in ("gemini", "openai"):
        return proveedor
    if proveedor:
        raise ValueError("AI_PROVIDER debe ser gemini u openai")
    return "gemini" if os.getenv("GEMINI_API_KEY", "").strip() else "openai"


def nombre_proveedor() -> str:
    return "Google Gemini" if proveedor_actual() == "gemini" else "OpenAI"


def hay_api() -> bool:
    variable = "GEMINI_API_KEY" if proveedor_actual() == "gemini" else "OPENAI_API_KEY"
    return bool(os.getenv(variable, "").strip())


def _llamar_modelo(mensajes, temperatura: float = 0.3) -> str:
    if proveedor_actual() == "openai":
        return _llamar_openai(mensajes, temperatura)
    from openai import OpenAI

    # Compatibilidad oficial de Google; la clave solo se envía a este endpoint.
    with OpenAI(api_key=os.getenv("GEMINI_API_KEY", "").strip(),
                base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
                timeout=20.0, max_retries=0) as cliente:
        resp = cliente.chat.completions.create(
            model=os.getenv("GEMINI_MODEL", "").strip() or "gemini-3.1-flash-lite",
            messages=mensajes,
            reasoning_effort="minimal",
            max_tokens=2048,
        )
    texto = (resp.choices[0].message.content or "").strip()
    if not texto:
        raise ValueError("Respuesta vacía del proveedor")
    return texto


def _diagnostico_error(exc: Exception) -> str:
    """Diagnóstico útil sin imprimir cuerpo de respuesta, cabeceras ni credenciales."""
    codigo = getattr(exc, "status_code", None)
    causa = exc
    visitadas = set()
    while causa is not None and id(causa) not in visitadas:
        visitadas.add(id(causa))
        if (getattr(causa, "winerror", None) == 10013
                or getattr(causa, "errno", None) == 10013
                or "[WinError 10013]" in str(causa)):
            return "El equipo bloqueó la conexión a internet del tutor. Solicita al administrador que revise el acceso de la aplicación. Puedes continuar con la práctica local."
        causa = causa.__cause__ or causa.__context__
    if codigo in (401, 403):
        return "El servicio rechazó el acceso del tutor. Comunícate con el administrador; la práctica local sigue disponible."
    if codigo == 400:
        return "El servicio no pudo aceptar la consulta. Comunícate con el administrador; puedes continuar con la práctica local."
    if codigo == 429:
        return "Cuota de consultas agotada o límite temporal alcanzado. Inténtalo más tarde o continúa con la práctica local."
    if codigo == 404:
        return "El modelo del tutor no está disponible. Comunícate con el administrador o continúa con la práctica local."
    if codigo == 503:
        return "Google Gemini está temporalmente ocupado. Espera un momento e inténtalo de nuevo; la práctica local sigue disponible."
    if codigo is not None and codigo >= 500:
        return "Google Gemini presenta un problema temporal. Inténtalo de nuevo más tarde; la práctica local sigue disponible."
    if isinstance(exc, TimeoutError) or type(exc).__name__ == "APITimeoutError":
        return "El tutor tardó demasiado en responder. Inténtalo de nuevo o continúa con la práctica local."
    return "No se pudo conectar con el tutor. Comprueba tu conexión a internet e inténtalo de nuevo. La práctica local sigue disponible."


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
        return False, "El tutor en línea todavía no está habilitado. Puedes usar la práctica local de fracciones."
    try:
        _llamar_modelo([{"role": "user", "content": "Responde solamente OK."}])
        return True, "Conexión verificada. El tutor en línea está disponible."
    except Exception as exc:
        return False, _diagnostico_error(exc)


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
                    "¿Cuánto quedaría de esa pizza? Esta es una lección fija, no una respuesta generada por IA.")
    if modo == "Quiz":
        return (
            f"(Modo demo) Quiz de {tema}:\n"
            "Sin conexión no hay un banco local para este tema. Prueba Matemática: fracciones "
            "para practicar sin conexión."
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
        "pregunta. Prueba el tema Matemática: fracciones para acceder a una lección local completa."
    )


def responder(modo: str, tema: str, pregunta: str, nivel: str = "Básico", historial=None) -> str:
    """Devuelve la respuesta del tutor (API real o modo demo)."""
    if not pregunta or not pregunta.strip():
        return "Escribe tu pregunta para que pueda ayudarte."
    mensajes = construir_mensajes(modo, tema, pregunta.strip(), nivel, historial)
    if not hay_api():
        return _respuesta_demo(modo, tema, pregunta, nivel)
    try:
        return _llamar_modelo(mensajes)
    except Exception as exc:  # red caída, clave inválida, límite de gasto...
        return (f"{_diagnostico_error(exc)}\n\n"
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
        return _llamar_modelo(
            [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": prompt_usuario}]
        )
    except Exception:
        return "Agenda una tutoría para revisar tu avance."
