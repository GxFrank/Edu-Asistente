"""Vistas nativas, interacciones y estado de la interfaz educativa."""
from __future__ import annotations

import hashlib
import io
import random
import zipfile
from datetime import datetime
from pathlib import Path
from uuid import uuid4
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

from . import auth, automatizacion as auto, ia, iot, vr_aula

RAIZ = Path(__file__).resolve().parents[2]
CSV = RAIZ / "data/estudiantes.csv"
SECCIONES = ["Inicio", "Tutor IA", "Seguimiento", "Aula inteligente"]
ICONOS = {"Inicio": ":material/home:", "Tutor IA": ":material/auto_stories:",
          "Seguimiento": ":material/analytics:", "Aula inteligente": ":material/sensors:"}
PREGUNTAS = [
    ("¿Cuánto es 1/2 + 1/4?", ["2/6", "3/4", "1/8", "1/4"], "3/4", "1/2 equivale a 2/4. Entonces 2/4 + 1/4 = 3/4."),
    ("¿Qué fracción equivale a 2/4?", ["1/2", "2/8", "4/2", "1/4"], "1/2", "Divide el numerador y el denominador entre 2."),
    ("¿Cuánto es 3/4 de 20?", ["5", "10", "15", "18"], "15", "20 ÷ 4 = 5 y 5 × 3 = 15."),
]


def inicializar_sesion():
    valores = {"usuario": None, "chat": [], "chat_anterior": [], "guardados": [],
               "seccion": "Inicio", "modo_tutor": "Explicar", "tema_tutor": "Matemática: fracciones",
               "nivel_tutor": "Básico", "meta": "Entender y practicar fracciones", "recorrido": set()}
    for clave, valor in valores.items():
        if clave not in st.session_state:
            st.session_state[clave] = valor


def ir(seccion):
    st.session_state.seccion = seccion


def salir():
    for clave in list(st.session_state):
        del st.session_state[clave]


def acceso():
    derecha, izquierda = st.columns([1, 1.15], gap="large", vertical_alignment="center")
    with izquierda:
        st.title("Aprender empieza con una buena pregunta.")
        st.markdown("**EduAsistente** reúne tu tutor, el seguimiento académico y el estado del aula en un solo lugar.")
        st.markdown(":material/auto_stories: **Comprende a tu ritmo**\n\nExplicaciones, pistas y práctica para avanzar paso a paso.")
        st.markdown(":material/analytics: **Encuentra dónde apoyar**\n\nNotas y asistencia convertidas en un seguimiento claro.")
        st.markdown(":material/sensors: **Explora un aula conectada**\n\nLecturas simuladas, alertas y una vista en 3D.")
        st.markdown("Empieza con una explicación, practica y comprueba lo aprendido.")
    with derecha:
        with st.container(border=True):
            st.header("Tu espacio de aprendizaje")
            entrar, registrar = st.tabs(["Iniciar sesión", "Crear cuenta"])
            with entrar:
                with st.form("form_login", border=False):
                    correo = st.text_input("Correo", key="login_correo", autocomplete="email")
                    password = st.text_input("Contraseña", type="password", key="login_password", autocomplete="current-password")
                    enviar = st.form_submit_button("Entrar", type="primary", width="stretch", icon=":material/login:")
                if enviar:
                    usuario = auth.iniciar_sesion(correo or "", password or "")
                    if usuario:
                        salir()
                        inicializar_sesion()
                        st.session_state.usuario = usuario
                        st.rerun()
                    else:
                        st.error("El correo o la contraseña no coinciden. Revisa los datos o crea una cuenta.", icon=":material/error:")
            with registrar:
                st.markdown("Crea una cuenta en este equipo. La contraseña debe tener al menos 6 caracteres.")
                with st.form("form_registro", border=False):
                    nombre = st.text_input("Nombre completo", autocomplete="name", key="registro_nombre")
                    correo = st.text_input("Correo electrónico", autocomplete="email", key="registro_correo")
                    password = st.text_input("Contraseña nueva", type="password", autocomplete="new-password", key="registro_password")
                    confirmacion = st.text_input("Repite la contraseña", type="password", autocomplete="new-password")
                    crear = st.form_submit_button("Crear cuenta", type="primary", width="stretch")
                if crear:
                    if password != confirmacion:
                        st.error("Las contraseñas no coinciden. Vuelve a escribirlas.")
                    else:
                        ok, mensaje = auth.registrar_usuario(nombre or "", correo or "", password or "")
                        (st.success if ok else st.error)(mensaje)
                        if ok:
                            st.markdown("Ya puedes entrar desde la pestaña **Iniciar sesión**.")
            st.markdown("Las cuentas se guardan localmente. No hay recuperación de contraseña en este prototipo.")


