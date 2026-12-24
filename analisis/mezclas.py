"""Cuentas del estudio 3, «mezclas», tal como se fijaron antes de medir (PLAN-mezclas.md).

La misma IA de OpenEuroLLM entrenada desde cero con distinta cantidad de inglés. Cada modelo tiene su fichero salida/mez_<id>.npz,
escrito por codigo/mezclas.py. Medida principal: crucigrama en español, borrando la palabra inglesa hasta el 95 % de las capas.

uso: python3 mezclas.py            (DATOS=<carpeta> para leer los .npz de otro sitio)
"""
import os, json
import numpy as np

D = os.environ.get('DATOS', '/home/claude/idioma/salida/')
EN, B, SEMILLA = 4, int(os.environ.get('REMUESTRAS', 20000)), 20261223
# id, nombre, % de inglés, código y mates en la mezcla (lo que fija OpenEuroLLM), tamaño
MOD = [('en', 'Solo inglés', 100, '2B'), ('9010', '90-10', 90, '2B'), ('8020', '80-20', 80, '2B'), ('7030', '70-30', 70, '2B'),
       ('6040', '60-40', 60, '2B'), ('5050', '50-50', 50, '2B'), ('9b8020', '80-20', 80, '9B'), ('9b6040', '60-40', 60, '9B')]
MULTI = ['9010', '8020', '7030', '6040', '5050']          # las cinco de 2B con otras lenguas: las de M1 y M2
lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
r3 = lambda x: round(float(x), 3)


def lee(m, tarea='cruc_es', caso='en', cual=-1):
    """Por concepto: lo que pierde (log-ventaja después − antes; negativo = pierde), si sigue empezando igual, la ventaja de partida
    y el inglés leído por dentro. Solo cuentan los conceptos que el modelo acierta y en los que hay algo que borrar."""
    f = f'{D}mez_{m}.npz'
    if not os.path.exists(f): return None
    R = np.load(f, allow_pickle=True); g = '|' + tarea
    cas = [str(c) for c in R['casos' + g]]
    if caso not in cas: return None
    base, pb, x, capa, de, top, p, rg, ac, le = (R[k + g] for k in ('base', 'pbase', 'x', 'capa', 'de', 'top', 'p', 'rango', 'acierto', 'lee'))
    k = int(np.sort(R['suelta'])[cual]); s = (x == cas.index(caso)) & (capa == k); d = de[s]; n = len(base)
    v, a = np.full(n, np.nan), np.full(n, np.nan); m0 = lg(pb.astype(float))
    v[d] = lg(p[s].astype(float)) - m0[d]; a[d] = top[s] == base[d]
    z = ac.astype(bool) & (rg[cas.index(caso)] > 0); v[~z] = np.nan; a[~z] = np.nan
    return dict(v=v, a=a, m0=np.where(z, m0, np.nan), ok=z, acierto=ac.astype(bool), ingles=le[:, :, EN], capa=k, capas=int(R['capas']), commit=str(R['commit']), revision=str(R['revision']))


def boot(f, cols, semilla=SEMILLA):
    """Estimación e intervalo del 95 % remuestreando conceptos: f recibe los índices de una muestra."""
    r = np.random.default_rng(semilla); n = len(cols); e = f(np.arange(n)); m = np.array([f(r.integers(0, n, n)) for _ in range(B)])
    return [r3(e), r3(np.percentile(m, 2.5)), r3(np.percentile(m, 97.5)), n]


def comunes(T, ids):
    """Conceptos que todos esos modelos aciertan y en los que hay algo que borrar."""
    return np.flatnonzero(np.all([T[i]['ok'] for i in ids], 0))


def pico(T, i, cols):
    """Lo máximo que se lee la palabra inglesa por dentro, entre capas, de media en esos conceptos (%)."""
    return 100 * np.nanmax(T[i]['ingles'][:, cols].mean(1))


