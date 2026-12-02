# Informe técnico final: EduAsistente

UNIVERSIDAD TECNOLÓGICA DEL PERÚ

Campus Chimbote

INFORME TÉCNICO FINAL

EduAsistente: tutor con IA, seguimiento académico y aula inteligente

Diseño e Implementación de una Solución Automatizada con Integración de Tecnologías Emergentes

Curso: Herramientas de Desarrollo Profesional – TIC

Docente: Suxe Ramirez Maria Alicia

Grupo: 2

Integrantes:

1. __________________________________________

2. __________________________________________

3. __________________________________________

4. __________________________________________

Chimbote, Perú
2 de diciembre de 2026

Versión de entrega técnica: 1.1.0. Prototipo con datos ficticios y sensores simulados. Los nombres se completan antes de presentar.

## 1. Introducción y problema

EduAsistente integra tutoría, seguimiento de notas y visualización del aula en un prototipo educativo. La revisión comprobó el funcionamiento local de la aplicación y del contenedor Docker. El informe distingue esos resultados de las integraciones externas que aún requieren evidencia: OpenAI con una clave válida y GitHub Actions en un repositorio remoto.

Se plantea un escenario simulado de educación superior: un docente revisa por separado las notas y asistencias, prepara mensajes de apoyo y atiende consultas repetitivas. El problema es la dispersión de estas tareas y la falta de una vista compartida del seguimiento académico y del ambiente del aula. No se realizó un estudio de campo ni se atribuyen resultados a una institución real.

### 1.1 Objetivo general

Desarrollar un prototipo modular que apoye el aprendizaje y la gestión académica mediante IA generativa, automatización de procesos, sensores simulados, visualización inmersiva y contenedores con integración continua.

### 1.2 Objetivos específicos y aceptación

| Objetivo | Criterio verificable |
|---|---|
| Tutor académico | Ofrecer Explicar, Guiar y Quiz con tema, nivel e historial; identificar demo local y errores de API. |
| Seguimiento automático | Calcular riesgo por nota exacta < 11/20 o asistencia < 70%; producir un reporte y un borrador por caso. |
| Aula simulada | Mostrar cuatro variables, alertas y actualización opcional cada cinco segundos; exportar las lecturas. |
| Interfaz inmersiva | Representar CO₂ y temperatura en una escena A-Frame cuyo panel cambia con el estado del aire. |
| Entrega reproducible | Ejecutar pruebas, construir imagen y comprobar salud; disponer de pipeline de pruebas/build/publicación. |

### 1.3 Alcance

Se usa un CSV ficticio de ocho estudiantes. El sistema orienta al docente: las alertas no determinan sanciones ni decisiones automáticas sobre estudiantes. El registro es local y el monitoreo no usa dispositivos físicos. El beneficio esperado es centralizar tareas; su efecto sobre aprendizaje, asistencia o tiempo docente exige una evaluación posterior.

## 2. Tecnologías y arquitectura

| Tecnología | Función y justificación |
|---|---|
| Python y Streamlit | Interfaz de chat, formularios, gráficos y descargas; permite construir un prototipo de uso local con poca infraestructura. |
| OpenAI y prompts | Tutor contextual y retroalimentación opcional del bot. La API requiere clave, acceso al modelo y disponibilidad de red. |
| pandas y bot | Validación del CSV, cálculo vectorizado de promedios y generación de archivos; automatiza una tarea repetitiva. |
| Simulador IoT | Cuatro lecturas ambientales relacionadas con ocupación; posibilita probar alertas sin depender de hardware. |
| A-Frame y WebXR | Representación espacial del aula vinculada al CO₂; la escena requiere cargar una biblioteca externa. |
| Docker y Actions | Empaquetado y automatización de pruebas, construcción, salud y publicación de imagen en GHCR. |

Figura 1. Arquitectura implementada. Las flechas muestran los flujos de datos; la ejecución remota de Actions y la API real siguen pendientes.

Streamlit recibe las consultas y delega en módulos independientes. El bot comparte el módulo de IA para la retroalimentación y entrega reportes descargables. IoT alimenta los gráficos y el panel VR. Docker empaqueta la misma aplicación; Actions automatiza la verificación al subir el repositorio.

## 3. Desarrollo de los componentes

### 3.1 Tutor y diseño de prompts

