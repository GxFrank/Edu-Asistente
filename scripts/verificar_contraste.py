"""Verifica las parejas de texto y fondo del tema sin redondear el umbral."""
from pathlib import Path
import json
import tomllib

RAIZ = Path(__file__).resolve().parents[1]

def luminancia(color):
    rgb = [int(color.lstrip('#')[i:i+2], 16)/255 for i in (0, 2, 4)]
    lineal = [c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4 for c in rgb]
    return sum(c*p for c,p in zip(lineal, (0.2126, 0.7152, 0.0722)))

def contraste(texto, fondo):
    a,b=sorted((luminancia(texto),luminancia(fondo)))
    return (b+0.05)/(a+0.05)

def evaluar():
    tema=tomllib.loads((RAIZ/'.streamlit/config.toml').read_text(encoding='utf-8-sig'))['theme']
    pares=[]
    for superficie in ('backgroundColor','secondaryBackgroundColor'):
        for texto in ('textColor','linkColor','grayTextColor'):
            pares.append((f'{texto} sobre {superficie}',tema[texto],tema[superficie]))
    pares.append(('Botón principal', '#FFFFFF',tema['primaryColor']))
    pares.append(('Cabecera de tabla',tema['dataframeHeaderTextColor'],tema['dataframeHeaderBackgroundColor']))
    for semantico in ('green','blue','orange','yellow','red','violet','gray'):
        pares.append((semantico,tema[f'{semantico}TextColor'],tema[f'{semantico}BackgroundColor']))
    for superficie in ('backgroundColor','secondaryBackgroundColor'):
        pares.append((f'Barra lateral / {superficie}',tema['sidebar']['textColor'],tema['sidebar'][superficie]))
    return [{'uso':uso,'texto':fg,'fondo':bg,'ratio':contraste(fg,bg),'AAA_texto_normal':contraste(fg,bg)>=7} for uso,fg,bg in pares]

if __name__=='__main__':
    resultados=evaluar()
    ruta=RAIZ/'docs/evidencias/contraste_ui.json'
    ruta.write_text(json.dumps({'fuente':'https://www.w3.org/WAI/WCAG22/Understanding/contrast-enhanced.html','alcance':'Parejas opacas de la paleta. No certifica todos los estados derivados por Streamlit, foco, teclado, gráficos, lector de pantalla ni el conjunto de la aplicación.','resultados':resultados},ensure_ascii=False,indent=2),encoding='utf-8')
    for r in resultados:print(f"{r['uso']}: {r['ratio']:.2f}:1 {'OK' if r['AAA_texto_normal'] else 'REVISAR'}")
    assert all(r['AAA_texto_normal'] for r in resultados)
