from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from eduasistente import automatizacion as auto, ui

APP=Path(__file__).resolve().parents[1]/'src/eduasistente/app.py'

@pytest.fixture
def app(monkeypatch):
    monkeypatch.delenv('OPENAI_API_KEY',raising=False)
    at=AppTest.from_file(str(APP)).run(timeout=30)
    at.session_state['usuario']={'nombre':'Estudiante Demo','correo':'demo@example.com'}
    at.run(timeout=30)
    assert not at.exception
    return at


def abrir(app,seccion):
    app.segmented_control(key='seccion').set_value(seccion).run(timeout=30)
    assert not app.exception


def test_tutor_guarda_y_recupera_conversacion(app):
    abrir(app,'Tutor IA')
    app.text_area(key='consulta_tutor').set_value('¿Qué es una fracción?')
    next(b for b in app.form_submit_button if b.label=='Enviar pregunta').click().run(timeout=30)
    assert not app.exception
    assert app.session_state['chat'][0]['content']=='¿Qué es una fracción?'
    app.button(key='quiz').click().run(timeout=30)
    assert not app.exception
    respuesta=app.session_state['chat'][-1]
    app.button(key=f"guardar_{respuesta['id']}").click().run(timeout=30)
    assert len(app.session_state['guardados'])==1
    app.button(key='nueva_conversacion').click().run(timeout=30)
    assert app.session_state['chat']==[]
    app.button(key='recuperar_chat').click().run(timeout=30)
    assert app.session_state['chat'][-1]['id']==respuesta['id']
    abrir(app,'Inicio')
    abrir(app,'Tutor IA')
    assert app.segmented_control(key='modo_tutor').value=='Quiz'


def test_practica_comprueba_intento(app):
    abrir(app,'Tutor IA')
    boton=next(b for b in app.form_submit_button if b.label=='Comprobar respuestas')
    boton.click().run(timeout=30)
    assert any('Responde las tres' in w.value for w in app.warning)
    for i,respuesta in enumerate(['3/4','1/2','15']):
        app.radio(key=f'practica_{i}').set_value(respuesta)
    next(b for b in app.form_submit_button if b.label=='Comprobar respuestas').click().run(timeout=30)
    assert not app.exception
    assert any('3 de 3' in s.value for s in app.success)


def test_reporte_respeta_filtros_y_evade_descarga_obsoleta(app):
    abrir(app,'Seguimiento')
    app.text_input(key='buscar_estudiante').set_value('Carlos').run(timeout=30)
    assert len(app.dataframe[0].value)==1
    app.button(key='ejecutar_bot').click().run(timeout=30)
    assert app.session_state['resultado_bot']['total']==1
    app.text_input(key='buscar_estudiante').set_value('Ana').run(timeout=30)
    assert not app.exception
    assert any('Genera un nuevo reporte' in i.value for i in app.info)
    app.text_input(key='buscar_estudiante').set_value('NoExiste').run(timeout=30)
    assert not app.exception and not app.dataframe
    assert any('No hay estudiantes' in i.value for i in app.info)


def test_csv_invalido_permite_recuperacion_y_navegacion(app):
    abrir(app,'Seguimiento')
    app.file_uploader(key='csv_estudiantes').upload('invalido.csv',b'id,nombre\n1,Ana\n').run(timeout=30)
    assert not app.exception
    assert app.error
    abrir(app,'Tutor IA')
    abrir(app,'Seguimiento')
    assert app.error
    app.button(key='volver_ejemplo').click().run(timeout=30)
    assert not app.exception and len(app.dataframe[0].value)==8


def test_escenario_iot_preserva_historial_y_separa_unidades(app):
    abrir(app,'Aula inteligente')
    assert not app.exception
    app.button(key='aula_llena').click().run(timeout=30)
    assert app.slider(key='ocupacion_aula').value==1.0
    previo=app.session_state['serie_iot'].index[-1]
    app.button(key='nueva_lectura').click().run(timeout=30)
    assert not app.exception and len(app.session_state['serie_iot'])==60
    assert app.session_state['serie_iot'].index[-1]>previo
    app.segmented_control(key='variable_sensor').set_value('humedad').run(timeout=30)
    assert not app.exception
    assert app.echarts_chart[0].spec['yAxis']['name']=='%'
    assert 'aula' in app.session_state['recorrido']


def test_filtro_nombre_no_interpreta_regex():
    df=auto.calcular_resumen(auto.cargar_estudiantes(ui.CSV))
    assert ui.filtrar_estudiantes(df,'Todos','[','Todos los cursos').empty


def test_estado_tutor_sin_instrucciones_tecnicas(app, monkeypatch):
    monkeypatch.setenv('GEMINI_API_KEY', 'ficticia')
    llamadas = []
    def comprobar():
        llamadas.append(True)
        return False, 'No se pudo conectar con el tutor. Puedes usar la práctica local.'
    monkeypatch.setattr(ui.ia, 'comprobar_conexion', comprobar)
    app.run(timeout=30)
    assert not app.exception
    app.button(key='comprobar_api').click().run(timeout=30)
    assert app.session_state['conexion_tutor'][0] is False
    abrir(app, 'Tutor IA')
    assert len(llamadas) == 1
    assert any('práctica local' in w.value for w in app.sidebar.warning)
    assert not any(e.label == 'Conectar tutor IA' for e in app.expander)
    visibles = '\n'.join(m.value for m in app.markdown)
    assert not any(interno in visibles for interno in ('AI_PROVIDER', 'API_KEY', '.env', 'PowerShell'))