def barra_lateral():
    with st.sidebar:
        st.header("EduAsistente", icon=":material/school:")
        st.markdown("Aprende. Acompaña. Conecta.")
        with st.container(border=True):
            st.markdown("**Tu perfil**")
            st.text(st.session_state.usuario["nombre"])
            st.text(st.session_state.usuario["correo"])
        st.subheader("Estado del tutor")
        if ia.hay_api():
            if st.button("Comprobar conexión", key="comprobar_api", width="stretch",
                         help="Envía una consulta breve al tutor y consume cuota del servicio."):
                with st.spinner("Comprobando conexión con el tutor…"):
                    st.session_state.conexion_tutor = ia.comprobar_conexion()
            conexion = st.session_state.get("conexion_tutor")
            if conexion is None:
                st.info("Tutor preparado. Comprueba la conexión para confirmar su disponibilidad.", icon=":material/cloud:")
            else:
                ok, detalle = conexion
                (st.success if ok else st.warning)(detalle)
        else:
            st.warning("Modo local: práctica de fracciones disponible.", icon=":material/offline_bolt:")
        with st.expander("Guía de uso", icon=":material/help:"):
            st.markdown("**Tutor IA:** elige tema y modo; escribe una pregunta o usa una acción rápida.\n\n"
                        "**Seguimiento:** carga un CSV, filtra estudiantes y genera borradores.\n\n"
                        "**Aula:** elige ocupación y toma una lectura. Los sensores son simulados.")
            st.markdown("Usa Tab para recorrer controles y Enter para activarlos. El significado de las alertas también aparece en texto.")
        st.button("Cerrar sesión", key="cerrar_sesion", icon=":material/logout:", width="stretch", on_click=salir)
        st.markdown("Grupo 2 · Campus Chimbote\n\nPrototipo educativo · Datos de ejemplo ficticios")


def inicio():
    st.title("Tu siguiente paso, más claro.")
    nombre = st.session_state.usuario["nombre"].split()[0]
    st.text(f"Hola, {nombre}. Continúa con tu meta de hoy o explora las herramientas del aula.")
    principal, progreso = st.columns([1.5, 1], gap="large")
    with principal:
        st.header("¿Qué quieres aprender hoy?")
        with st.form("meta_hoy", border=False):
            meta = st.text_input("Tu meta para esta sesión", value=st.session_state.meta, max_chars=160)
            guardar = st.form_submit_button("Guardar meta", icon=":material/check:")
        if guardar:
            if meta and meta.strip():
                st.session_state.meta = meta.strip()
                st.success("Meta guardada para esta sesión.")
            else:
                st.error("Escribe una meta breve antes de guardarla.")
        st.button("Ir al tutor", type="primary", icon=":material/arrow_forward:", on_click=ir, args=("Tutor IA",))
        st.subheader("Herramientas para acompañar el aprendizaje")
        st.markdown("**Seguimiento académico** · Revisa notas y asistencia, encuentra casos de apoyo y prepara un reporte.")
        st.button("Revisar estudiantes", icon=":material/analytics:", on_click=ir, args=("Seguimiento",))
        st.markdown("**Aula inteligente** · Observa cómo cambia el ambiente según la ocupación del aula.")
        st.button("Explorar el aula", icon=":material/sensors:", on_click=ir, args=("Aula inteligente",))
    with progreso:
        with st.container(border=True):
            st.subheader("Tu recorrido de esta sesión")
            pasos = [("tutor", "Resolver una duda con el tutor"), ("reporte", "Generar un reporte académico"), ("aula", "Tomar una lectura del aula")]
            completados = sum(clave in st.session_state.recorrido for clave, _ in pasos)
            st.progress(completados / 3, text=f"{completados} de 3 actividades realizadas")
            for clave, texto in pasos:
                icono = ":material/check_circle:" if clave in st.session_state.recorrido else ":material/radio_button_unchecked:"
                st.markdown(f"{icono} {texto}")
            st.markdown("El recorrido registra acciones reales en esta sesión; se reinicia al cerrar sesión.")
        st.subheader("Antes de empezar")
        st.markdown("Sin una API puedes probar una lección y un quiz de fracciones. El CSV incluye ocho estudiantes ficticios y el aula usa sensores simulados.")


