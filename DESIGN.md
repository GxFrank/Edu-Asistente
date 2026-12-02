---
name: EduAsistente
description: Espacio educativo claro de tutoría, seguimiento y aula simulada.
colors:
  primary: "#064F46"
  canvas: "#F8FAF8"
  surface: "#EAF1ED"
  ink: "#142E29"
  border: "#71857D"
  on-primary: "#FFFFFF"
  table-header: "#DCE8E0"
  success-ink: "#064D36"
  success-surface: "#E1F3E8"
  info-ink: "#183F80"
  info-surface: "#E8EFFB"
  warning-ink: "#713D09"
  warning-surface: "#FFF0CF"
  error-ink: "#8F2335"
  error-surface: "#FCE9ED"
  violet-ink: "#49316D"
  violet-surface: "#F0E9F9"
  muted-ink: "#344D44"
typography:
  display:
    fontFamily: "Manrope, sans-serif"
    fontSize: "2.5rem"
    fontWeight: 800
  headline:
    fontFamily: "Manrope, sans-serif"
    fontSize: "1.8rem"
    fontWeight: 750
  title:
    fontFamily: "Manrope, sans-serif"
    fontSize: "1.3rem"
    fontWeight: 700
  body:
    fontFamily: "Manrope, sans-serif"
    fontSize: "16px"
    fontWeight: 450
  metric:
    fontFamily: "Manrope, sans-serif"
    fontSize: "2rem"
    fontWeight: 750
  sidebar-title:
    fontFamily: "Manrope, sans-serif"
    fontSize: "1.6rem"
    fontWeight: 800
rounded:
  container: "12px"
  button: "8px"
spacing:
  page-top: "1rem"
  page-bottom: "2rem"
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
    rounded: "{rounded.button}"
  button-secondary:
    rounded: "{rounded.button}"
  table-header:
    backgroundColor: "{colors.table-header}"
    textColor: "{colors.ink}"
  alert-success:
    backgroundColor: "{colors.success-surface}"
    textColor: "{colors.success-ink}"
  alert-info:
    backgroundColor: "{colors.info-surface}"
    textColor: "{colors.info-ink}"
  alert-warning:
    backgroundColor: "{colors.warning-surface}"
    textColor: "{colors.warning-ink}"
  alert-error:
    backgroundColor: "{colors.error-surface}"
    textColor: "{colors.error-ink}"
---

# Design System: EduAsistente

## Overview

**Creative North Star: "Un espacio de aprendizaje claro"**

El sistema usa un verde profundo, superficies claras y tipografía Manrope para acompañar sesiones de lectura y trabajo educativo. La construcción es directa en código sobre Streamlit 1.68, en modo Operate y sin composición visual externa.

La jerarquía depende de títulos, controles nativos y agrupaciones con borde. La interfaz en español comunica qué está ocurriendo, qué se guarda durante la sesión y qué datos son simulados. La metáfora descriptiva resume la dirección implementada; no constituye una nueva identidad elegida fuera de PRODUCT.md y docs/06_direccion_ui_ux.md.

**Key Characteristics:**
- Verde profundo para la acción principal y los enlaces subrayados.
- Controles nativos y agrupaciones claras para tareas de trabajo.
- Estados con texto; datos y alcance de simulación explícitos.

## Colors

La paleta combina verde profundo con neutrales ligeramente verdes; la semántica utiliza superficies claras y tinta oscura.

### Primary

- **Verde profundo** (`primary`): acciones principales, enlaces subrayados y primera serie de gráficos. El texto de botón utiliza `on-primary`.

### Secondary

- **Azul informativo** (`info-ink`, `info-surface`): mensajes de información y segunda serie.
- **Ámbar de atención** (`warning-ink`, `warning-surface`): avisos y modo local; naranja y amarillo comparten estos valores en el tema.
- **Rojo de error** (`error-ink`, `error-surface`): validaciones fallidas y errores.
- **Verde de confirmación** (`success-ink`, `success-surface`): resultados y confirmaciones.
- **Violeta de datos** (`violet-ink`, `violet-surface`): roles semánticos configurados; el violeta también pertenece a la paleta categórica.

### Neutral

