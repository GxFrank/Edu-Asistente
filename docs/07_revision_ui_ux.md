# Revisión UI/UX del frontend

Cambios integrados directamente en src/eduasistente/app.py, src/eduasistente/ui.py, src/eduasistente/vr_aula.py y .streamlit/config.toml. No se creó una aplicación alternativa ni un ZIP de entrega nuevo.

## Interacciones añadidas
Meta de sesión; recorrido real por tres actividades; navegación visible con cuatro espacios; modos de tutor visibles; práctica local corregible; valoraciones y marcadores; recuperación de conversación anterior; filtros y búsqueda; detalle de estudiante; reporte coherente con la vista actual; recuperación tras CSV inválido; escenarios de ocupación; historial ambiental por variable; escena 3D opcional.

## Verificación
32 pruebas satisfactorias con pytest. Comprobación de tipos con ty sin diagnósticos. Nueve transiciones en el servidor real mediante la API de agentes con estado ready, usando una cuenta y almacenamiento de prueba aislados. Las cuentas reales no se modificaron ni se realizaron llamadas de OpenAI o envíos SMTP.

Se revisaron capturas de acceso, inicio, tutor, seguimiento y aula a 1440 y 390 píxeles. Los controles nativos se reordenan y envuelven al reducir el ancho. Las tablas conservan desplazamiento interno cuando sus columnas no caben. Se comprobó que la página no desborde horizontalmente. La fuente local cargó correctamente. El acceso se presenta antes del texto introductorio en móvil.

## Contraste y alcance
17 parejas opacas del tema medidas con luminancia relativa sRGB y fórmula de contraste del W3C. Todas >=7:1; mínimo 7,32:1, texto de error sobre su fondo. Ver contraste_ui.json y scripts/verificar_contraste.py. Los estados usan texto e iconos además del color. El campo Tu pregunta usa etiqueta visible y no depende de un placeholder atenuado.

Fuente normativa: https://www.w3.org/WAI/WCAG22/Understanding/contrast-enhanced.html (criterio 1.4.6: texto normal 7:1, texto grande 4,5:1). El contraste de una paleta no certifica la conformidad AAA de toda la aplicación. Quedan fuera de esta medición los estados derivados por la biblioteca, todos los estilos de foco, un recorrido exhaustivo con lector de pantalla y el hardware WebXR. No se atribuye al detector una auditoría completa de Python/TOML: su resultado [] no equivale a certificación.

Las habilidades instaladas son Impeccable y UI UX Pro Max. Se adaptó la orientación de dashboard de UI UX Pro Max al contexto universitario: no se usó su primera sugerencia infantil ni su estructura comercial de landing. El frontend sigue siendo Streamlit y conserva el backend existente.