def accion_rapida(modo, pregunta):
    st.session_state.modo_tutor = modo
    st.session_state.pregunta_pendiente = pregunta


def nueva_conversacion():
    if st.session_state.chat:
        st.session_state.chat_anterior = list(st.session_state.chat)
        st.session_state.chat = []
    st.session_state.pop("pregunta_pendiente", None)


def restaurar_conversacion():
    st.session_state.chat, st.session_state.chat_anterior = st.session_state.chat_anterior, st.session_state.chat


def guardar_respuesta(mensaje):
    if not any(m["id"] == mensaje["id"] for m in st.session_state.guardados):
        st.session_state.guardados.append(dict(mensaje))


def practica():
    with st.expander("Practicar fracciones y comprobar mis respuestas", icon=":material/quiz:"):
        st.markdown("Práctica local · Tres preguntas con corrección inmediata. No utiliza API.")
        with st.form("practica_fracciones"):
            respuestas = [st.radio(pregunta, opciones, index=None, key=f"practica_{i}") for i, (pregunta, opciones, _, _) in enumerate(PREGUNTAS)]
            corregir = st.form_submit_button("Comprobar respuestas", type="primary")
        if corregir:
            if any(r is None for r in respuestas):
                st.warning("Responde las tres preguntas antes de corregir.")
            else:
                st.session_state.resultado_practica = respuestas
        if "resultado_practica" in st.session_state:
            respuestas = st.session_state.resultado_practica
            aciertos = sum(r == p[2] for r, p in zip(respuestas, PREGUNTAS))
            st.success(f"Resultado de tu último intento: {aciertos} de 3 respuestas correctas.")
            for i, (respuesta, (_, _, correcta, explicacion)) in enumerate(zip(respuestas, PREGUNTAS), 1):
                st.markdown(f"**{i}. {'Correcta' if respuesta == correcta else 'Para repasar'}** · Elegiste {respuesta}. {explicacion}")