- **Lienzo claro** (`canvas`): página principal y superficie secundaria de barra lateral.
- **Superficie verde tenue** (`surface`): fondo lateral, código y superficies secundarias.
- **Tinta oscura** (`ink`): texto general; **tinta secundaria** (`muted-ink`): rol gris configurado.
- **Borde vegetal** (`border`): separación y contorno nativo; **cabecera suave** (`table-header`): tablas.

**The Contraste Comprobado Rule.** Usar las parejas de texto y fondo medidas; volver a medir cada nueva combinación. La medición de paleta no certifica toda la aplicación.

**The Estado Explicado Rule.** Acompañar el significado del color con texto y, cuando exista, un icono nativo.

Las rampas OKLCH del sidecar son síntesis para previsualizar el panel, no tokens implementados ni parejas auditadas.

`docs/evidencias/contraste_ui.json` registra 17 parejas opacas con relación mínima 7:1 (mínimo observado: error, 7,32:1). El alcance es texto/fondo de paleta. Los estados hover, foco, deshabilitados, transparencias, gráficos y controles de terceros requieren auditoría propia; no se afirma certificación WCAG global.

## Typography

**Display Font / Body Font:** Manrope, con fallback sans-serif. Fuente variable local (peso 200–800), servida desde `src/eduasistente/static/Manrope.ttf` mediante `app/static/Manrope.ttf`; licencia OFL en `Manrope-LICENSE.txt`. No requiere un servicio de fuentes externo.

### Hierarchy

- **Display:** título principal, rol `display`.
- **Headline:** encabezados de sección, rol `headline`.
- **Title:** subencabezados, rol `title`.
- **Body:** lectura y controles, rol `body`.
- **Metric:** valores de indicadores, rol `metric`.
- **Sidebar title:** primer encabezado lateral, rol `sidebar-title`; el tema lateral continúa con tamaños 1,4rem, 1,1rem y 1rem.

Los siguientes niveles de encabezado principal usan 1,1rem y 1rem con peso 650. No se prescribe una escala proporcional, interlineado ni espaciado de letras propios: no están definidos por el proyecto.

**The Una Familia Rule.** Mantener Manrope autoalojada en texto y encabezados; conservar la licencia distribuida.

## Layout

Página Streamlit `wide`. Barra lateral nativa para perfil, estado del tutor, conexión, guía y cierre de sesión. La navegación superior es un control segmentado con cuatro destinos: Inicio, Tutor IA, Seguimiento y Aula inteligente; permite envolver opciones.

El acceso usa dos columnas relativas 1:1,15; Inicio usa 1,5:1; configuración de tutor 1,3:1; detalle y gráfico de seguimiento 1:1,5. Las agrupaciones principales usan separación nativa `large`. Los indicadores utilizan `st.grid(3)` o `st.grid(4)`. Filas de acciones y filtros usan contenedores horizontales; botones y tablas importantes se estiran al ancho disponible.

La adaptación de columnas, grids, barra lateral y controles pertenece a Streamlit; no hay media queries ni breakpoints propios. No asignar medidas exactas a la separación nativa. Las evidencias `ui_visual.json` registran ausencia de overflow de página en Tutor, Seguimiento y Aula a 1440px y 390px, con movimiento reducido. No equivalen a una auditoría completa de dispositivos. El tema fija padding superior e inferior según los tokens `page-top` y `page-bottom`.

## Elevation & Depth

La implementación agrupa mediante bordes y superficies tonales. No añade sombras propias ni animaciones CSS. Los gráficos ECharts desactivan la animación. Hover, foco y overlays conservan el comportamiento del framework; no hay tokens de sombra, transición o foco definidos por el proyecto.

## Shapes

Contenedores y botones usan los radios del frontmatter. Los contornos visibles se activan en widgets y barra lateral. Las agrupaciones con `st.container(border=True)` y métricas con borde pertenecen al lenguaje nativo. No se introduce un sistema adicional de tarjetas, iconos tipográficos personalizados ni formas decorativas; los iconos de acciones son Material nativos de Streamlit.

## Components

### Buttons

Acciones en español con verbos concretos. El principal es verde con texto blanco y radio `button`; el secundario conserva el estilo nativo. Hover, foco, activo y deshabilitado dependen de Streamlit, sin valores propios extraídos. Ejemplos de estados reales: Guardar respuesta pasa a Guardada y se deshabilita; Nueva conversación se deshabilita sin mensajes; Tomar nueva lectura se deshabilita mientras el monitoreo está activo.

