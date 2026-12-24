"""Estudio 3, exploratorio: ¿explica el parecido (solape) que la palabra francesa pese más en las mezclas con más francés?
Por concepto: lo que se pierde al borrar la francesa (mezclas.lee, caso 'fr') y qué parte de la dirección de la respuesta cae en lo
que se borra (salida/mez/solape_<id>.json, 'por|cruc_es'). Regresión con efecto fijo por concepto y errores agrupados por concepto,
con y sin el solape, en los conceptos que las cinco aciertan y tienen solape medido.
uso: python3 mezclas_solape_cuenta.py"""
import json
import numpy as np
import mezclas as M

MEZ = dict((i, m) for i, _, m, _ in M.MOD)


def ajuste(filas, cols_x):
    Z = np.array(filas, float); cs = sorted(set(Z[:, -1])); E = np.array([[1. if z[-1] == c else 0. for c in cs] for z in Z])
    X = np.column_stack([Z[:, k] for k in cols_x] + [E]); y = Z[:, 0]
    b = np.linalg.lstsq(X, y, rcond=None)[0]; e = y - X @ b; XX = np.linalg.pinv(X.T @ X)
    S = sum(np.outer(s, s) for c in cs for s in [X[Z[:, -1] == c].T @ e[Z[:, -1] == c]]); se = np.sqrt(np.diag(XX @ S @ XX))
    return [[M.r3(b[k]), M.r3(b[k] - 1.96 * se[k]), M.r3(b[k] + 1.96 * se[k])] for k in range(len(cols_x))], len(cs)


o = {}
for caso in ('fr', 'en'):
    T = {i: M.lee(i, 'cruc_es', caso, -1) for i in M.MULTI}
    so = {i: {c: s for c, s in json.load(open(f'{M.D}mez/solape_{i}.json'))['por|cruc_es'][caso]} for i in M.MULTI}
    cols = [c for c in M.comunes(T, M.MULTI) if all(c in so[i] for i in M.MULTI)]
    filas = [(-T[i]['v'][c], MEZ[i] / 10, so[i][c], T[i]['m0'][c], T[i]['m0'][c] ** 2, c) for i in M.MULTI for c in cols]
    sin, n = ajuste(filas, [1, 3, 4]); con, _ = ajuste(filas, [1, 2, 3, 4])
    med = {i: M.r3(np.mean([so[i][c] for c in cols])) for i in M.MULTI}
    # dentro de cada modelo: ¿pierden más los conceptos cuya palabra apunta más cerca de la respuesta?
    r = {i: M.r3(np.corrcoef([so[i][c] for c in cols], [-T[i]['v'][c] for c in cols])[0, 1]) for i in M.MULTI}
    o[caso] = dict(n=n, solape_medio=med, mezcla_sin_solape=sin[0], mezcla_con_solape=con[0], solape=con[1], r_dentro=r)
    print(caso, 'n', n, 'solape medio', med); print('   por 10 puntos de inglés, sin el solape:', sin[0], ' con el solape:', con[0], ' por punto de solape:', con[1]); print('   correlación dentro de cada modelo:', r)
json.dump(o, open('/home/claude/idioma/datos/mezclas_solape.json', 'w'), ensure_ascii=False, indent=1)
