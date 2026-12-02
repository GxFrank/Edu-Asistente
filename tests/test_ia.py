import pytest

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
