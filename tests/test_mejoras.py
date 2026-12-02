import io
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from eduasistente import auth, automatizacion as auto, ia
from eduasistente.config import cargar_configuracion

CSV = Path(__file__).resolve().parents[1] / "data/estudiantes.csv"


def test_env_carga_sin_sobrescribir(tmp_path, monkeypatch):
    monkeypatch.setenv("EDU_TEST", "sistema")
    archivo = tmp_path / ".env"
    archivo.write_text("EDU_TEST=archivo\nEDU_TEST_NUEVA=valor\n")
    monkeypatch.delenv("EDU_TEST_NUEVA", raising=False)
    cargar_configuracion(archivo)
    import os
    assert os.environ["EDU_TEST"] == "sistema"
    assert os.environ["EDU_TEST_NUEVA"] == "valor"


@pytest.mark.parametrize("columna,valor", [("nota1", -1), ("nota2", 21), ("asistencia", 101), ("nota3", "texto"), ("correo", "malo")])
def test_csv_rechaza_valores_invalidos(columna, valor):
    df = auto.cargar_estudiantes(CSV).astype({columna: "object"})
    df.loc[0, columna] = valor
    with pytest.raises(ValueError):
        auto.cargar_estudiantes(io.StringIO(df.to_csv(index=False)))


def test_riesgo_usa_promedio_exacto():
    df = auto.cargar_estudiantes(CSV).iloc[:1].copy()
    df[["nota1", "nota2", "nota3"]] = [11.0, 11.0, 10.99]
    assert auto.calcular_resumen(df)["riesgo"].iloc[0]


def test_rutas_externas_no_controlan_salida(tmp_path, monkeypatch):
    df = auto.cargar_estudiantes(CSV).iloc[1:2].copy()
    df.loc[:, "nombre"] = "../../fuera"
    monkeypatch.setenv("SMTP_HOST", "localhost")
    monkeypatch.setenv("SMTP_USER", "demo@example.com")
    monkeypatch.setenv("SMTP_PASS", "demo")
    monkeypatch.setattr(auto, "_enviar_smtp", lambda m: pytest.fail("Envío no solicitado"))
    r = auto.ejecutar_bot(io.StringIO(df.to_csv(index=False)), tmp_path)
    assert r["correos_enviados"] == 0
    assert len(list(Path(r["carpeta"]).rglob("correo_*.txt"))) == 1


def test_api_fallida_ofrece_demo(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "ficticia")
    def fallo(*args, **kwargs):
        raise TimeoutError()
    monkeypatch.setattr(ia, "_llamar_openai", fallo)
    texto = ia.responder("Quiz", "fracciones", "quiz")
    assert "tardó demasiado" in texto and "3/4" in texto
    assert ia.comprobar_conexion()[0] is False


def test_no_admite_inyeccion_registro():
    assert auth.validar_datos("Ana|otra", "ana@example.com", "clave123")


def test_app_flujo_completo(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    at = AppTest.from_file(str(CSV.parents[1] / "src/eduasistente/app.py")).run(timeout=30)
    assert not at.exception
    at.session_state["usuario"] = {"nombre": "Estudiante Demo", "correo": "demo@example.com"}
    at.run(timeout=30)
    assert not at.exception
    at.segmented_control(key="seccion").set_value("Tutor IA").run(timeout=30)
    next(b for b in at.button if "Hazme un quiz" in b.label).click().run(timeout=30)
    assert not at.exception
    assert at.segmented_control(key="modo_tutor").value == "Quiz"
    assert "Respuestas: 1-B" in at.session_state["chat"][-1]["content"]
    at.segmented_control(key="seccion").set_value("Seguimiento").run(timeout=30)
    assert not at.exception
    next(b for b in at.button if "Ejecutar bot" in b.label).click().run(timeout=30)
    assert not at.exception
    assert at.session_state["resultado_bot"]["en_riesgo"] == 4
    next(b for b in at.button if "Cerrar sesión" == b.label).click().run(timeout=30)
    assert not at.exception and at.session_state["usuario"] is None
