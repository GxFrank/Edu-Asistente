# Propuesta de proyecto inicial

**Grupo:** 2, cuatro integrantes (nombres por completar).
**Curso:** Herramientas de Desarrollo Profesional – TIC.
**Docente:** Suxe Ramirez Maria Alicia.
**Campus:** Chimbote, 2026.

## Título
EduAsistente: tutor con IA, seguimiento automatizado y aula inteligente para estudiantes

## Sector y problema
Sector **educación**. Los docentes dedican horas a revisar notas y asistencia para identificar estudiantes en riesgo, responden las mismas dudas una y otra vez y no cuentan con datos sobre las condiciones del aula (ventilación, temperatura, ruido), que influyen en la concentración. *(Problema simulado con datos ficticios.)*

## Objetivo general
Desarrollar un prototipo que apoye el aprendizaje y la gestión académica integrando IA, automatización, IoT, VR y contenedores.

## Objetivos específicos (medibles)
1. Implementar un tutor con IA que responda en 3 modos (explicar, guiar, quiz) con timeout de API de 20 s y alternativa local ante fallos; medir la latencia real cuando se disponga de una clave.
2. Automatizar la detección de estudiantes en riesgo (promedio < 11 o asistencia < 70 %) y generar un reporte y un correo por cada uno.
3. Visualizar 4 variables ambientales simuladas, actualizar lecturas cada 5 s cuando se active el monitoreo y emitir alertas frente a límites didácticos definidos.
4. Representar el estado del aula en una escena VR accesible desde el navegador.
5. Construir y verificar un contenedor Docker y proporcionar un pipeline CI/CD de pruebas, build, salud y publicación en GHCR; la ejecución remota requiere repositorio GitHub.

## Ejes seleccionados (mínimo 3; aquí 5)
IA generativa y prompt engineering · Automatización/RPA · IoT · Interfaz VR · Docker + CI/CD

## Herramientas
VS Code, Python, Streamlit, API de OpenAI, pandas, A-Frame, Docker, GitHub Actions, pytest.

## Cronograma sugerido
| Semana | Actividad |
|---|---|
| 1 | Problema, arquitectura, reparto de roles |
| 2 | Módulos IA y bot |
| 3 | IoT, VR e interfaz |
| 4 | Docker, CI/CD, pruebas |
| 5 | Informe, video y ensayo |
