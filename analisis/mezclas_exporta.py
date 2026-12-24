"""Estudio 3, mezclas: de salida/mez_*.npz y de las cuentas (datos/mezclas.json, mezclas_extra.json) a los datos de la página
(web/datos-mezclas.js). Todas las cifras que enseña la página salen de aquí.
uso: python3 mezclas_exporta.py"""
import os, sys, json, csv, glob
import numpy as np
sys.path.append('/home/claude/idioma/codigo')
import mezclas as M
assert hasattr(M, 'MOD'), M.__file__
from experimento import C, IDI, N

D = '/home/claude/idioma/'
INFO = {'en': dict(ingles=90, espanol=0), '9010': dict(ingles=81, espanol=1.5), '8020': dict(ingles=72, espanol=3.1), '7030': dict(ingles=63, espanol=4.7),
        '6040': dict(ingles=54, espanol=6.2), '5050': dict(ingles=45, espanol=7.8), '9b8020': dict(ingles=72, espanol=3.1), '9b6040': dict(ingles=54, espanol=6.2)}
REPO = {'en': 'datamix-2b-en', '9010': 'datamix-2b-90-10', '8020': 'datamix-2b-80-20', '7030': 'datamix-2b-70-30', '6040': 'datamix-2b-60-40', '5050': 'datamix-2b-50-50',
        '9b8020': 'datamix-9b-80-20', '9b6040': 'datamix-9b-60-40'}
VIS = ['milk', 'heart', 'snow', 'moon', 'house', 'book', 'bread', 'cheese', 'night', 'fish', 'butterfly', 'water', 'king', 'wedding', 'rain', 'tree']
r1 = lambda x: round(float(x), 1)


def clase(t, i, fin, ok):
    """Texto y clase de lo que se lee en una capa: en, sal (español) o nada."""
    s = str(t).strip(); q = s.lower()
    if q in ('sexe', 'sexo', 'porn', 'porno'): return ['', '']
    if not s or not all(ch.isalpha() or ch in "'-·" for ch in s) or len(s) > 14 or ord(max(s)) >= 0x250: return ['', '']
    ws = [w.lower() for w in C[i]['es'].split(';')]; en = [w.lower() for w in C[i]['en'].split(';')]
    if q in ws: return [s, 'sal']
    if any(q in (w, w + 's', w + 'es', w[:-1] + 'ies') for w in en): return [s, 'en']
    if any(w.startswith(q) for w in ws) and (len(q) >= 3 or (ok and q == fin)): return [s + '…', 'sal']
    if len(q) >= 3 and any(w.startswith(q) for w in en): return [s + '…', 'en']
    return [s, '']


def modelo(i, R, desde):
    t = 'cruc_es'; L = int(R['capas']); hay = R['hay|' + t]; q = R['lee|' + t]
    o = dict(id=i, repo='openeurollm/' + REPO[i], commit=str(R['commit'])[:10], capas=L, **INFO[i],
             nombre=dict((x, n) for x, n, _, _ in M.MOD)[i], tam=dict((x, s) for x, _, _, s in M.MOD)[i],
             aciertos={k: r1(100 * R['acierto|' + k].mean()) for k in ('cruc_es', 'fr>es', 'fr>ca', 'fr>gl', 'fr>eu')},
             curva=dict(en=[r1(100 * q[k][hay[:, 4], 4].mean()) for k in range(1, L + 1)], es=[r1(100 * q[k][hay[:, 0], 0].mean()) for k in range(1, L + 1)]))
    o['vis'] = {}; txt = R['txt']
    for w in VIS:
        c = next(k for k, e in enumerate(C) if e['en'].split(';')[0] == w); b = int(R['base|' + t][c]); ok = bool(R['acierto|' + t][c]); fin = str(txt[b]).strip().lower()
        d0 = int(L * desde); lin = [clase(txt[int(R['topcapa|' + t][k][c])], c, fin, ok) for k in range(d0, L + 1)]
        ult = max([k for k, x in enumerate(lin) if x[1] == 'en'], default=len(lin) - 7); lin = [x if x[1] or k > ult else ['', ''] for k, x in enumerate(lin)]
        if not lin[-1][0]: lin[-1] = [fin[:10], '']
        if not lin[-1][1] and not lin[-1][0].endswith('…'): lin[-1][0] += '…'
        v = [[round(float(q[k][c, 4]), 2), round(float(q[k][c, 0]), 2)] for k in range(d0, L + 1)]
        if ok: v[-1][1] = max(v[-1][1], round(float(R['pbase|' + t][c]), 2))
        o['vis'][w] = dict(ok=ok, p=round(float(R['pbase|' + t][c]), 3), d0=d0, w=lin, v=v)
    return o


