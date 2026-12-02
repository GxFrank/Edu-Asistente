"""Genera una muestra visual desde los colores reales del tema, sin dependencias."""
from html import escape
from pathlib import Path
import tomllib

from verificar_contraste import contraste

RAIZ = Path(__file__).resolve().parents[1]


def generar():
    tema = tomllib.loads((RAIZ / '.streamlit/config.toml').read_text(encoding='utf-8-sig'))['theme']
    roles = [
        ('Acción principal', 'primaryColor', '#FFFFFF', 'Entrar, enviar preguntas y generar reportes.'),
        ('Información', 'blueBackgroundColor', tema['blueTextColor'], 'Ayuda, contexto y mensajes informativos.'),
        ('Confirmación', 'greenBackgroundColor', tema['greenTextColor'], 'Metas guardadas y operaciones completadas.'),
        ('Atención', 'orangeBackgroundColor', tema['orangeTextColor'], 'Casos que necesitan seguimiento o revisión.'),
        ('Error', 'redBackgroundColor', tema['redTextColor'], 'Errores de validación con instrucciones para corregirlos.'),
        ('Datos complementarios', 'violetBackgroundColor', tema['violetTextColor'], 'Categorías adicionales en visualizaciones.'),
    ]
    muestras = ''.join(
        f'<article style="--fill:{tema[token]};--ink:{texto}">'
        f'<div class="sample"><strong>{nombre}</strong><span>{tema[token]} / {texto}</span></div>'
        f'<p>{uso}</p><small>Contraste de texto: {contraste(texto, tema[token]):.2f}:1</small></article>'
        for nombre, token, texto, uso in roles
    )
    neutrales = ''.join(
        f'<tr><th scope="row">{nombre}</th><td><span class="chip" style="background:{tema[token]}"></span>'
        f'<code>{tema[token]}</code></td><td>{uso}</td></tr>'
        for nombre, token, uso in [
            ('Fondo', 'backgroundColor', 'Lectura y trabajo prolongado.'),
            ('Superficie', 'secondaryBackgroundColor', 'Barra lateral y controles.'),
            ('Texto', 'textColor', 'Contenido y títulos.'),
            ('Texto secundario', 'grayTextColor', 'Ayuda y explicaciones.'),
            ('Borde', 'borderColor', 'Límites de controles y separadores.'),
            ('Cabecera de tabla', 'dataframeHeaderBackgroundColor', 'Identificación de columnas.'),
        ]
    )
    css = f'''
    @font-face {{font-family:Manrope;src:url('../src/eduasistente/static/Manrope.ttf');font-weight:200 800}}
    :root {{color-scheme:light;--bg:{tema['backgroundColor']};--text:{tema['textColor']};--primary:{tema['primaryColor']};--border:{tema['borderColor']};--surface:{tema['secondaryBackgroundColor']}}}
    * {{box-sizing:border-box}} body {{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 Manrope,sans-serif}}
    main {{max-width:1100px;margin:auto;padding:clamp(20px,5vw,64px)}} h1 {{font-size:clamp(2rem,5vw,2.5rem);line-height:1.15;letter-spacing:-.03em;margin:0 0 24px}}
    h2 {{margin:40px 0 20px;font-size:1.8rem}} p {{max-width:70ch}} .grid {{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:24px}}
    .sample {{background:var(--fill);color:var(--ink);min-height:132px;padding:24px;border-radius:12px;display:flex;flex-direction:column;justify-content:center}}
    .sample strong {{font-size:1.3rem}} .sample span {{font-variant-numeric:tabular-nums}} article p {{margin:12px 0 4px}}
    small {{color:{tema['grayTextColor']}}} table {{width:100%;border-collapse:collapse}} th,td {{text-align:left;padding:14px 10px;border-bottom:1px solid var(--border)}}
    .chip {{display:inline-block;width:22px;height:22px;border:1px solid var(--border);border-radius:8px;vertical-align:middle;margin-right:8px}}
    code {{font-size:1rem}} .table-wrap {{overflow-x:auto}} a {{color:var(--primary);text-underline-offset:3px}}
    a:focus-visible {{outline:3px solid var(--primary);outline-offset:4px}} ::selection {{background:var(--primary);color:white}}
    footer {{margin-top:40px;padding-top:24px;border-top:1px solid var(--border)}}
    '''
    contenido = f'''<!doctype html><html lang="es"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1"><title>Paleta educativa · EduAsistente</title>
    <style>{css}</style></head><body><main>
    <h1>Colores para aprender con claridad.</h1>
    <p>Paleta de EduAsistente. Verde profundo para guiar la acción, fondos claros para leer y colores semánticos para explicar cada estado.</p>
    <h2>Acciones y estados</h2><div class="grid">{muestras}</div>
    <h2>Superficies y lectura</h2><div class="table-wrap"><table><caption>Colores base y su uso en la interfaz</caption>
    <thead><tr><th scope="col">Rol</th><th scope="col">Color</th><th scope="col">Uso</th></tr></thead><tbody>{neutrales}</tbody></table></div>
    <h2>Criterios de uso</h2><ul><li>Reservar el verde intenso para la acción principal y los enlaces subrayados.</li>
    <li>Acompañar cada estado con texto e iconos: el color no debe ser la única señal.</li>
    <li>Usar Manrope de 16 px como base y jerarquía de títulos consistente.</li>
    <li>Conservar etiquetas visibles, foco de teclado y mensajes de recuperación.</li></ul>
    <footer>Generada desde <code>{escape('.streamlit/config.toml')}</code>. Las parejas mostradas superan 7:1.
    La medición de colores opacos no certifica toda la aplicación ni los estados derivados de Streamlit.
    <p><a href="evidencias/contraste_ui.json">Consultar las mediciones</a></p></footer>
    </main></body></html>'''
    ruta = RAIZ / 'docs/paleta_colores.html'
    ruta.write_text(contenido, encoding='utf-8')
    print(ruta)


if __name__ == '__main__':
    generar()
