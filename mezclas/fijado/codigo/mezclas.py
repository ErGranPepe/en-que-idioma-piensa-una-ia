"""
Estudio 3, «mezclas»: la misma IA entrenada desde cero con distinta cantidad de inglés (OpenEuroLLM, datamix).

Es el programa del estudio 2 (gemelas.py) sin cambiar la medida: cada modelo escribe las 171 palabras en euskera, catalán, gallego y
español, traduciendo del francés, y resuelve el crucigrama en español. En el último punto se le borra una palabra desde la entrada: la
inglesa, la de otro concepto, la francesa, la española o la propia. El borrado se suelta al 85 % y al 95 % de las capas.
Lo único nuevo: --revision, para abrir los puntos intermedios del entrenamiento. Plan y predicciones: PLAN-mezclas.md.

uso: python3 mezclas.py <repo> <carpeta> <salida.npz> [--revision main] [--borrar_pesos]
"""
import argparse, csv, time
import numpy as np, torch
from transformers import AutoTokenizer
from motor import *
from experimento import C, IDI, EN, N, textos, corta, Fichas, Lente, pedidas

TAREAS = ['fr>eu', 'fr>ca', 'fr>gl', 'fr>es', 'cruc_es']
R = 6                                                    # fichas por palabra, como en el estudio 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('repo'); ap.add_argument('carpeta'); ap.add_argument('salida'); ap.add_argument('--borrar_pesos', action='store_true')
    ap.add_argument('--chino', default='', help='tabla de palabras en chino: añade los casos zh (la suya) y azh (la de otro concepto)'); ap.add_argument('--revision', default='main', help='rama o commit: los puntos intermedios del entrenamiento')
    a = ap.parse_args(); t0 = time.time()
    P = Pesos(a.repo, a.carpeta, borrar=a.borrar_pesos, revision=a.revision)
    for f in P.arbol:
        if f.startswith(('tokenizer', 'special_tokens', 'added_tokens', 'vocab', 'merges')) and P.arbol[f]['size'] < 60e6 and not f.endswith('.model'): P.texto(f)
    tk = AutoTokenizer.from_pretrained(a.carpeta)
    M = Motor(P); lente = Lente(M); Fi = Fichas(tk, min(lente.U.shape[0], len(tk)))

    # ---- textos y fichas de cada palabra (igual que en el estudio 1)
    grupos = []
    for n in TAREAS:
        pre, fin, obj = textos(n); g = Grupo(n, *corta(tk, pre, fin)); g.obj = obj; g.o = IDI.index(obj); grupos.append(g)
    S = [[Fi.empiezan(c[l], l) for l in IDI] for c in C]
    rng = np.random.default_rng(20261222); otra = np.zeros(N, int)
    for i in range(N):
        while True:
            j = int(rng.integers(N))
            if j != i and all(not (S[i][x] & S[j][x]) for x in range(9)): break
        otra[i] = rng.choice([k for k in range(N) if k not in (i, j)])
    ZH = [list(dict.fromkeys(t for w in r['zh'].split(';') for t in Fi._dos(w)))[:R] for r in csv.DictReader(open(a.chino, encoding='utf-8'), delimiter='\t')] if a.chino else []
    cuenta = [{} for _ in C]
    for i in range(N):
        for s in S[i]:
            for t in s: cuenta[i][t] = cuenta[i].get(t, 0) + 1
    pz = pedidas(ZH) if ZH else None

    def fichas(i, caso, g):
        if caso in ('zh', 'azh'): return ZH[i if caso == 'zh' else otra[i]]
        k, l = (otra[i], 'en') if caso == 'azar' else (i, g.obj if caso == 'propia' else caso)
        return [t for t in Fi.borrables(C[k][l], l) if l == g.obj or t not in S[i][g.o]]

    for g in grupos:
        g.casos = ['en', 'azar', 'fr'] + (['es'] if g.obj != 'es' else []) + (['zh', 'azh'] if ZH else []) + ['propia']
        g.Q, g.rango = torch.zeros(len(g.casos), N, R, M.d), np.zeros((len(g.casos), N), int)
        for x, caso in enumerate(g.casos):
            for i in range(N):
                fs = fichas(i, caso, g)
                if not fs: continue
                _, s, vt = torch.linalg.svd((lente.U[fs].float() - lente.media) * lente.nf, full_matrices=False)
                r = int((s > 1e-3 * s[0]).sum()); g.Q[x, i, :r], g.rango[x, i] = vt[:r], r
        g.Q = g.Q.reshape(-1, R, M.d)
        # qué lee la lente: fichas de una sola lengua, y las de la lengua en que escribe (menos las que valen también en inglés)
        sets = [[(S[i][g.o] - S[i][EN]) if x == g.o else {t for t in S[i][x] if cuenta[i][t] == 1} for x in range(9)] for i in range(N)]
        juntas = [sorted(set().union(*s)) for s in sets]; g.ped = pedidas(juntas); g.masc = torch.zeros(N, 9, g.ped.shape[1], dtype=torch.bool)
        for i in range(N):
            for x in range(9):
                for j, t in enumerate(juntas[i]): g.masc[i, x, j] = t in sets[i][x]
        g.lee, g.zh, g.top = np.zeros((M.L + 1, N, 9), 'f4'), np.zeros((M.L + 1, N), 'f4'), np.zeros((M.L + 1, N), 'i4')
    suelta = sorted({int(round(.85 * M.L)), int(round(.95 * M.L))}); todos = torch.arange(N)
    print(f'{a.repo} versión {P.commit[:10]}: {M.L} capas; se suelta en {suelta}; fichas borradas', {c: round(float(grupos[0].rango[x].mean()), 1) for x, c in enumerate(grupos[0].casos)}, f'{time.time() - t0:.0f} s', flush=True)

    ult = lambda g: g.hs[torch.arange(g.n), g.ult]
    quita = lambda g, h: h - torch.einsum('nr,nrd->nd', torch.einsum('nd,nrd->nr', h, g.Q), g.Q)

    def en_capa(l, g):
        h = ult(g); q, ti, _ = lente(h, g.ped, topk=1); g.top[l] = ti[:, 0].numpy()
        for x in range(9): g.lee[l, :, x] = (q * g.masc[:, x]).sum(-1).numpy()
        if ZH: g.zh[l] = lente(h, pz, topk=1)[0].sum(-1).numpy()

    def variantes(l, g):
        k = len(g.casos) * N
        if l == 0:
            de = todos.repeat(len(g.casos)); return dict(de=de, h=quita(g, ult(g)[de]), x=torch.arange(len(g.casos)).repeat_interleave(N), capa=torch.zeros(k, dtype=torch.long))
        if l in suelta: return dict(de=g.var['de'][:k], h=g.var['h'][:k], x=g.var['x'][:k], capa=torch.full((k,), l))

    def retoca(l, g):
        k = len(g.casos) * N; g.var['h'][:k] = quita(g, g.var['h'][:k])      # las k primeras son las que no se han soltado

    tc = time.time()
    M.recorre(grupos, en_capa, variantes, retoca=retoca, aviso=lambda l, e_, c_: print(f'capa {l}/{M.L}  espera {e_:.1f} s  cálculo {c_:.1f} s  total {time.time() - tc:.0f} s', flush=True) if l % 8 == 0 else None)

    out = dict(repo=a.repo, revision=a.revision, commit=P.commit, capas=M.L, tareas=TAREAS, suelta=suelta, idiomas=IDI, otra=otra, txt=np.array([s or '' for s in Fi.txt]))
    for g in grupos:
        n = g.nombre; _, b, pb = lente(ult(g), topk=1); b, pb = b[:, 0], pb[:, 0]; top, p = [], []
        for t in range(0, len(g.var['h']), 4096):
            q, i_, _ = lente(g.var['h'][t:t + 4096], b[g.var['de'][t:t + 4096]][:, None], topk=1); p.append(q[:, 0].numpy()); top.append(i_[:, 0].numpy())
        ac = np.array([int(b[i]) in S[i][g.o] for i in range(N)])
        out.update({f'casos|{n}': g.casos, f'rango|{n}': g.rango, f'base|{n}': b.numpy(), f'pbase|{n}': pb.numpy(), f'acierto|{n}': ac, f'x|{n}': g.var['x'].numpy(), f'capa|{n}': g.var['capa'].numpy(), f'de|{n}': g.var['de'].numpy(),
                    f'top|{n}': np.concatenate(top), f'p|{n}': np.concatenate(p), f'lee|{n}': g.lee, f'zh|{n}': g.zh, f'topcapa|{n}': g.top, f'hay|{n}': g.masc.any(-1).numpy()})
        print(f'{n:8s} aciertos {ac.mean():.0%}', flush=True)
    np.savez_compressed(a.salida, **out); print(f'guardado {a.salida}; total {time.time() - t0:.0f} s', flush=True)


if __name__ == '__main__':
    main()