def tutor():
    st.title("Una duda. Un paso adelante.")
    st.markdown("Pregunta, recibe pistas y comprueba lo que aprendiste.")
    with st.container(border=True):
        c1, c2 = st.columns([1.3, 1])
        with c1:
            tema = st.text_input("Curso o tema", key="tema_tutor", max_chars=160, persist_state="session")
        with c2:
            nivel = st.selectbox("Nivel de aprendizaje", ia.NIVELES, key="nivel_tutor", persist_state="session")
        modo = st.segmented_control("¿Cómo quieres aprender?", list(ia.MODOS), key="modo_tutor", required=True, persist_state="session", width="stretch") or "Explicar"
        descripciones = {"Explicar": "Una explicación paso a paso, con un ejemplo y una pregunta de comprobación.",
                         "Guiar": "Pistas progresivas para que encuentres el siguiente paso por tu cuenta.",
                         "Quiz": "Preguntas para comprobar lo aprendido y revisar tus respuestas."}
        st.markdown(descripciones[modo])
    if not ia.hay_api():
        st.info("Estás en modo local. Prueba fracciones para ver una lección y un quiz completos; otros temas necesitan una API de IA para respuestas personalizadas.", icon=":material/info:")
    with st.container(horizontal=True):
        st.button("Explica con ejemplos", icon=":material/auto_stories:", key="ejemplos", on_click=accion_rapida,
                  args=("Explicar", "Explícame este tema con ejemplos de la vida cotidiana."))
        st.button("Dame pistas", icon=":material/lightbulb:", key="pistas", on_click=accion_rapida,
                  args=("Guiar", "Quiero resolver un ejercicio. Dame pistas progresivas."))
        st.button("Hazme un quiz", icon=":material/quiz:", key="quiz", on_click=accion_rapida,
                  args=("Quiz", "Hazme un quiz corto para comprobar lo aprendido."))
    if not st.session_state.chat:
        st.subheader("Empecemos por lo que te cuesta entender")
        st.markdown("Por ejemplo: «¿Cómo sumo 1/2 y 1/4?» o «Dame una pista para resolver mi ejercicio».")
    for mensaje in st.session_state.chat:
        mensaje.setdefault("id", uuid4().hex)
        with st.chat_message(mensaje["role"]):
            st.markdown(mensaje["content"])
            if mensaje["role"] == "assistant":
                with st.container(horizontal=True, vertical_alignment="center"):
                    st.feedback("thumbs", key=f"valoracion_{mensaje['id']}", persist_state="session")
                    guardado = any(m["id"] == mensaje["id"] for m in st.session_state.guardados)
                    st.button("Guardada" if guardado else "Guardar respuesta", key=f"guardar_{mensaje['id']}",
                              icon=":material/bookmark:", disabled=guardado, on_click=guardar_respuesta, args=(mensaje,))
    pregunta = st.session_state.pop("pregunta_pendiente", None)
    with st.form("consulta", clear_on_submit=True, border=False):
        entrada = st.text_area("Tu pregunta", key="consulta_tutor", max_chars=4000, height=100)
        enviar = st.form_submit_button("Enviar pregunta", icon=":material/send:", type="primary")
    pregunta = pregunta or (entrada if enviar else None)
    if pregunta:
        if not tema or not tema.strip():
            st.error("Escribe el curso o tema para orientar la respuesta.")
        else:
            st.session_state.chat.append({"id": uuid4().hex, "role": "user", "content": pregunta})
            with st.spinner("Preparando una explicación para ti…"):
                historial = [{"role": m["role"], "content": m["content"]} for m in st.session_state.chat[:-1][-6:]]
                respuesta = ia.responder(modo, tema, pregunta, nivel, historial)
            st.session_state.chat.append({"id": uuid4().hex, "role": "assistant", "content": respuesta})
            st.session_state.recorrido.add("tutor")
            st.rerun()
    with st.container(horizontal=True):
        st.button("Nueva conversación", key="nueva_conversacion", icon=":material/add_comment:", on_click=nueva_conversacion, disabled=not st.session_state.chat)
        if st.session_state.chat_anterior:
            st.button("Recuperar conversación anterior", key="recuperar_chat", on_click=restaurar_conversacion, icon=":material/undo:")
        if st.session_state.chat:
            texto = "\n\n".join(f"{'Tú' if m['role'] == 'user' else 'Tutor'}: {m['content']}" for m in st.session_state.chat)
            st.download_button("Descargar conversación", texto, "tutoria.txt", "text/plain", icon=":material/download:")
    practica()
    if st.session_state.guardados:
        with st.expander(f"Respuestas guardadas ({len(st.session_state.guardados)})", icon=":material/bookmarks:"):
            for m in st.session_state.guardados:
                st.markdown(m["content"])
            st.download_button("Descargar respuestas guardadas", "\n\n".join(m["content"] for m in st.session_state.guardados), "respuestas_guardadas.txt", "text/plain")
    st.markdown("Las conversaciones, valoraciones y respuestas guardadas duran esta sesión. Revisa las explicaciones antes de usarlas en una tarea.")