### Inputs / Fields

Entradas nativas con etiquetas visibles, autocompletado en acceso, contraseña enmascarada y formularios explícitos. Las validaciones informan errores recuperables. Tema y nivel persisten durante la sesión; la pregunta admite hasta 4000 caracteres. El formulario del tutor no define placeholder autoral: conserva la etiqueta visible «Tu pregunta» y los ejemplos en el texto anterior. Los estados derivados de los controles nativos no están cubiertos íntegramente por las parejas opacas medidas.

### Navigation

Control segmentado superior, selección obligatoria y opciones envolventes; botones de Inicio cambian el mismo estado de navegación. Las pestañas separan inicio de sesión y registro. Los expanders contienen ayuda, configuración y detalle secundario. No se documenta un breakpoint propio para esta navegación.

### Cards / Containers

Agrupaciones nativas con borde para acceso, perfil, recorrido y configuración del tutor. Métricas con borde resumen estudiantes y ambiente. Radio `container`, profundidad tonal, sin padding propio fijado. No convertir estas agrupaciones en una biblioteca de tarjetas independiente.

### Alerts / Status

Información, advertencia, error y confirmación utilizan los pares semánticos del tema. Texto explica causa y siguiente acción; algunos mensajes incorporan iconos nativos. Spinner y `st.status` describen operaciones en curso; al finalizar el reporte, el estado pasa a complete. No hay envío automático de correos desde la interfaz.

### Recorrido, tutor y práctica

El recorrido muestra de 0 a 3 tareas hechas: respuesta del tutor, reporte generado y lectura ambiental nueva. No asigna XP; se reinicia al cerrar sesión. El tutor ofrece Explicar, Guiar y Quiz, acciones rápidas, conversación recuperable anterior, feedback, guardado sin duplicados y descarga. Conversación, respuestas y valoraciones duran la sesión. La práctica local contiene tres preguntas, exige contestarlas y muestra corrección con explicación; guarda el último intento.

### Data views / Aula

Búsqueda por nombre y filtros de estado y curso actualizan tabla, detalle y gráfico. El estado vacío ofrece una acción de recuperación. Las descargas del reporte corresponden a los filtros actuales; si cambian datos o filtros, se exige generar de nuevo. Carga CSV con límite de servidor 5MB y errores explícitos.

El aula permite ocupación, dos escenarios, lectura manual o automática cada 5 segundos y selección de variable con unidades. Cambiar ocupación inicia una serie nueva; se conserva una ventana de 60 lecturas, hora de Lima, tabla y exportación. Gráficos tienen texto alternativo y rangos visibles. La escena 3D es opcional, necesita internet para A-Frame y depende de WebXR/hardware para visor. No se da por probado el visor.

Los ejemplos HTML del sidecar son muestras visuales autónomas de estos controles; no ejecutan sesión, backend ni navegación de Streamlit. Sus estados se dejan al navegador cuando el código del producto no define estilos propios.

## Do's and Don'ts

### Do:
- Do mantener controles Streamlit con etiquetas visibles y navegación de teclado nativa.
- Do conservar unidades, origen de datos y alternativas textuales de gráficos.
- Do vincular el recorrido de sesión únicamente a acciones realizadas.
- Do conservar Manrope y su archivo de licencia local.

### Don't:
- Don't declarar certificación WCAG global a partir de las 17 parejas medidas.
- Don't forzar un color de texto sobre todos los descendientes de la barra lateral.
- Don't presentar los sensores simulados o los borradores como mediciones oficiales o correos enviados.
- Don't convertir valores internos no auditados de Streamlit en tokens del proyecto.

La fuente de verdad es `.streamlit/config.toml`, `src/eduasistente/ui.py` y `src/eduasistente/app.py`. Evidencia disponible: 32 pruebas aprobadas en `pruebas_ui.txt` y nueve pasos API con estado ready en `ui_api.json`. No demuestra OpenAI real, Actions externos ni visor WebXR. El detector genérico de diseño no analiza profundamente Python/TOML; esta extracción se hizo leyendo esas fuentes. Los estados derivados de la biblioteca pendientes de auditoría no se canonizan como reglas ni se reparan en esta documentación.
