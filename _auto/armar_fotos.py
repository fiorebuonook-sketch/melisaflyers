#!/usr/bin/env python3
"""Une las capturas de pantalla (hechas con shot() de captura.js) en _auto/fotos/KPxxxxxx/{hero,a,b}.jpg.

Uso: python3 _auto/armar_fotos.py cola.json [carpeta_capturas ...]
  cola.json = la misma lista Q cargada en el navegador: [{"id":"KP...","hero":"hash","a":"hash","b":"hash"}, ...]
  Si no se pasan carpetas, busca en /tmp/claude-tool-results/*/ (donde quedan las capturas save_to_disk).
Cada captura lleva abajo a la izquierda una marca (8 cuadritos blanco/negro + uno rojo) que dice a qué
propiedad y parte corresponde, así que el orden de los archivos no importa.
"""
import sys, os, glob, json
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Q = json.load(open(sys.argv[1]))
dirs = sys.argv[2:] or glob.glob('/tmp/claude-tool-results/*/')
files = []
for d in dirs:
    files += glob.glob(os.path.join(d, '*.jpg')) + glob.glob(os.path.join(d, '*.png'))
found = {}
for f in sorted(files, key=os.path.getmtime):  # la más nueva gana
    try:
        im = Image.open(f).convert('RGB')
    except Exception:
        continue
    if im.width < 1366 or im.height < 543:
        continue
    r, g, b = im.getpixel((340, 523))
    if not (r > 200 and g < 60 and b < 60):
        continue
    v = sum(1 << k for k in range(8) if sum(im.getpixel((k * 40 + 20, 523))) > 600)
    i, t = divmod(v, 4)
    if i < len(Q) and t < 3:
        found[(i, t)] = f
falta = []
for i, q in enumerate(Q):
    if any((i, t) not in found for t in range(3)):
        falta.append(q['id']); continue
    d = os.path.join(ROOT, '_auto', 'fotos', q['id']); os.makedirs(d, exist_ok=True)
    top = Image.open(found[(i, 0)]).convert('RGB').crop((0, 0, 1366, 503))
    bot = Image.open(found[(i, 1)]).convert('RGB').crop((0, 0, 1366, 214))
    h = Image.new('RGB', (1366, 717)); h.paste(top, (0, 0)); h.paste(bot, (0, 503)); h.save(os.path.join(d, 'hero.jpg'), quality=93)
    du = Image.open(found[(i, 2)]).convert('RGB')
    du.crop((0, 0, 680, 423)).save(os.path.join(d, 'a.jpg'), quality=93)
    du.crop((686, 0, 1366, 423)).save(os.path.join(d, 'b.jpg'), quality=93)
    print('fotos ok', q['id'])
if falta:
    print('FALTAN capturas de:', ', '.join(falta)); sys.exit(1)