def filtrar_estudiantes(df, estado, busqueda, curso):
    resultado = df.copy()
    if estado == "En riesgo":
        resultado = resultado[resultado.riesgo]
    elif estado == "Sin alerta":
        resultado = resultado[~resultado.riesgo]
    if busqueda.strip():
        resultado = resultado[resultado.nombre.str.contains(busqueda.strip(), case=False, regex=False)]
    if curso != "Todos los cursos":
        resultado = resultado[resultado.curso == curso]
    return resultado


def zip_resultado(carpeta):
    memoria = io.BytesIO()
    with zipfile.ZipFile(memoria, "w", zipfile.ZIP_DEFLATED) as z:
        for archivo in Path(carpeta).rglob("*"):
            if archivo.is_file():
                z.write(archivo, archivo.relative_to(carpeta))
    return memoria.getvalue()


def guardar_csv():
    archivo = st.session_state.get("csv_estudiantes")
    st.session_state.csv_contenido = archivo.getvalue() if archivo is not None else None


def seguimiento():
    st.title("Detecta dónde hace falta apoyo.")
    st.markdown("Revisa notas y asistencia. Convierte los casos de riesgo en un reporte y borradores de seguimiento.")
    with st.expander("Cargar mis datos o descargar un ejemplo", icon=":material/upload_file:"):
        st.markdown("CSV con id, nombre, curso, correo, nota1, nota2, nota3 y asistencia. Notas entre 0 y 20; asistencia entre 0 y 100%.")
        st.file_uploader("Archivo de estudiantes (CSV, máximo 5 MB)", type="csv", key="csv_estudiantes", on_change=guardar_csv)
        st.download_button("Descargar CSV de ejemplo", CSV.read_bytes(), "estudiantes_ejemplo.csv", "text/csv", icon=":material/download:")
        if st.session_state.get("csv_contenido") is not None:
            st.button("Volver al ejemplo", key="volver_ejemplo", on_click=lambda: st.session_state.update(csv_contenido=None))
    cargado = st.session_state.get("csv_contenido")
    contenido = cargado if cargado is not None else CSV.read_bytes()
    st.markdown(f"**Fuente:** {'archivo cargado' if cargado is not None else '8 estudiantes ficticios de ejemplo'} · Riesgo: promedio exacto < 11/20 o asistencia < 70%.")
    try:
        df = auto.calcular_resumen(auto.cargar_estudiantes(io.BytesIO(contenido)))
    except (ValueError, pd.errors.ParserError, UnicodeError) as exc:
        st.error(f"No se pudo cargar el archivo: {exc}", icon=":material/error:")
        st.markdown("Corrige el archivo o retíralo del cargador para volver a los datos de ejemplo.")
        return
    with st.grid(3):
        st.metric("Estudiantes en el archivo", len(df), border=True)
        st.metric("Necesitan seguimiento", int(df.riesgo.sum()), border=True)
        st.metric("Promedio del archivo", f"{df.promedio.mean():.2f}/20", border=True)
    with st.container(horizontal=True, vertical_alignment="bottom"):
        estado = st.segmented_control("Mostrar estudiantes", ["Todos", "En riesgo", "Sin alerta"], default="Todos", key="filtro_estado", required=True)
        busqueda = st.text_input("Buscar por nombre", key="buscar_estudiante", icon=":material/search:", max_chars=100)
        curso = st.selectbox("Curso", ["Todos los cursos"] + sorted(df.curso.unique()), key="filtro_curso")
    filtrado = filtrar_estudiantes(df, estado, busqueda or "", curso)
    st.subheader(f"{len(filtrado)} estudiantes en esta vista")
    if filtrado.empty:
        st.info("No hay estudiantes con estos filtros. Cambia el estado, el curso o la búsqueda.", icon=":material/search_off:")
        return
    st.dataframe(filtrado[["nombre", "curso", "promedio", "asistencia", "estado"]], hide_index=True, width="stretch",
        column_config={"nombre": "Estudiante", "curso": "Curso", "promedio": st.column_config.NumberColumn("Promedio /20", format="%.2f"),
                       "asistencia": st.column_config.NumberColumn("Asistencia %", format="%.0f%%"), "estado": "Estado"},
        alt=f"Listado de {len(filtrado)} estudiantes filtrados con promedio, asistencia y estado de seguimiento.")
    detalle, grafico = st.columns([1, 1.5], gap="large")
    with detalle:
        st.subheader("Detalle del estudiante")
        estudiante_id = st.selectbox("Selecciona un estudiante", list(filtrado.id),
            format_func=lambda identificador: str(filtrado.loc[filtrado.id == identificador, "nombre"].iloc[0]), key="detalle_estudiante")
        fila = filtrado[filtrado.id == estudiante_id].iloc[0]
        st.text(f"{fila['nombre']} · {fila['curso']}")
        st.markdown(f"**Notas:** {fila.nota1:g} · {fila.nota2:g} · {fila.nota3:g}\n\n**Promedio:** {fila.promedio:.2f}/20\n\n**Asistencia:** {fila.asistencia:g}%")
        motivos = []
        if (fila.nota1 + fila.nota2 + fila.nota3) / 3 < 11:
            motivos.append("promedio inferior a 11")
        if fila.asistencia < 70:
            motivos.append("asistencia inferior al 70%")
        if motivos:
            st.warning("Necesita seguimiento: " + " y ".join(motivos) + ".")
        else:
            st.success("Sin alertas según las reglas del prototipo.")
    with grafico:
        st.subheader("Promedios de esta vista")
        st.echarts_chart({"animation": False, "dataset": {"source": filtrado[["nombre", "promedio"]]},
            "tooltip": {"trigger": "axis"}, "grid": {"left": 8, "right": 28, "bottom": 10, "top": 25, "containLabel": True},
            "xAxis": {"type": "value", "max": 20}, "yAxis": {"type": "category", "inverse": True},
            "series": [{"type": "bar", "encode": {"x": "promedio", "y": "nombre"}, "label": {"show": True, "position": "right"},
                        "markLine": {"silent": True, "data": [{"xAxis": 11, "name": "Nota mínima"}], "label": {"formatter": "11/20"}}}]},
            height=min(520, 80 + len(filtrado) * 38), key="promedios_chart",
            alt=f"Promedios de {len(filtrado)} estudiantes; la línea en 11/20 indica la nota mínima. El riesgo también depende de la asistencia.")
    st.subheader("Preparar el seguimiento")
    st.markdown(f"El reporte incluirá los **{len(filtrado)} estudiantes de esta vista**. Se crearán **{int(filtrado.riesgo.sum())} borradores** para los casos en riesgo. No se enviarán correos.")
    usar_ia = st.toggle(f"Personalizar los borradores con {ia.nombre_proveedor()} (consume API)", value=False, disabled=not ia.hay_api(), key="bot_usa_ia")
    columnas = ["id", "nombre", "curso", "correo", "nota1", "nota2", "nota3", "asistencia"]
    datos_reporte = filtrado[columnas].to_csv(index=False).encode("utf-8")
    firma = hashlib.sha256(datos_reporte + str(usar_ia).encode()).hexdigest()
    if st.button("Ejecutar bot y generar reporte", type="primary", icon=":material/play_arrow:", key="ejecutar_bot"):
        try:
            with st.status("Preparando el reporte y los borradores…", expanded=False) as estado_bot:
                resultado = auto.ejecutar_bot(io.BytesIO(datos_reporte), RAIZ / "salidas", usar_ia=usar_ia)
                resultado["zip"] = zip_resultado(resultado["carpeta"])
                resultado["csv"] = Path(resultado["reporte"]).read_bytes()
                resultado["firma"] = firma
                st.session_state.resultado_bot = resultado
                st.session_state.recorrido.add("reporte")
                estado_bot.update(label="Reporte y borradores preparados", state="complete")
        except (OSError, ValueError) as exc:
            st.error(f"No se pudo guardar el reporte: {exc}. Revisa el archivo y los permisos de la carpeta salidas.")
    resultado = st.session_state.get("resultado_bot")
    if resultado and resultado.get("firma") == firma:
        st.success(f"Listo: {resultado['total']} estudiantes y {resultado['correos_guardados']} borradores. Descarga los archivos para revisarlos.")
        with st.container(horizontal=True):
            st.download_button("Descargar reporte CSV", resultado["csv"], "reporte_academico.csv", "text/csv", icon=":material/download:")
            st.download_button("Descargar reporte y borradores", resultado["zip"], "seguimiento.zip", "application/zip", icon=":material/folder_zip:")
    elif resultado:
        st.info("Los filtros o datos cambiaron. Genera un nuevo reporte para descargar esta vista.")


