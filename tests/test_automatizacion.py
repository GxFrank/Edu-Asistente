from pathlib import Path

import pytest

from eduasistente import automatizacion as auto

CSV = Path(__file__).resolve().parents[1] / "data" / "estudiantes.csv"


def test_resumen_y_riesgo():
    df = auto.calcular_resumen(auto.cargar_estudiantes(CSV))
    assert {"promedio", "riesgo", "estado"} <= set(df.columns)
    assert df.loc[df["nombre"] == "Ana Quispe", "riesgo"].iloc[0] == False  # noqa: E712
    assert df.loc[df["nombre"] == "Carlos Condori", "riesgo"].iloc[0] == True  # noqa: E712


def test_csv_incompleto(tmp_path):
    malo = tmp_path / "malo.csv"
    malo.write_text("id,nombre\n1,Ana\n")
    with pytest.raises(ValueError):
        auto.cargar_estudiantes(malo)


def test_bot_genera_reporte_y_correos(tmp_path, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("SMTP_HOST", raising=False)
    r = auto.ejecutar_bot(CSV, tmp_path)
    assert Path(r["reporte"]).exists()
    assert r["en_riesgo"] == r["correos_guardados"] > 0
    assert len(list((Path(r["carpeta"]) / "correos").glob("*.txt"))) == r["correos_guardados"]
