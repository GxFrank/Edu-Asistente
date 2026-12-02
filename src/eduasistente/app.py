"""Punto de entrada de la interfaz de EduAsistente."""
from pathlib import Path
import sys

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eduasistente import ui

st.set_page_config(page_title="EduAsistente · Tu espacio de aprendizaje", page_icon=":material/school:", layout="wide")
ui.inicializar_sesion()
if st.session_state.usuario is None:
    ui.acceso()
    st.stop()

ui.barra_lateral()
seccion = st.segmented_control(
    "Espacios de trabajo", ui.SECCIONES, key="seccion", required=True,
    format_func=lambda valor: f"{ui.ICONOS[valor]} {valor}", width="stretch", wrap=True,
)
if seccion == "Inicio":
    ui.inicio()
elif seccion == "Tutor IA":
    ui.tutor()
elif seccion == "Seguimiento":
    ui.seguimiento()
else:
    ui.aula()