ia.py construye mensajes con rol de tutor de educación superior en Perú, idioma español, ejemplos cotidianos y límite orientativo de 200 palabras. El modo Explicar pide pasos y comprobación; Guiar solicita tres pistas progresivas; Quiz pide tres preguntas A–D y respuestas. El usuario aporta tema, nivel y consulta. Se admiten únicamente mensajes user/assistant del historial, limitado a seis entradas.

Ejemplo de entrada: modo Guiar, nivel Básico, tema Matemática: fracciones, consulta “¿Cómo sumo 1/2 y 1/4?”. La instrucción solicita orientar sin dar el resultado final. Esa regla depende del comportamiento del modelo y debe revisarse con respuestas reales; no se afirma que constituya una garantía pedagógica.

La llamada usa Chat Completions, modelo configurable mediante OPENAI_MODEL, límite de 500 tokens de salida y timeout de 20 segundos sin reintentos. La app carga .env automáticamente y respeta las variables ya definidas en PowerShell. El botón de comprobación consulta al modelo; tener una clave configurada no se presenta como una conexión verificada.

Sin clave o ante un fallo, el tutor identifica el modo demo. Incluye una lección fija y un quiz de fracciones; en otros temas ofrece pistas generales o indica que no existe un banco local. Esta alternativa permite demostrar navegación y continuidad, pero no prueba el uso de IA generativa.

### 3.2 Bot de seguimiento

automatizacion.py lee el CSV, comprueba las columnas requeridas y rechaza registros vacíos, IDs duplicados, correos inválidos, notas fuera de 0–20 y asistencia fuera de 0–100. El máximo es 5000 estudiantes por archivo. Calcula el promedio exacto para decidir riesgo y solo redondea a dos decimales para presentar el resultado.

Cada ejecución genera su propia carpeta con un reporte CSV y borradores numerados. Los nombres del CSV no se usan como rutas de archivos y las cadenas que pueden interpretarse como fórmulas se neutralizan en el reporte. La interfaz permite descargar el CSV o un ZIP con resultados. La retroalimentación con OpenAI es opcional, porque consume API.

Por defecto no se envían mensajes: se conservan borradores. Una integración Python puede solicitar enviar=True con configuración SMTP; se aplica TLS, timeout y conservación de borradores ante errores. La ejecución de esta entrega no envió correos. Una nota aprobatoria con baja asistencia genera una recomendación específica sobre asistencia.

## 4. Aula, acceso y despliegue

### 4.1 IoT y visualización

iot.py produce temperatura, humedad, CO₂ y ruido según la ocupación. La interfaz conserva hasta 60 lecturas de sesión, permite tomar una nueva muestra o actualizar cada cinco segundos mediante un fragmento de Streamlit y exporta el historial a CSV. El simulador de ejemplo usa una semilla fija para reproducibilidad; las lecturas nuevas se generan al actualizar.

Los intervalos didácticos son 18–27 °C, 30–70% de humedad, 400–1000 ppm de CO₂ y 30–65 dB. Son parámetros del prototipo, no límites oficiales de salud o de cumplimiento normativo. La recomendación traduce alertas en acciones como ventilar o reducir ruido. La integración con ESP32/MQTT queda como trabajo futuro.

### 4.2 Escena inmersiva y acceso

vr_aula.py genera una escena A-Frame con mobiliario y panel de temperatura y CO₂. El color y mensaje del panel dependen del CO₂ de la lectura usada en los gráficos. Puede recorrerse con el navegador; el uso de visor depende de WebXR, un contexto seguro y hardware compatible. No se verificó con un visor físico. El CDN necesita internet y los gráficos siguen disponibles si la biblioteca externa no carga.

auth.py permite registrar e iniciar sesión. Las contraseñas se guardan como hash PBKDF2-HMAC-SHA256, con sal aleatoria y 100000 iteraciones. Se validan correo y caracteres delimitadores; los textos de perfil se escapan al incrustarlos en HTML. La sesión recibe solo nombre y correo. Cerrar sesión limpia sus datos. El prototipo no incorpora roles, recuperación de cuentas, bloqueo de intentos ni aislamiento de archivos para uso multiusuario en producción.

### 4.3 Inicio y Docker/CI/CD

