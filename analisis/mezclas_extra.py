"""Estudio 3: lo que el plan dejaba sin predicción (exploratorio). Usa las funciones de mezclas.py sin cambiarlas.
1. A igual ventaja: lo que pierde cada mezcla comparando respuestas que parten igual de seguras (inglesa y francesa).
2. Las traducciones al catalán, al gallego y al euskera.
3. Los puntos intermedios del entrenamiento (salida/mez/punto_<id>_<iter>.npz).
uso: python3 mezclas_extra.py"""
import os, glob, json
import numpy as np
import mezclas as M

MEZ = dict((i, m) for i, _, m, _ in M.MOD)


def ajusta(T, ids, cols):
    """Regresión de lo que pierde con la mezcla (puntos de inglés / 10), la ventaja de partida y su cuadrado, con efecto fijo por concepto;
    errores agrupados por concepto. Devuelve lo que cambia la pérdida por cada 10 puntos de inglés (positivo: más inglés, más pierde)."""
    filas = [(-T[i]['v'][c], MEZ[i] / 10, T[i]['m0'][c], c) for i in ids for c in cols]
    Z = np.array(filas, float); cs = sorted(set(cols)); E = np.array([[1. if z[3] == c else 0. for c in cs] for z in Z])
    X = np.column_stack([Z[:, 1], Z[:, 2], Z[:, 2] ** 2, E]); y = Z[:, 0]
    b = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X @ b; XX = np.linalg.pinv(X.T @ X)
    S = sum(np.outer(s, s) for c in cs for s in [X[Z[:, 3] == c].T @ e[Z[:, 3] == c]]); se = np.sqrt(np.diag(XX @ S @ XX))[0]
    return [M.r3(b[0]), M.r3(b[0] - 1.96 * se), M.r3(b[0] + 1.96 * se), len(cs)]


def bruto(T, ids, cols):
    """La misma pendiente sin ajustar por la ventaja."""
    xs = np.array([MEZ[i] / 10 for i in ids]); f = lambda s: np.polyfit(xs, [-np.nanmean(T[i]['v'][cols][s]) for i in ids], 1)[0]
    return M.boot(f, cols)


def partida(T, ids, cols):
    xs = np.array([MEZ[i] / 10 for i in ids]); f = lambda s: np.polyfit(xs, [np.nanmean(T[i]['m0'][cols][s]) for i in ids], 1)[0]
    return M.boot(f, cols)


