from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import sys, time, json
sys.path.insert(0, 'src')
from eduasistente import automatizacion as a, ia, iot
salida=Path('docs/evidencias'); salida.mkdir(exist_ok=True, parents=True)
inicio=time.perf_counter()
r=a.ejecutar_bot('data/estudiantes.csv', salida/'seguimiento', usar_ia=False)
duracion=time.perf_counter()-inicio
serie=iot.generar_serie(60, seed=42, ocupacion=1.0)
serie.to_csv(salida/'sensores.csv', encoding='utf-8-sig')
resumen={k:v for k,v in r.items() if k!='tabla'}
resumen.update({'fecha':datetime.now(ZoneInfo('America/Lima')).isoformat(), 'duracion_bot_segundos':round(duracion,4), 'promedio_general':round(float(r['tabla']['promedio'].mean()),2), 'api_configurada':ia.hay_api(), 'ultima_lectura':serie.iloc[-1].to_dict(), 'alertas':iot.evaluar_alertas(serie.iloc[-1].to_dict())})
(salida/'resultados.json').write_text(json.dumps(resumen,ensure_ascii=False,indent=2), encoding='utf-8')
print(json.dumps(resumen,ensure_ascii=False,indent=2))
