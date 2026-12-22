"""
Segunda pasada, más corta, sobre los mismos modelos. Dos cosas que el plan no pedía (análisis exploratorio):

1. ENTERA   ¿Escribe el modelo la palabra completa? Se le da pista + respuesta y se comprueba que en cada punto la ficha
            más probable es justo la siguiente (equivale a dejarle escribir hasta cerrar las comillas).
2. DOBLE    Si el modelo guarda la respuesta en dos sitios, «perro» y «dog», puede perder uno y tirar del otro.
            Se borra la palabra española, la inglesa, la francesa, y por parejas, desde la entrada hasta el 85 % de las capas.

3. ACENTO   115 frases en dos versiones, la española y el calco del inglés («tomar una decisión» / «hacer una decisión»): cuál
            prefiere el modelo, y si cambia al quitarle por dentro las palabras inglesas (o las francesas, como control).

uso: python3 doble.py <repo> <carpeta> <salida.npz> [--borrar_pesos]
"""
import argparse, csv, os, time
import numpy as np, torch
from transformers import AutoTokenizer
from motor import *
from experimento import C, IDI, EN, N, DAT, textos, corta, Fichas, Lente

CASOS_ = ['es', 'en', 'fr', 'de', 'azar', 'es+en', 'es+fr', 'es+de', 'es+azar', 'en+fr', 'todos menos es', 'fr+de+pt+it']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('repo'); ap.add_argument('carpeta'); ap.add_argument('salida'); ap.add_argument('--borrar_pesos', action='store_true')
    ap.add_argument('--entera', default='cruc_es', help='en qué ejercicios se comprueba la palabra completa'); ap.add_argument('--solo_calcos', action='store_true'); ap.add_argument('--corto', action='store_true', help='menos casos, para el modelo de 40B')
    ap.add_argument('--casos', default=''); ap.add_argument('--puntos', default='', help='dónde se suelta el borrado, en fracción de la profundidad'); ap.add_argument('--sin_calcos', action='store_true')
    ap.add_argument('--chino', default='', help='tabla con las palabras en chino: añade los casos zh (la suya) y azh (la de otro concepto) y su lectura')
    a = ap.parse_args(); t0 = time.time()
    P = Pesos(a.repo, a.carpeta, borrar=a.borrar_pesos)
    for f in P.arbol:
        if f.startswith(('tokenizer', 'special_tokens', 'added_tokens', 'vocab', 'merges')) and P.arbol[f]['size'] < 60e6 and not f.endswith('.model'): P.texto(f)
    tk = AutoTokenizer.from_pretrained(a.carpeta, **(dict(fix_mistral_regex=True) if 'mistral' in a.repo.lower() else {}))
    M = Motor(P); lente = Lente(M); Fi = Fichas(tk, min(lente.U.shape[0], len(tk)))
    CASOS = a.casos.split(',') if a.casos else ['es', 'en', 'fr', 'azar', 'es+en', 'es+fr'] if a.corto else CASOS_
    # ---- textos
    pre, fin, _ = textos('cruc_es')
    g = Grupo('cruc_es', *corta(tk, pre, fin)); g.tipo = 'palabra'
    grupos, enteras = [g], {}
    for n in filter(None, a.entera.split(',')):
        pre, fin, l = textos(n); filas, de = [], []
        for i, (c, f) in enumerate(zip(C, fin)):
            for w in c[l].split(';'): filas.append((f, w)); de.append(i)
        A = [tk(pre + f).input_ids for f, _ in filas]; B = [tk(pre + f + w + '"\n').input_ids for f, w in filas]
        k = 0
        while all(len(x) > k + 1 and x[k] == B[0][k] for x in B) and all(len(x) > k + 1 for x in A): k += 1
        e = Grupo('entera_' + n, B[0][:k], [b[k:] for b in B]); e.tipo = 'entera'; e.de = de
        # desde el último punto de la pista hasta la comilla que cierra
        e.ini = []; e.fin = []
        for (f, w), x, b in zip(filas, A, B):
            j = 0
            while j < min(len(x), len(b)) and x[j] == b[j]: j += 1
            e.ini.append(j - 1 - k)
            r = '';  t = j
            while t < len(b) and '"' not in (Fi.txt[b[t]] or ''): t += 1
            e.fin.append(t - k)
        grupos.append(e); enteras[n] = e
    # ---- frases con acento inglés
    K = list(csv.DictReader(open(f'{DAT}/calcos.tsv', encoding='utf-8'), delimiter='\t')); pre0 = tk('\n').input_ids
    fr = [tk('\n' + ' '.join((k['antes'], k[v], k['despues']))).input_ids[len(pre0):] for k in K for v in ('bueno', 'calco')]; calcos = {}
    for n in ([] if a.sin_calcos else ['nada'] if a.corto else ['nada', 'en', 'fr']):
        e = Grupo('calcos_' + n, pre0, fr); e.tipo = 'calcos'; grupos.append(e); calcos[n] = e
    # ---- qué se borra
    S = [[Fi.empiezan(c[l], l) for l in IDI] for c in C]; rng = np.random.default_rng(20261222); otra = np.zeros(N, int)
    for i in range(N):
        while True:
            j = int(rng.integers(N))
            if j != i and all(not (S[i][x] & S[j][x]) for x in range(9)): break
        otra[i] = rng.choice([k for k in range(N) if k not in (i, j)])
    ZH = []
    if a.chino:                                              # aquí una o dos letras ya son una palabra: cuentan las fichas que son la palabra entera
        for r in csv.DictReader(open(a.chino, encoding='utf-8'), delimiter='\t'): ZH.append(list(dict.fromkeys(t for w in r['zh'].split(';') for t in Fi._dos(w)))[:6])
        assert len(ZH) == N; print('fichas en chino por concepto:', round(float(np.mean([len(z) for z in ZH])), 1), '| sin ninguna:', sum(not z for z in ZH), flush=True)
    def fichas(i, l):
        if l in ('zh', 'azh'): return ZH[i if l == 'zh' else otra[i]]
        k, q = (otra[i], 'en') if l == 'azar' else (i, l)
        return [t for t in Fi.borrables(C[k][q], q) if q == 'es' or t not in S[i][0]]
    Q = []; rango = np.zeros((len(CASOS), N), int); hay = np.ones((len(CASOS), N), bool)
    for x, caso in enumerate(CASOS):
        fila = []
        for i in range(N):
            ls = ['en', 'fr', 'de', 'pt', 'it', 'ca', 'gl', 'eu'] if caso == 'todos menos es' else caso.split('+')
            fs = []
            for l in ls:
                u = fichas(i, l); hay[x, i] &= bool(u); fs += u
            if not fs: fila.append(torch.zeros(1, M.d)); continue
            _, s, vt = torch.linalg.svd((lente.U[list(dict.fromkeys(fs))].float() - lente.media) * lente.nf, full_matrices=False)
            r = int((s > 1e-3 * s[0]).sum()); fila.append(vt[:r].clone()); rango[x, i] = r
        Q.append(fila)
    k85 = int(round(.85 * M.L)); suelta = sorted({int(round(float(f) * M.L)) for f in a.puntos.split(',')}) if a.puntos else [k85] if a.corto else sorted({int(round(.75 * M.L)), k85}); todos = torch.arange(N)
    print(f'{a.repo}: {M.L} capas; dimensiones borradas', {c: round(float(rango[x].mean()), 1) for x, c in enumerate(CASOS)}, 'se suelta en', suelta, f'{time.time() - t0:.0f} s', flush=True)
    def quita(h, xs, de):
        h = h.clone()
        for n, (x, i) in enumerate(zip(xs.tolist(), de.tolist())): q = Q[x][i]; h[n] -= (q @ h[n]) @ q
        return h
    ult = lambda g: g.hs[torch.arange(g.n), g.ult]
    QQ = {}
    for l in ('en', 'fr'):                                   # las palabras de los 171 conceptos a la vez, 128 dimensiones, como en el estudio
        fs = sorted({t for c in C for t in Fi.borrables(c[l], l)}); QQ[l] = torch.linalg.svd((lente.U[fs].float() - lente.media) * lente.nf, full_matrices=False)[2][:128]
    conj = [sorted(S[i][EN] - S[i][0]) for i in range(N)], [sorted(S[i][0] - S[i][EN]) for i in range(N)]
    from experimento import pedidas
    ped2 = pedidas([x + y for x, y in zip(*conj)]); esen = torch.tensor([[t in set(conj[0][i]) for t in ped2[i].tolist()] for i in range(N)]); lee = np.zeros((M.L + 1, N, 2), 'f4'); pz = pedidas(ZH) if ZH else None; lee_zh = np.zeros((M.L + 1, N), 'f4'); top1 = np.zeros((M.L + 1, N), int); zh_sin_en = np.zeros((M.L + 1, N), 'f4')
    def en_capa(l, gr):
        if gr is g: q, _, _ = lente(ult(g), ped2, topk=1); lee[l, :, 0], lee[l, :, 1] = (q * esen).sum(-1).numpy(), (q * ~esen).sum(-1).numpy()
        if gr is g and ZH: q, ti_, _ = lente(ult(g), pz, topk=1); lee_zh[l] = q.sum(-1).numpy(); top1[l] = ti_[:, 0].numpy()
        if gr is g and ZH and l and 'en' in CASOS:           # qué queda del chino mientras se borra la inglesa
            m_ = (g.var['capa'] == 0) & (g.var['x'] == CASOS.index('en')); q, _, _ = lente(g.var['h'][m_], pz, topk=1); zh_sin_en[l] = q.sum(-1).numpy()
        if gr.tipo == 'calcos' and gr.nombre[7:] in QQ and l <= k85: q = QQ[gr.nombre[7:]]; gr.hs -= (gr.hs @ q.t()) @ q
    def variantes(l, gr):
        if gr is not g: return None
        if l == 0:
            de = todos.repeat(len(CASOS)); x = torch.arange(len(CASOS)).repeat_interleave(N)
            return dict(de=de, h=quita(ult(g)[de], x, de), x=x, capa=torch.zeros(len(de), dtype=torch.long))
        if l in suelta:
            m = g.var['capa'] == 0
            return dict(de=g.var['de'][m], h=g.var['h'][m], x=g.var['x'][m], capa=torch.full((int(m.sum()),), l))
        return None
    def retoca(l, gr):
        m = (g.var['capa'] == 0).nonzero()[:, 0]; g.var['h'][m] = quita(g.var['h'][m], g.var['x'][m], g.var['de'][m])
    tc = time.time()
    M.recorre(grupos, en_capa, variantes, retoca=retoca, aviso=lambda l, a_, b_: print(f'capa {l}/{M.L} {time.time() - tc:.0f} s', flush=True) if l % 8 == 0 else None)
    # ---- resultado
    out = dict(repo=a.repo, commit=P.commit, casos=CASOS, suelta=suelta, rango=rango, hay=hay, capas=M.L)
    _, base, pb = lente(ult(g), topk=1); out['base'] = base[:, 0].numpy()
    ped = [sorted({Bk for Bk in [b]}) for b in base[:, 0].tolist()]
    for n, e in enteras.items():
        idx = [(r, p) for r in range(e.n) for p in range(e.ini[r], e.fin[r])]
        _, ti, _ = lente(torch.stack([e.hs[r, p] for r, p in idx]), topk=1); bien = np.ones(e.n, bool)
        for (r, p), t in zip(idx, ti[:, 0].tolist()):
            sig = int(e.ids[r, p + 1])
            if p + 1 == e.fin[r]: ok = '"' in (Fi.txt[t] or '')           # al acabar la palabra tiene que cerrar las comillas
            else: ok = t == sig
            bien[r] &= ok
        x = np.zeros(N, bool)
        for r, i in enumerate(e.de): x[i] |= bien[r]
        out[f'entera|{n}'] = x; print(f'{n}: escribe la palabra entera en {x.mean():.0%}', flush=True)
    for n, e in calcos.items():                              # suma de log-probabilidades desde donde las dos versiones se separan
        L_ = np.zeros((len(K), 2))
        for i in range(len(K)):
            A, B = e.finales[2 * i], e.finales[2 * i + 1]; j = 0
            while A[j] == B[j]: j += 1
            for v_, X in enumerate((A, B)):
                r = 2 * i + v_; pos = torch.arange(j - 1, len(X) - 1) if j else None
                h_ = e.hs[r, pos] if j else torch.cat((e.hp[-1:], e.hs[r, :len(X) - 1])); q, _, _ = lente(h_, torch.tensor(X[j:])[:, None], topk=1); L_[i, v_] = float(q[:, 0].clamp(min=1e-30).log().sum())
        out[f'calcos|{n}'] = L_; cl = np.array([k['estado'] == 'claro' for k in K]); print(f'calcos sin {n}: prefiere el calco en {np.mean(L_[cl, 1] > L_[cl, 0]):.0%} de {cl.sum()} claros; diferencia media {np.mean(L_[cl, 0] - L_[cl, 1]):.2f}', flush=True)
    v = g.var; pp, ti, tp = [], [], []
    for t in range(0, len(v['h']), 4096):
        q, i_, p_ = lente(v['h'][t:t + 4096], base[v['de'][t:t + 4096]], topk=1); pp.append(q[:, 0].numpy()); ti.append(i_[:, 0].numpy())
    out.update(x=v['x'].numpy(), de=v['de'].numpy(), capa=v['capa'].numpy(), igual=np.concatenate(ti) == out['base'][v['de'].numpy()], top=np.concatenate(ti), p=np.concatenate(pp), p_base=pb[:, 0].numpy())
    out['lee'], out['lee_hay'] = lee, np.array([[bool(x), bool(y)] for x, y in zip(*conj)])
    if ZH: out['zh_sin_en'] = zh_sin_en; out['lee_zh'], out['top1'], out['txt'] = lee_zh, top1, np.array([Fi.txt[t] or '' for t in range(len(Fi.txt))]); print('chino por dentro, máximo %.1f %% en la capa %d' % (100 * lee_zh.mean(1).max(), lee_zh.mean(1).argmax()))
    np.savez_compressed(a.salida, **out); ok = out.get('entera|cruc_es', np.ones(N, bool))
    print('inglés por dentro, máximo %.1f %% en la capa %d' % (100 * lee[:, out['lee_hay'][:, 0], 0].mean(1).max(), lee[:, out['lee_hay'][:, 0], 0].mean(1).argmax()))
    for s in [0] + suelta:
        print('suelta en', s or 'nunca', {c: int(round(100 * np.mean([out['igual'][(out['x'] == x) & (out['capa'] == s) & (out['de'] == i)][0] for i in range(N) if ok[i] and hay[x, i]]))) for x, c in enumerate(CASOS)}, flush=True)
    print(f'guardado {a.salida}; total {time.time() - t0:.0f} s', flush=True)


if __name__ == '__main__':
    main()
