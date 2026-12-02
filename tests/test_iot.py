from eduasistente import iot, vr_aula


def test_serie_reproducible():
    a = iot.generar_serie(10, seed=1)
    b = iot.generar_serie(10, seed=1)
    assert list(a["co2"]) == list(b["co2"])
    assert len(a) == 10


def test_alertas():
    malo = {"temperatura": 30, "humedad": 50, "co2": 1500, "ruido": 40}
    alertas = iot.evaluar_alertas(malo)
    assert any("co2" in x for x in alertas)
    assert "ventilar" in iot.recomendacion(alertas)


def test_sin_alertas():
    ok = {"temperatura": 22, "humedad": 50, "co2": 600, "ruido": 40}
    assert iot.evaluar_alertas(ok) == []


def test_escena_vr():
    html = vr_aula.html_aula_vr(22.5, 800, "ok")
    assert "a-scene" in html and "Ventilacion OK" in html
