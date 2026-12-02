import pytest
from types import SimpleNamespace
from unittest.mock import MagicMock

from eduasistente import ia


def test_mensajes_incluyen_rol_y_contexto():
    msgs = ia.construir_mensajes("Explicar", "Matemática", "¿Qué es una fracción?", "Básico")
    assert msgs[0]["role"] == "system"
    assert "Nivel del estudiante: Básico" in msgs[-1]["content"]
    assert "fracción" in msgs[-1]["content"]


def test_modo_invalido():
    with pytest.raises(ValueError):
        ia.construir_mensajes("Otro", "x", "y", "Básico")


def test_modo_demo_sin_api(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert "demo" in ia.responder("Quiz", "Historia", "Incas", "Básico").lower()


def test_pregunta_vacia():
    assert "pregunta" in ia.responder("Explicar", "x", "  ").lower()


def test_retroalimentacion_demo(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    r = ia.retroalimentacion({"nombre": "A", "promedio": 6, "asistencia": 50, "curso": "M"})
    assert "tutoría" in r


def test_gemini_envia_al_endpoint_google(monkeypatch):
    import openai
    monkeypatch.setenv("GEMINI_API_KEY", "clave-ficticia")
    cliente = MagicMock()
    cliente.__enter__.return_value = cliente
    cliente.chat.completions.create.return_value = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(content="Respuesta de prueba"))])
    fabrica = MagicMock(return_value=cliente)
    monkeypatch.setattr(openai, "OpenAI", fabrica)
    assert ia.hay_api()
    assert ia.responder("Explicar", "Historia", "Incas") == "Respuesta de prueba"
    assert fabrica.call_args.kwargs["base_url"] == "https://generativelanguage.googleapis.com/v1beta/openai/"
    assert fabrica.call_args.kwargs["api_key"] == "clave-ficticia"
    assert fabrica.call_args.kwargs["max_retries"] == 0
    assert cliente.chat.completions.create.call_args.kwargs["model"] == "gemini-3.1-flash-lite"


def test_proveedor_explicito_no_cambia_sin_clave(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "gemini")
    monkeypatch.setenv("OPENAI_API_KEY", "ficticia")
    assert not ia.hay_api()
    assert "práctica local" in ia.comprobar_conexion()[1]
    assert "demo" in ia.responder("Quiz", "fracciones", "quiz")


def test_openai_sigue_disponible(monkeypatch):
    monkeypatch.setenv("AI_PROVIDER", "openai")
    monkeypatch.setenv("GEMINI_API_KEY", "gemini-ficticia")
    monkeypatch.setenv("OPENAI_API_KEY", "openai-ficticia")
    monkeypatch.setattr(ia, "_llamar_openai", lambda *args: "Respuesta OpenAI")
    assert ia.responder("Explicar", "Historia", "Incas") == "Respuesta OpenAI"


def test_error_gemini_no_expone_credenciales(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "secreto-ficticio")
    class ErrorCuota(Exception):
        status_code = 429
    def fallar(*args):
        raise ErrorCuota("secreto-ficticio")
    monkeypatch.setattr(ia, "_llamar_modelo", fallar)
    ok, detalle = ia.comprobar_conexion()
    assert not ok and "Cuota" in detalle and "secreto-ficticio" not in detalle
    respuesta = ia.responder("Quiz", "fracciones", "quiz")
    assert "Cuota" in respuesta and "demo" in respuesta
    assert "secreto-ficticio" not in respuesta


def test_bloqueo_red_identifica_causa_sin_exponer_detalles():
    bloqueo = OSError(10013, "[WinError 10013] acceso al socket bloqueado")
    envoltura = ConnectionError("error de transporte")
    envoltura.__cause__ = bloqueo
    detalle = ia._diagnostico_error(envoltura)
    assert "equipo bloqueó" in detalle
    assert "práctica local" in detalle
    assert "10013" not in detalle


def test_demo_no_muestra_configuracion():
    for modo in ia.MODOS:
        texto = ia.responder(modo, "Historia", "Incas")
        assert not any(interno in texto for interno in ("API_KEY", ".env", "PowerShell", "configura"))