INICIAR.bat llama a iniciar.ps1: crea o utiliza .venv, verifica las dependencias e inicia Streamlit. Docker Compose funciona con o sin .env; conserva datos locales mediante volumen y directorio de salidas. La imagen excluye claves, cuentas locales y archivos temporales. Dockerfile incluye el tema de la aplicación y un healthcheck HTTP.

El workflow de GitHub Actions ejecuta pytest en Python 3.12, construye imagen, inicia el contenedor y consulta salud. En un push a main publica latest y una etiqueta con el SHA en GHCR, usando el token del repositorio. La publicación está excluida de pull requests. El pipeline está preparado, pero aún no hay evidencia de una ejecución remota. No se configuró un servicio público de despliegue continuo.

## 5. Resultados y análisis

| Comprobación | Resultado observado | Alcance |
|---|---|---|
| Pruebas automáticas | 26 satisfactorias | Unidad e integración local, incluido flujo Streamlit. |
| Datos y detección | 8 registros; 4 en riesgo | CSV ficticio; promedio global mostrado: 11,92/20. |
| Archivos del bot | 1 reporte y 4 borradores | 0 correos enviados; sin uso de OpenAI en esta medición. |
| Tiempo del bot | 0.0827 s | Una ejecución local; no es benchmark ni comparación manual. |
| Contenedor | Imagen construida; healthy; HTTP ok | Verificado localmente con Docker. |
| Dependencias | pip check sin conflictos | Python local 3.13; imagen basada en Python 3.12. |
| OpenAI y GitHub remoto | Sin verificación real | No hay clave configurada ni run remoto aportado. |

Figura 2. Promedios y asistencias del ejemplo. Rojo identifica riesgo por nota o asistencia; la regla se aplica sobre el promedio sin redondear.

Luis Mamani, Carlos Condori, Jorge Salas y Pedro Vargas quedan en riesgo. Ana Quispe, Rosa Huamán, María Flores y Lucía Ramos no activan la regla. La clasificación coincide con la inspección de los datos de entrada. Para ocupación 1,0 y semilla 42, la última lectura simulada fue 26,7 °C, 47,1%, 1058 ppm y 61,9 dB, con alerta de CO₂.

## 6. Evidencias y reproducibilidad

Figura 3. Resumen gráfico de salidas registradas en pruebas.txt y docker.txt. Es una transcripción de evidencia de ejecución, no una captura de la interfaz ni de GitHub.

Las evidencias originales se conservan en docs/evidencias: pruebas.txt, pruebas.xml, docker.txt, resultados.json, sensores.csv y la carpeta seguimiento con su reporte y cuatro borradores. La ejecución funcional de Streamlit prueba inicio, sesión, acción rápida Quiz, generación del bot y cierre de sesión sin excepciones.

### 6.1 Reproducir la demostración local

1. Abrir INICIAR.bat en la carpeta del proyecto; esperar la URL indicada por Streamlit y entrar a esa dirección.

2. Crear una cuenta local e iniciar sesión; seleccionar Matemática: fracciones y generar un quiz. El modo demo debe identificarse como local.

3. En Bot de seguimiento, usar el CSV de ejemplo y ejecutar el bot. Comprobar ocho estudiantes, cuatro en riesgo y descargar resultados.

4. En Aula inteligente, subir ocupación y activar actualización. Mostrar gráficas y panel VR; explicar que los sensores son simulados.

5. Ejecutar .venv\Scripts\python -m pytest -q. Para Docker, ejecutar docker compose up --build y comprobar http://localhost:8501/_stcore/health.

### 6.2 Evidencias externas por completar

Para OpenAI, configurar la clave en .env, reiniciar, usar el botón de comprobación y guardar una respuesta real aplicada a un ejercicio. Para CI/CD, subir el código a GitHub y conservar un run exitoso con pruebas, build y salud. Para la entrega académica, grabar un video de máximo cinco minutos y realizar la sustentación con participación de los cuatro integrantes. Las capturas de la interfaz quedan pendientes y deben añadirse tras ejecutar la demostración en el navegador del equipo.

## 7. Evaluación frente a la rúbrica

Se contrastaron los nueve criterios del PDF oficial (páginas 2–4). El siguiente estado describe evidencia disponible y acciones de cierre; no reemplaza la evaluación docente ni asegura el puntaje máximo.

