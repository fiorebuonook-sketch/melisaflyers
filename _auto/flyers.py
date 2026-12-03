#!/usr/bin/env python3
"""Arma los flyers y actualiza la app de Melisa a partir de _auto/estado.json.

Uso (desde la raíz del repo):
  python3 _auto/flyers.py            -> rehace solo lo que cambió (o todo si se pasa --todo)
  python3 _auto/flyers.py --todo     -> rehace los 25 flyers
  python3 _auto/flyers.py KP123 KP456 -> rehace esos

Qué hace:
- Etiquetas: "NUEVO INGRESO" o "BAJÓ DE PRECIO" duran DIAS_ETIQUETA días desde badge_desde;
  al vencer, la etiqueta se quita y el flyer se rehace solo.
- Genera KPxxxxxx.jpg (1706x3200), KPxxxxxx_mini.jpg (480x900) y KPxxxxxx_foto.jpg (720x540) en la raíz.
- Borra de la raíz los archivos de propiedades que ya no están en estado.json.
- Reescribe const D=[...] en index.html (con "v" para refrescar caché) y sube la versión de sw.js.
"""
import json, sys, os, re, glob, subprocess, tempfile, shutil, datetime
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTO = os.path.join(ROOT, '_auto')
KIT = os.path.join(ROOT, '_kit', 'make_flyer.py')
DIAS_ETIQUETA = 30
HOY = datetime.date.today()


def precio_txt(num, moneda):
    n = f"{int(round(num)):,}".replace(',', '.')
    return ('USD ' if moneda == 'usd' else '$ ') + n


def badge_vigente(p):
    if not p.get('badge') or not p.get('badge_desde'):
        return None
    d = datetime.date.fromisoformat(p['badge_desde'])
    return p['badge'] if (HOY - d).days < DIAS_ETIQUETA else None


def armar(pid, p, tmp):
    f = p['flyer']
    d = {"id": pid, "photos": ["hero.jpg", "a.jpg", "b.jpg"], "hero_y": f.get('hero_y', '50%'),
         "titulo": f['titulo'], "operacion": f['operacion'], "subtitulo": f['subtitulo'],
         "precio": precio_txt(p['precio_num'], p['moneda']), "loc1": f['loc1'], "loc2": f['loc2'],
         "features": f['features']}
    if len(f['titulo']) > 22: d['t1_size'] = 40
    if len(f['subtitulo']) > 36: d['t3_size'] = 36 if len(f['subtitulo']) <= 42 else 32
    if len(f['loc1']) > 18: d['loc_size'] = 24
    for k in ('t1_size', 't3_size', 'loc_size', 'price_size'):
        if k in f: d[k] = f[k]
    b = badge_vigente(p)
    if b: d['badge'] = b
    w = os.path.join(tmp, pid); os.makedirs(w, exist_ok=True)
    for n in ('hero', 'a', 'b'):
        shutil.copy(os.path.join(AUTO, 'fotos', pid, n + '.jpg'), os.path.join(w, n + '.jpg'))
    json.dump(d, open(os.path.join(w, 'data.json'), 'w'), ensure_ascii=False)
    subprocess.run(['python3', KIT, os.path.join(w, 'data.json')], check=True, capture_output=True)
    im = Image.open(os.path.join(w, f'Flyer_{pid}.png')).convert('RGB')
    im.save(os.path.join(ROOT, f'{pid}.jpg'), quality=88, optimize=True)
    im.resize((480, 900), Image.LANCZOS).save(os.path.join(ROOT, f'{pid}_mini.jpg'), quality=85)
    h = Image.open(os.path.join(w, 'hero.jpg')); W, H = h.size; cw = int(H * 4 / 3)
    h.crop(((W - cw) // 2, 0, (W - cw) // 2 + cw, H)).resize((720, 540), Image.LANCZOS).save(
        os.path.join(ROOT, f'{pid}_foto.jpg'), quality=85)
    p['badge_en_flyer'] = b


def main():
    est_path = os.path.join(AUTO, 'estado.json')
    est = json.load(open(est_path, encoding='utf8'))
    P = est['propiedades']
    args = sys.argv[1:]
    if '--todo' in args:
        rehacer = set(P)
    elif args:
        rehacer = set(a for a in args if a in P)
    else:
        rehacer = set()
    # rehacer también lo que no tiene flyer, o cuya etiqueta venció / cambió
    for pid, p in P.items():
        if not os.path.exists(os.path.join(ROOT, f'{pid}.jpg')) or p.get('badge_en_flyer') != badge_vigente(p):
            rehacer.add(pid)
    tmp = tempfile.mkdtemp()
    for pid in sorted(rehacer):
        P[pid]['v'] = P[pid].get('v', 1) + (1 if os.path.exists(os.path.join(ROOT, f'{pid}.jpg')) else 0)
        armar(pid, P[pid], tmp)
        print('flyer', pid, P[pid].get('badge_en_flyer') or '')
    # borrar propiedades dadas de baja
    for f in glob.glob(os.path.join(ROOT, 'KP*.jpg')):
        pid = os.path.basename(f).split('_')[0].split('.')[0]
        if pid not in P:
            os.remove(f); print('borrado', os.path.basename(f))
    # const D en index.html (más nuevas primero, por código)
    D = []
    for pid in sorted(P, key=lambda x: -int(x[2:])):
        p = P[pid]; a = p['app']
        e = {"id": pid, "titulo": a['titulo'], "op": "Venta" if p['op'] == 'V' else "Alquiler", "tipo": a['tipo'],
             "precio": precio_txt(p['precio_num'], p['moneda']), "dir": a['dir'], "zona": a['zona'], "f": a['f'],
             "n": int(pid[2:])}
        if p.get('v', 1) > 1: e['v'] = p['v']
        b = badge_vigente(p)
        if b: e['b'] = b  # etiqueta para la app (NUEVO INGRESO / BAJÓ DE PRECIO)
        D.append(e)
    ip = os.path.join(ROOT, 'index.html')
    s = open(ip, encoding='utf8').read()
    i = s.find('const D=')
    assert i >= 0, 'no encontré const D en index.html'
    _, fin = json.JSONDecoder().raw_decode(s, i + 8)
    s = s[:i + 8] + json.dumps(D, ensure_ascii=False) + s[fin:]
    open(ip, 'w', encoding='utf8').write(s)
    swp = os.path.join(ROOT, 'sw.js')
    sw = open(swp).read()
    sw = re.sub(r"melisaflyers-v(\d+)", lambda m: f"melisaflyers-v{int(m.group(1)) + 1}", sw, count=1)
    open(swp, 'w').write(sw)
    est['actualizado'] = HOY.isoformat()
    json.dump(est, open(est_path, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    print('listo:', len(P), 'propiedades,', len(rehacer), 'flyers rehechos')


if __name__ == '__main__':
    main()