def main():
    pre = json.load(open(D + 'datos/mezclas.json')); ex = json.load(open(D + 'datos/mezclas_extra.json')) if os.path.exists(D + 'datos/mezclas_extra.json') else {}
    mods = []
    for i, *_ in M.MOD:
        f = f'{D}salida/mez_{i}.npz'
        if not os.path.exists(f): continue
        R = np.load(f, allow_pickle=True); o = modelo(i, R, .42)
        for clave in ('cruc_es_95', 'cruc_es_85', 'fr>es_85', 'fr>es_95'):
            e = pre.get(clave, {}).get('modelos', {}).get(i)
            if e: o[clave] = {k: v for k, v in e.items() if k in ('pierde', 'divide', 'aguanta', 'partida', 'ingles_pico', 'pierde_fr', 'pierde_azar', 'n', 'capa')}
        mods.append(o)
    sol = {os.path.basename(f)[7:-5]: json.load(open(f)) for f in glob.glob(D + 'salida/mez/solape_*.json') if '_v' not in os.path.basename(f)}
    sol = {k: {t: v for t, v in x.items() if not t.startswith('por|')} for k, x in sol.items()}
    # los cuatro del primer estudio que salen en la vara: sus curvas en el crucigrama en español
    P1 = json.load(open(D + 'web/datos.json', encoding='utf-8'))
    primero = [dict(id=m['id'], nombre=m['nombre'], tam=m['tam'], capas=m['capas'], curva=dict(en=m['curva']['cruc_es']['en'], es=m['curva']['cruc_es']['es']))
               for m in P1['modelos'] if m['id'] in ('alia40', 's2', 's7', 'llama8')]
    # los puntos intermedios del entrenamiento: curvas y aciertos en cada paso
    pts = {}
    for f in sorted(glob.glob(D + 'salida/mez/punto_*.npz')):
        i, it = os.path.basename(f)[6:-4].split('_'); R = np.load(f, allow_pickle=True); t = 'cruc_es'; L = int(R['capas']); hay = R['hay|' + t]; q = R['lee|' + t]
        pts.setdefault(i, []).append(dict(paso=int(it), aciertos=r1(100 * R['acierto|' + t].mean()),
            curva=dict(en=[r1(100 * q[k][hay[:, 4], 4].mean()) for k in range(1, L + 1)], es=[r1(100 * q[k][hay[:, 0], 0].mean()) for k in range(1, L + 1)])))
    for i in pts:
        m = next(x for x in mods if x['id'] == i); pts[i].append(dict(paso=953675, aciertos=m['aciertos']['cruc_es'], curva=m['curva'])); pts[i].sort(key=lambda e: e['paso'])
    A = json.load(open(D + 'datos/gemelas_alia.json'))
    pal = {w: {k: next(c for c in C if c['en'].split(';')[0] == w)[k].split(';')[0] for k in ('es', 'en', 'fr', 'pista_es')} for w in VIS}
    sc = json.load(open(D + 'datos/mezclas_solape.json')) if os.path.exists(D + 'datos/mezclas_solape.json') else {}
    o = dict(n=N, modelos=mods, pre=pre, extra=ex, solape=sol, solape_cuenta=sc, palabras=pal, primero=primero, puntos=pts, otras={k: dict(nombre=v['nombre'], divide=round(float(np.exp(-v['pierde'][0])), 1), pierde=v['pierde']) for k, v in A['95'].items()})
    s = json.dumps(o, ensure_ascii=False, separators=(',', ':')); open(D + 'web/datos-mezclas.js', 'w', encoding='utf-8').write('export default ' + s)
    json.dump(o, open(D + 'datos/mezclas_pagina.json', 'w'), ensure_ascii=False); print(len(s) // 1000, 'KB', [m['id'] for m in mods])


if __name__ == '__main__':
    main()