if __name__ == '__main__':
    o = {}
    for tarea in ('cruc_es', 'fr>es', 'fr>ca', 'fr>gl', 'fr>eu'):
        for caso in ('en', 'fr', 'azar'):
            if caso == 'fr' and tarea.startswith('fr>'): continue        # en las traducciones la francesa es la palabra que se da
            T = {i: M.lee(i, tarea, caso, -1) for i in M.MULTI}; T = {i: t for i, t in T.items() if t is not None}
            if len(T) < 5: continue
            cols = M.comunes(T, M.MULTI)
            if len(cols) < 15: print(tarea, caso, 'pocos conceptos comunes:', len(cols)); continue
            r = dict(n=len(cols), pierde={i: M.r3(-np.nanmean(T[i]['v'][cols])) for i in M.MULTI}, parte={i: M.r3(np.nanmean(T[i]['m0'][cols])) for i in M.MULTI},
                     bruto=bruto(T, M.MULTI, cols), igual=ajusta(T, M.MULTI, cols), parte_pendiente=partida(T, M.MULTI, cols))
            o[f'{tarea}|{caso}'] = r; print(f"{tarea:8s} {caso:5s} n {r['n']:3d} pierde {r['pierde']}  por 10 puntos de inglés: bruto {r['bruto']}  a igual ventaja {r['igual']}  ventaja de partida {r['parte_pendiente']}")
    # los puntos intermedios
    P = {}
    for f in sorted(glob.glob(M.D + 'mez/punto_*.npz')):
        i, it = os.path.basename(f)[6:-4].split('_'); P.setdefault(i, {})[int(it)] = f
    o['puntos'] = {}
    for i, d in P.items():
        d[953675] = f'{M.D}mez_{i}.npz'
        for it in sorted(d):
            # mezclas.lee abre <D>mez_<nombre>.npz: los puntos se enlazan con ese nombre en una carpeta aparte
            if it == 953675: M.D, guarda, nombre = M.D, M.D, i
            else:
                os.makedirs('/tmp/puntos_mez', exist_ok=True); nombre = f'{i}_{it:07d}'; enl = f'/tmp/puntos_mez/mez_{nombre}.npz'
                if not os.path.exists(enl): os.symlink(d[it], enl)
                M.D, guarda = '/tmp/puntos_mez/', M.D
            t = M.lee(nombre); F_ = M.lee(nombre, caso='fr'); M.D = guarda
            if t is None: continue
            c = np.flatnonzero(t['ok']); e = dict(paso=it, aciertos=M.r3(100 * t['acierto'].mean()), n=int(len(c)))
            if len(c) >= 15:
                e.update(pierde=M.r3(-np.nanmean(t['v'][c])), parte=M.r3(np.nanmean(t['m0'][c])), ingles_pico=M.r3(100 * np.nanmax(t['ingles'][:, c].mean(1))),
                         frances=M.r3(-np.nanmean(F_['v'][c])) if F_ is not None else None)
            o['puntos'].setdefault(i, []).append(e); print('punto', i, e)
    # los mismos puntos en las palabras que el modelo acierta en todos los momentos medibles: lo que pierde no depende de qué palabras entran
    o['puntos_comunes'] = {}
    for i, d in P.items():
        T = {}
        for it in sorted(d):
            if it == 953675: M.D, guarda, nombre = M.D, M.D, i
            else: M.D, guarda, nombre = '/tmp/puntos_mez/', M.D, f'{i}_{it:07d}'
            t = M.lee(nombre); M.D = guarda
            if t is not None and t['ok'].sum() >= 15: T[it] = t
        c = np.flatnonzero(np.all([T[k]['ok'] for k in T], 0)); its = sorted(T)
        if len(c) < 15: continue
        dif = M.boot(lambda s: np.nanmean(-T[its[-2]]['v'][c][s]) - np.nanmean(-T[its[-1]]['v'][c][s]), c)
        o['puntos_comunes'][i] = dict(n=int(len(c)), pierde={str(k): M.r3(-np.nanmean(T[k]['v'][c])) for k in its}, parte={str(k): M.r3(np.nanmean(T[k]['m0'][c])) for k in its}, penultimo_menos_final=dif)
        print('puntos en comunes', i, o['puntos_comunes'][i])
    json.dump(o, open('/home/claude/idioma/datos/mezclas_extra.json', 'w'), ensure_ascii=False, indent=1)


def a_igual(a, b, tarea='cruc_es', caso='en', cual=-1):
    """Lo que pierde de menos a que b comparando respuestas que parten con la misma ventaja: regresión con indicador de modelo,
    ventaja y ventaja², efecto fijo por concepto, errores agrupados por concepto. Positivo: a pierde menos."""
    A, B_ = M.lee(a, tarea, caso, cual), M.lee(b, tarea, caso, cual); cols = M.comunes({a: A, b: B_}, [a, b])
    Z = np.array([(-T['v'][c], k, T['m0'][c], c) for k, T in ((1., A), (0., B_)) for c in cols], float); cs = list(cols)
    E = np.array([[1. if z[3] == c else 0. for c in cs] for z in Z]); X = np.column_stack([Z[:, 1], Z[:, 2], Z[:, 2] ** 2, E]); y = Z[:, 0]
    q = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X @ q; XX = np.linalg.pinv(X.T @ X)
    S = sum(np.outer(s, s) for c in cs for s in [X[Z[:, 3] == c].T @ e[Z[:, 3] == c]]); se = np.sqrt(np.diag(XX @ S @ XX))[0]
    return [M.r3(-q[0]), M.r3(-q[0] - 1.96 * se), M.r3(-q[0] + 1.96 * se), len(cs), M.r3(np.nanmean(A['m0'][cols])), M.r3(np.nanmean(B_['m0'][cols]))]


if __name__ == '__main__':
    o = json.load(open('/home/claude/idioma/datos/mezclas_extra.json')); o['iguales'] = {}
    for a, b in (('5050', '9010'), ('9b8020', '8020'), ('9b6040', '6040'), ('9b6040', '9b8020')):
        for tarea, cual in (('cruc_es', -1), ('cruc_es', 0), ('fr>es', 0), ('fr>es', -1)):
            r = a_igual(a, b, tarea, 'en', cual); o['iguales'][f'{a}-{b}|{tarea}|{"95" if cual == -1 else "85"}'] = r
            print(f'{a} pierde de menos que {b} a igual ventaja, {tarea} {"95" if cual == -1 else "85"}: {r[:4]}  (parten {r[4]} y {r[5]})')
    json.dump(o, open('/home/claude/idioma/datos/mezclas_extra.json', 'w'), ensure_ascii=False, indent=1)
