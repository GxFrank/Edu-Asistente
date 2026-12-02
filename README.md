# EduAsistente

Proyecto final del grupo 2, Herramientas de Desarrollo Profesional – TIC, campus Chimbote, 2026.
Docente: Suxe Ramirez Maria Alicia.

## Abrir la aplicación en Windows
Haz doble clic en **INICIAR.bat**. El iniciador usa `.venv`, instala dependencias si faltan y abre Streamlit. Requiere Python 3.12 o superior y conexión durante la primera instalación.

También puedes ejecutar en PowerShell desde esta carpeta:
```powershell
.\iniciar.ps1
```
Si PowerShell bloquea scripts, usa INICIAR.bat. Espera el mensaje `Local URL` y abre esa dirección; si 8501 está ocupado, Streamlit puede elegir otro puerto.

## Google AI Studio / Gemini
La app abre sin clave y ofrece una lección local de fracciones, quiz y pistas generales. El modo demo no equivale a IA generativa.

1. Copia `.env.example` como `.env`.
2. Configura `AI_PROVIDER=gemini`, completa `GEMINI_API_KEY` y usa `GEMINI_MODEL=gemini-3.1-flash-lite` o un modelo compatible disponible en tu proyecto.
3. Reinicia Streamlit. En la barra lateral pulsa **Comprobar conexión** en el estado del tutor. Esta consulta consume API; la presencia de una clave no demuestra que funcione.

El tutor y los borradores personalizados usan el mismo proveedor. La integración utiliza el [endpoint de compatibilidad oficial de Google](https://ai.google.dev/gemini-api/docs/openai) mediante la biblioteca `openai` ya instalada. Las peticiones de Gemini se envían a Google. No se añade otra dependencia.

Para usar OpenAI, configura `AI_PROVIDER=openai`, `OPENAI_API_KEY` y `OPENAI_MODEL=gpt-4o-mini` o un modelo compatible con Chat Completions. Si omites `AI_PROVIDER`, se prioriza Gemini cuando existe su clave; en caso contrario se usa OpenAI. Elegir un proveedor sin su clave mantiene el modo local, sin cambiar de proveedor automáticamente.

El programa carga `.env` automáticamente y respeta las variables ya definidas en PowerShell. `.env` se excluye de Git, Docker y el paquete de entrega. No incluyas claves en capturas ni archivos compartidos. Las llamadas tienen timeout de 20 segundos, sin reintentos automáticos. Los errores muestran un diagnóstico sin exponer la clave y ofrecen una alternativa local. Las pruebas aíslan las credenciales y no llaman a servicios reales.

## Uso
- Crea una cuenta local e inicia sesión. Las contraseñas usan PBKDF2 y sal aleatoria; el prototipo no implementa recuperación de contraseña, roles ni acceso multiinstitucional.
- Tutor: selecciona tema, nivel y modo; usa acciones rápidas o escribe una consulta y descarga la conversación.
- Bot: usa los ocho registros ficticios o carga CSV. Valida notas 0–20, asistencia 0–100, correos e IDs únicos. Riesgo = promedio exacto menor que 11 o asistencia menor que 70%. Genera reporte y borradores; descarga CSV/ZIP. La interfaz nunca envía correos automáticamente. La función Python admite `enviar=True` para una integración SMTP explícita.
- Aula: gráficos, alertas y exportación de cuatro variables simuladas. Activa actualización cada cinco segundos o toma una lectura manual. El panel VR refleja el CO₂. A-Frame se descarga de internet; WebXR requiere dispositivo/navegador compatibles y contexto seguro. Los límites son reglas didácticas, no certificaciones ambientales.

## Docker y pruebas
```powershell
docker compose up --build
.venv\Scripts\python -m pytest -q
.venv\Scripts\python scripts/verificar_proyecto.py
```
Docker Compose funciona sin `.env`. Abre http://localhost:8501. Conserva los datos de cuentas en un volumen y salidas en `./salidas`. El archivo de cuentas de la computadora no se copia a la imagen. El tema de Streamlit se incluye en Docker.

El workflow `.github/workflows/ci.yml` ejecuta pytest, construye la imagen, prueba salud y publica en GHCR en un push a `main`. Es necesario subir a GitHub y ejecutar el workflow para disponer de esa evidencia externa. Publicar imagen no equivale a desplegar un servicio web público.

## Evidencias y entrega
- `output/entrega/Informe_Tecnico_EduAsistente_Grupo_2.docx`: informe final editable.
- `docs/04_checklist_rubrica.md`: evaluación criterio por criterio.
- `docs/evidencias/`: pruebas, estado de Docker, datos del bot y sensores.
- `docs/03_guion_video_5min.md`: guion para cuatro participantes.
- `output/PROFINAL_U5_GRUPO_2.zip`: código, informe y documentación, sin `.env`, cuentas reales ni entorno virtual.

Faltan los nombres de los cuatro integrantes, la grabación del video de máximo cinco minutos, la sustentación y una ejecución real de OpenAI y GitHub Actions. Esas evidencias no se sustituyen por el modo demo ni por pruebas simuladas. No hay mediciones de mejora académica con estudiantes reales.

## Rediseño de interfaz (versión 1.2)
La aplicación mantiene el código y los datos de este proyecto. La navegación ahora ofrece **Inicio, Tutor IA, Seguimiento y Aula inteligente**. Se retiró el CSS global que imponía texto blanco en avisos y botones de la barra lateral.

- Inicio: meta de sesión y recorrido basado en actividades realizadas.
- Tutor: modos visibles, formulario sin desplazamiento automático, práctica de tres preguntas con corrección, valoración, respuestas guardadas y recuperación de la conversación anterior. Los datos de sesión se borran al cerrar sesión.
- Seguimiento: búsqueda por nombre, filtros por riesgo y curso, detalle individual y gráficos. El bot genera el reporte de la vista filtrada y pide regenerarlo si los filtros cambian.
- Aula: escenarios tranquilo/lleno, actualización manual o automática, gráfico por variable con sus unidades, datos descargables y escena 3D opcional.

Tema claro con verde profundo, tipografía Manrope alojada localmente y controles nativos. Las 17 parejas opacas de texto/fondo medidas superan 7:1; el mínimo medido es 7,32:1. Esto corresponde al objetivo de contraste de texto normal de WCAG 2.2 AAA, sin certificar todos los estados de Streamlit ni toda la aplicación. Ver `docs/evidencias/contraste_ui.json` y [criterio oficial del W3C](https://www.w3.org/WAI/WCAG22/Understanding/contrast-enhanced.html).

Para ver el tema y cargar la fuente local, detén Streamlit con Ctrl+C y vuelve a ejecutar:
```powershell
python -m streamlit run src/eduasistente/app.py
```
Después actualiza el navegador con Ctrl+F5. Requiere Streamlit 1.68; ya está instalado en el entorno de este equipo. Evidencias del rediseño: `docs/evidencias/pruebas_ui.txt`, `ui_api.json`, `ui_visual.json` y capturas en `docs/evidencias/ui/`.

Se instalaron y aplicaron [Impeccable](https://github.com/pbakaus/impeccable) y [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) como herramientas de diseño de Codex. No son dependencias necesarias para ejecutar EduAsistente. La fuente Manrope conserva su licencia en `src/eduasistente/static/Manrope-LICENSE.txt`.

El informe Word previo registra la revisión técnica anterior al rediseño. Las capturas y los resultados actuales del frontend están en las evidencias de UI indicadas arriba; no se genera un ZIP nuevo.
