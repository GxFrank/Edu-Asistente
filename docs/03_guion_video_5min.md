# Guion de presentación y video (máximo 5 minutos)

Grupo 2, cuatro integrantes. Completar nombres antes de grabar. Cada participante dispone de aproximadamente 75 segundos.

| Tiempo | Participante | Desarrollo y demostración |
|---|---|---|
| 0:00–1:15 | Integrante 1 | Presentar problema educativo simulado, objetivo y arquitectura. Abrir la app con INICIAR.bat e iniciar sesión. Explicar que se integran cinco ejes, con sensores simulados. |
| 1:15–2:30 | Integrante 2 | Mostrar comprobación real de OpenAI, pregunta de fracciones, modo Guiar y Quiz. Explicar rol, contexto, nivel e historial del prompt. Si no hay clave, declarar demo local y evidencia pendiente. |
| 2:30–3:45 | Integrante 3 | Mostrar ocho registros, cuatro en riesgo, validación de CSV, ejecución y descarga de reporte/borradores. Mostrar las 26 pruebas. Explicar regla exacta de nota y asistencia. |
| 3:45–5:00 | Integrante 4 | Activar simulación IoT, subir ocupación, mostrar alerta y VR. Mostrar Docker saludable y Actions solo si se ejecutó. Cerrar con limitaciones, resultados y siguientes pasos. |

## Apoyo visual sugerido
1. Portada: EduAsistente, grupo 2, integrantes, curso y docente.
2. Problema, escenario simulado y cinco objetivos.
3. Arquitectura (docs/evidencias/arquitectura.png).
4. Demo del tutor y ejemplo de prompt.
5. Resultados del bot (docs/evidencias/resultados_bot.png).
6. IoT/VR, pruebas y Docker.
7. Conclusiones y límites: sin validación de impacto pedagógico todavía.

## Preguntas para ensayar
- ¿Por qué usar el promedio sin redondear para detectar riesgo? Evita que 10,996 aparezca aprobado al redondear a 11.
- ¿Modo demo demuestra OpenAI? No; es una alternativa fija que se identifica en la interfaz.
- ¿Qué pasa si falla la API? Se informa el tipo de error sin exponer credenciales y se ofrece ayuda local.
- ¿Hay sensores físicos? No; el simulador genera cuatro variables con estructura compatible con mensajes de sensores.
- ¿Se enviaron correos? No; la ejecución de entrega guardó cuatro borradores locales.
- ¿Qué demuestra Docker? Que la imagen construye y el servicio responde salud; la prueba de interfaz comprueba funcionalidad adicional.
- ¿CI/CD ya corrió en GitHub? Solo afirmarlo tras mostrar un run exitoso; el workflow por sí solo es configuración.
- ¿Se redujo el abandono estudiantil? No se midió; el prototipo detecta reglas de riesgo y propone apoyo, no establece efectos causales.

Grabar en el equipo real, mostrar datos ficticios, ocultar claves y distribuir la participación de forma equitativa. No simular una ejecución remota ni una respuesta de OpenAI.