def cuentas(tarea='cruc_es', cual=-1):
    T = {i: lee(i, tarea, 'en', cual) for i, *_ in MOD}; T = {i: t for i, t in T.items() if t is not None}
    o = dict(tarea=tarea, suelta='95' if cual == -1 else '85', modelos={})
    for i, nom, mez, tam in MOD:
        if i not in T: continue
        t = T[i]; c = np.flatnonzero(t['ok'])
        e = dict(nombre=nom, mezcla=mez, tam=tam, capa=t['capa'], capas=t['capas'], commit=t['commit'], aciertos=r3(100 * t['acierto'].mean()), n=int(len(c)))
        if len(c) >= 15:
            e['pierde'] = boot(lambda s: -np.nanmean(t['v'][c][s]), c); e['divide'] = round(float(np.exp(e['pierde'][0])), 2)
            e['aguanta'] = boot(lambda s: 100 * np.nanmean(t['a'][c][s]), c); e['partida'] = boot(lambda s: np.nanmean(t['m0'][c][s]), c)
            e['ingles_pico'] = r3(pico(T, i, c))
            for ctl in ('fr', 'azar'):
                u = lee(i, tarea, ctl, cual)
                if u is not None: e['pierde_' + ctl] = r3(-np.nanmean(u['v'][c]))
        o['modelos'][i] = e
    hay = [i for i in MULTI if i in T]
    # M0 y M1 y M2: 50-50 frente a 90-10 en sus conceptos comunes (si son menos de 15, la 80-20 sustituye a la 90-10)
    for bajo in ('9010', '8020'):
        if bajo in T and '5050' in T and len(comunes(T, [bajo, '5050'])) >= 15: break
    else: bajo = None
    if bajo:
        c = comunes(T, [bajo, '5050']); A, Z = T[bajo], T['5050']
        o['M2'] = dict(frente=bajo, pierde_de_mas=boot(lambda s: np.nanmean(Z['v'][c][s]) - np.nanmean(A['v'][c][s]), c),
                       divide=[round(float(np.exp(-np.nanmean(X['v'][c]))), 2) for X in (A, Z)])
        o['M1'] = dict(frente=bajo, ingles_de_mas=boot(lambda s: pico(T, bajo, c[s]) - pico(T, '5050', c[s]), c), picos=[r3(pico(T, x, c)) for x in (bajo, '5050')])
        o['M0'] = dict(frente=bajo, aciertos=[r3(100 * T[x]['acierto'].mean()) for x in (bajo, '5050')])
    # tendencia con las cinco (si tienen menos de 15 comunes, sin la 90-10)
    for gr in (hay, hay[1:]):
        c = comunes(T, gr) if len(gr) >= 3 else []
        if len(c) >= 15:
            xs = np.array([dict((i, m) for i, _, m, _ in MOD)[i] for i in gr], float)
            def pend(s, gr=gr, c=c, xs=xs):
                ys = np.array([-np.nanmean(T[i]['v'][c][s]) for i in gr]); return np.polyfit(xs, ys, 1)[0] * 10
            o['tendencia'] = dict(modelos=gr, por_10_puntos_de_ingles=boot(pend, c), pierde=[r3(-np.nanmean(T[i]['v'][c])) for i in gr])
            break
    # M3: en la 50-50, la inglesa frente a la francesa
    if '5050' in T:
        F_ = lee('5050', tarea, 'fr', cual)
        if F_ is not None:
            c = np.flatnonzero(T['5050']['ok'] & ~np.isnan(F_['v']))
            if len(c) >= 15: o['M3'] = dict(ingles_menos_frances=boot(lambda s: np.nanmean(F_['v'][c][s]) - np.nanmean(T['5050']['v'][c][s]), c))
    # M4: el tamaño, con la misma mezcla
    o['M4'] = {}
    for g, p in (('9b8020', '8020'), ('9b6040', '6040')):
        if g in T and p in T:
            c = comunes(T, [g, p])
            if len(c) >= 15: o['M4'][p] = dict(grande_pierde_de_menos=boot(lambda s: np.nanmean(T[g]['v'][c][s]) - np.nanmean(T[p]['v'][c][s]), c))
    return o


def veredicto(o):
    v = {}
    if 'M0' in o: v['M0'] = o['M0']['aciertos'][1] > o['M0']['aciertos'][0]
    if 'M1' in o: v['M1'] = o['M1']['ingles_de_mas'][1] > 0
    if 'M2' in o: v['M2'] = o['M2']['pierde_de_mas'][1] > 0
    if 'M3' in o: v['M3'] = o['M3']['ingles_menos_frances'][1] > 0
    if len(o.get('M4', {})) == 2: v['M4'] = all(x['grande_pierde_de_menos'][1] <= 0 <= x['grande_pierde_de_menos'][2] for x in o['M4'].values())
    return v


if __name__ == '__main__':
    todo = {}
    for tarea, cual in (('cruc_es', -1), ('cruc_es', 0), ('fr>es', 0), ('fr>es', -1)):
        o = cuentas(tarea, cual); todo[f"{tarea}_{o['suelta']}"] = o
        print(f"\n===== {tarea}, soltando al {o['suelta']} %")
        for i, e in o['modelos'].items():
            print(f"{e['tam']} {e['nombre']:11} aciertos {e['aciertos']:5.1f}  n {e['n']:3d}" + (f"  pierde {e['pierde']}  se divide entre {e['divide']}  aguanta {e['aguanta'][0]:.0f}  inglés por dentro {e['ingles_pico']:.0f} %  francesa {e.get('pierde_fr')}  otra inglesa {e.get('pierde_azar')}" if 'pierde' in e else ''))
        for k in ('M0', 'M1', 'M2', 'M3', 'M4', 'tendencia'):
            if k in o: print(k, o[k])
        if (tarea, cual) == ('cruc_es', -1): print('VEREDICTO', veredicto(o)); todo['veredicto'] = veredicto(o)
    json.dump(todo, open(os.environ.get('SALE', '/home/claude/idioma/datos/mezclas.json'), 'w'), ensure_ascii=False, indent=1)