def cambiar_ocupacion(valor):
    st.session_state.ocupacion_aula = valor


def aula():
    st.title("Un aula que también puedes observar.")
    st.markdown("Explora la relación entre ocupación, ventilación y ruido. Todas las lecturas son simuladas.")
    with st.container(horizontal=True):
        st.button("Aula tranquila", icon=":material/groups_2:", on_click=cambiar_ocupacion, args=(0.3,), key="aula_tranquila")
        st.button("Aula llena", icon=":material/groups:", on_click=cambiar_ocupacion, args=(1.0,), key="aula_llena")
    ocupacion = st.slider("Ocupación del aula", 0.0, 1.0, key="ocupacion_aula", value=0.6, step=0.1, format="%.1f", persist_state="session")
    st.markdown(f"Ocupación simulada: **{ocupacion:.0%}**. Cambiarla inicia una serie nueva para ese escenario.")
    activo = st.toggle("Monitoreo automático cada 5 segundos", value=False, key="iot_activo", persist_state="session")
    @st.fragment(run_every=5 if activo else None)
    def actualizar():
        panel_ambiental(ocupacion, activo)
    actualizar()


def panel_ambiental(ocupacion, activo):
    if "serie_iot" not in st.session_state or st.session_state.get("ocupacion_iot") != ocupacion:
        serie = iot.generar_serie(60, seed=42, ocupacion=ocupacion)
        serie.index = pd.DatetimeIndex(serie.index).tz_localize("America/Lima")
        st.session_state.serie_iot = serie
        st.session_state.ocupacion_iot = ocupacion
    with st.container(horizontal=True, vertical_alignment="center"):
        tomar = st.button("Tomar nueva lectura", key="nueva_lectura", icon=":material/refresh:", disabled=activo)
        st.markdown("**Monitoreo activo** · Puedes pausarlo con el interruptor." if activo else "**Monitoreo pausado** · Toma una lectura cuando quieras.")
    if activo or tomar:
        lectura = iot.simular_lectura(random.Random(), datetime.now(ZoneInfo("America/Lima")), ocupacion)
        st.session_state.serie_iot = pd.concat([st.session_state.serie_iot, pd.DataFrame([lectura]).set_index("timestamp")]).tail(60)
        st.session_state.recorrido.add("aula")
    serie = st.session_state.serie_iot
    ultima = serie.iloc[-1].to_dict()
    alertas = iot.evaluar_alertas(ultima)
    st.markdown("Última lectura: **" + serie.index[-1].strftime("%H:%M:%S · %d/%m/%Y") + "**, hora de Lima.")
    variables = {"co2": ("CO₂", "ppm"), "temperatura": ("Temperatura", "°C"), "humedad": ("Humedad", "%"), "ruido": ("Ruido", "dB")}
    with st.grid(4):
        for variable, (etiqueta, unidad) in variables.items():
            minimo, maximo = iot.LIMITES[variable]
            fuera = not minimo <= ultima[variable] <= maximo
            st.metric(etiqueta, f"{ultima[variable]:g} {unidad}", "Fuera del rango" if fuera else "Dentro del rango", delta_color="off", delta_arrow="off", border=True)
    if alertas:
        st.warning(iot.recomendacion(alertas), icon=":material/warning:")
    else:
        st.success("Sin alertas en esta lectura. Las cuatro variables están dentro de los rangos del prototipo.", icon=":material/check_circle:")
    st.subheader("La evolución del ambiente")
    variable = st.segmented_control("Variable a explorar", list(variables), default="co2", required=True,
        format_func=lambda v: f"{variables[v][0]} ({variables[v][1]})", key="variable_sensor", persist_state="session", wrap=True)
    etiqueta, unidad = variables[variable]
    datos = serie[[variable]].reset_index()
    datos["timestamp"] = datos.timestamp.dt.strftime("%H:%M:%S")
    minimo, maximo = iot.LIMITES[variable]
    st.echarts_chart({"animation": False, "dataset": {"source": datos}, "tooltip": {"trigger": "axis"},
        "grid": {"left": 5, "right": 40, "top": 30, "bottom": 55, "containLabel": True},
        "xAxis": {"type": "category", "boundaryGap": False}, "yAxis": {"type": "value", "name": unidad},
        "dataZoom": [{"type": "slider", "height": 20, "bottom": 0}],
        "series": [{"type": "line", "showSymbol": False, "encode": {"x": "timestamp", "y": variable}, "lineStyle": {"width": 3},
                    "markLine": {"symbol": "none", "label": {"formatter": "{b}: {c}"}, "data": [{"yAxis": maximo, "name": "Máximo"}, {"yAxis": minimo, "name": "Mínimo"}]}}]},
        height=310, key="historial_sensor", alt=f"Últimas {len(serie)} lecturas simuladas de {etiqueta}; valor actual {ultima[variable]:g} {unidad}. Rango de referencia {minimo:g} a {maximo:g} {unidad}.")
    st.markdown(f"**Rango didáctico de {etiqueta}:** {minimo:g}–{maximo:g} {unidad}. Puedes desplazar el control inferior para acercarte a un tramo del historial.")
    with st.expander("Ver lecturas y descargar datos", icon=":material/table_chart:"):
        tabla = serie.reset_index().rename(columns={"timestamp": "Hora de Lima", "co2": "CO₂ (ppm)", "temperatura": "Temperatura (°C)", "humedad": "Humedad (%)", "ruido": "Ruido (dB)"})
        st.dataframe(tabla, hide_index=True, alt="Historial de 60 lecturas simuladas con fecha, temperatura, humedad, dióxido de carbono y ruido.")
        st.download_button("Descargar lecturas del aula", serie.to_csv().encode("utf-8-sig"), "sensores.csv", "text/csv", icon=":material/download:")
    mostrar_vr = st.toggle("Explorar el aula en 3D", value=False, key="mostrar_vr", persist_state="session")
    if mostrar_vr:
        st.markdown("Arrastra para mirar alrededor. El panel representa el CO₂ de la última lectura. La escena necesita internet para cargar A-Frame; el modo visor depende de WebXR y hardware compatible.")
        estado = "ok" if not any("co2" in a for a in alertas) else "alerta"
        st.iframe(vr_aula.html_aula_vr(ultima["temperatura"], ultima["co2"], estado), height=410,
                  alt=f"Aula virtual con temperatura {ultima['temperatura']} grados y CO₂ {ultima['co2']} ppm. {'Ventilar aula' if estado == 'alerta' else 'Ventilación en rango'}.")
    st.markdown("Los rangos son reglas didácticas del prototipo. No constituyen una evaluación ambiental oficial.")
