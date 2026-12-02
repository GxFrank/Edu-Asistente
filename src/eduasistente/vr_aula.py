"""Aula VR/AR en el navegador con A-Frame (eje de interfaces inmersivas)."""
from __future__ import annotations


def html_aula_vr(temperatura: float, co2: float, estado: str) -> str:
    """Devuelve una escena A-Frame; el color del panel cambia según la calidad del aire."""
    color = "#064F46" if estado == "ok" else "#8F2335"
    return f"""
<script src="https://aframe.io/releases/1.5.0/aframe.min.js"></script>
<a-scene embedded style="height:380px" vr-mode-ui="enabled: true">
  <a-sky color="#dfeaf5"></a-sky>
  <a-plane position="0 0 -4" rotation="-90 0 0" width="10" height="10" color="#b9c6d2"></a-plane>
  <a-box position="0 1 -4" depth="3" width="0.2" height="2" color="#556" ></a-box>
  <a-box position="-2 0.4 -3" width="1.2" height="0.8" depth="0.7" color="#8a6b4a"></a-box>
  <a-box position="2 0.4 -3" width="1.2" height="0.8" depth="0.7" color="#8a6b4a"></a-box>
  <a-plane position="0 2 -5.8" width="4" height="1.6" color="{color}"></a-plane>
  <a-text value="Aula inteligente" position="0 2.6 -5.7" align="center" width="6" color="#fff"></a-text>
  <a-text value="Temp: {temperatura} C   CO2: {int(co2)} ppm" position="0 2.0 -5.7" align="center" width="5" color="#fff"></a-text>
  <a-text value="Estado: {'Ventilacion OK' if estado == 'ok' else 'VENTILAR AULA'}" position="0 1.5 -5.7" align="center" width="5" color="#fff"></a-text>
  <a-entity position="0 1.6 0"><a-camera></a-camera></a-entity>
</a-scene>
"""