| Criterio | Pts. | Evidencia y estado |
|---|---|---|
| Problema y objetivo | 2 | Escenario simulado y cinco objetivos medibles documentados. |
| Tecnologías | 3 | Cinco ejes conectados en código; demostrar API real sigue pendiente. |
| Desarrollo técnico | 3 | Módulos, validaciones, manejo de archivos y 26 pruebas verificadas. |
| CI/CD y contenedores | 3 | Docker local comprobado. Workflow configurado; falta ejecución remota. |
| IA y prompts | 3 | Prompts específicos y cliente implementados. Falta respuesta real con OpenAI. |
| Interfaz | 1,5 | Navegación, interacción, descargas y actualización simulada; flujo probado. |
| Informe | 1,5 | Documento con arquitectura, figuras, resultados e impacto; completar nombres. |
| Presentación | 1,5 | Guion para cuatro integrantes disponible; video y sustentación pendientes. |
| Creatividad | 1,5 | Articulación de seguimiento académico y estado ambiental en VR; valorar en demo. |

### 7.1 Mejoras aplicadas durante la revisión

Se corrigió la discrepancia entre README y código al cargar .env; se incorporó un iniciador para Windows y diagnóstico de OpenAI. Se sustituyeron mensajes demo con puntos suspensivos por una lección local identificada, se hizo coherente el modo de las acciones rápidas y se añadieron descargas. Se reforzaron validación del CSV, manejo de rutas y reglas de asistencia. IoT conserva historial y actualiza lecturas; Compose deja de exigir .env y el pipeline restringe la publicación a pushes en main.

El informe original contenía una plantilla y afirmaciones pendientes, como 12 pruebas y latencia sin medir. La documentación se actualizó con 26 pruebas y resultados reproducidos; no se declara que la API real, Actions remoto o un visor hayan sido comprobados. El adicional individual de Google Cloud Skills Boost no fue verificado ni se incluye en la evaluación.

## 8. Impacto, límites y conclusiones

La contribución comprobada es automatizar una secuencia repetitiva: leer y validar datos, identificar casos de apoyo y preparar mensajes descargables en una sola interfaz. La conexión entre ocupación, sensores simulados y panel VR permite explicar el estado del aula de forma visual. El tutor y el bot comparten un servicio de IA, lo que evita duplicar la integración.

Se espera que este flujo facilite el trabajo docente, pero no se midieron horas ahorradas, mejoras en notas, asistencia ni abandono. Una evaluación futura debe comparar tiempos manuales y automáticos con la misma tarea, revisar falsos positivos de riesgo y valorar las respuestas del tutor con una pauta de corrección. La decisión de apoyo corresponde al docente.

El prototipo cumple localmente con estructura modular, manejo de datos, automatización, visualización, simulación inmersiva y contenedor funcional. El cumplimiento completo de la entrega depende todavía de demostrar OpenAI con una clave válida, ejecutar Actions en GitHub y completar la presentación grupal. La simulación y las pruebas con errores inducidos no sustituyen esas evidencias.

### 8.1 Continuidad y entrega

Las siguientes mejoras requieren una fase posterior: sensores físicos con MQTT, persistencia en base de datos con control de concurrencia, separación de roles y datos, autenticación más robusta y evaluación pedagógica. Para la presentación inmediata se debe completar la portada, ensayar el guion para cuatro participantes, preparar el apoyo visual y añadir el video al ZIP del grupo 2.

### Referencias y fuentes de verificación

1. UTP. Proyecto Final: Diseño e Implementación de una Solución Automatizada con Integración de Tecnologías Emergentes. PDF proporcionado, pp. 1–4. Fuente de requisitos y rúbrica.

2. Código y evidencias de EduAsistente, versión 1.1.0, 2 de diciembre de 2026. Archivos src/eduasistente y docs/evidencias. Fuente de resultados de esta revisión.

3. Streamlit. “st.fragment” y “st.iframe”. Documentación oficial consultada el 2 de diciembre de 2026. https://docs.streamlit.io/develop/api-reference/execution-flow/st.fragment y https://docs.streamlit.io/develop/api-reference/text/st.iframe. Referencia para actualización e incrustación de HTML.

4. OpenAI. “Create chat completion”. Referencia oficial de API consultada el 2 de diciembre de 2026. https://developers.openai.com/api/reference/python/resources/chat/subresources/completions/methods/create. Referencia para mensajes y max_completion_tokens.
