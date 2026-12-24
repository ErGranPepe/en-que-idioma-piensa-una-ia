"""Estudio 3, exploratorio: ¿la francesa pesa más en las mezclas con más francés porque apunta más cerca de la respuesta española?
Para cada concepto que el modelo acierta mide qué parte de la dirección de la respuesta (su primera ficha, centrada y con la norma final)
cae dentro de lo que se borra: las fichas de la palabra inglesa y las de la francesa, construidas igual que en codigo/mezclas.py.
Necesita los pesos: solo usa la matriz de palabras (atada a la de entrada) y la norma final.
uso: python3 mezclas_solape.py <id> <repo> [revision]"""
import sys, os, json, mmap
import numpy as np, torch
sys.path.insert(0, '/home/claude/idioma/codigo')
torch.serialization.set_default_mmap_options(mmap.MAP_SHARED)
from motor import Pesos
from experimento import C, IDI, N, Fichas, textos
from transformers import AutoTokenizer

i_, repo = sys.argv[1], sys.argv[2]; rev = sys.argv[3] if len(sys.argv) > 3 else 'main'
D = '/home/claude/idioma/'; car = f'{D}modelos/sol_{i_}'
P = Pesos(repo, car, revision=rev)
for f in P.arbol:
    if f.startswith(('tokenizer', 'special_tokens', 'added_tokens')) and P.arbol[f]['size'] < 60e6 and not f.endswith('.model'): P.texto(f)
tk = AutoTokenizer.from_pretrained(car)
U = P.tensor('model.embed_tokens.weight'); nf = P.tensor('model.norm.weight').float()
med = torch.stack([U[a:a + 16384].float().sum(0) for a in range(0, len(U), 16384)]).sum(0) / len(U)
Fi = Fichas(tk, min(len(U), len(tk))); S = [[Fi.empiezan(c[l], l) for l in IDI] for c in C]
R = np.load(f'{D}salida/mez_{i_}.npz', allow_pickle=True) if rev == 'main' else None
out = {}
for tarea in ('cruc_es', 'fr>es'):
    pre, fin, obj = textos(tarea); o = IDI.index(obj); base = R['base|' + tarea]; ac = R['acierto|' + tarea]
    sol = {'en': [], 'fr': []}; cual = {'en': [], 'fr': []}
    for i in range(N):
        if not ac[i]: continue
        v = (U[int(base[i])].float() - med) * nf; v = v / v.norm()
        for l in ('en', 'fr'):
            if l == 'fr' and tarea.startswith('fr>'): continue
            fs = [t for t in Fi.borrables(C[i][l], l) if t not in S[i][o]]
            if not fs: continue
            _, s, vt = torch.linalg.svd((U[fs].float() - med) * nf, full_matrices=False); r = int((s > 1e-3 * s[0]).sum())
            sol[l].append(float((vt[:r] @ v).pow(2).sum())); cual[l].append(i)
    out[tarea] = {l: [round(100 * float(np.mean(x)), 2), len(x)] for l, x in sol.items() if x}
    out['por|' + tarea] = {l: [[cual[l][k], round(100 * x[k], 4)] for k in range(len(x))] for l, x in sol.items() if x}
    print(i_, tarea, 'parte de la dirección de la respuesta que se lleva cada borrado (%):', out[tarea], flush=True)
json.dump(out, open(f'{D}salida/mez/solape_{i_}.json', 'w'))
import shutil; shutil.rmtree(car, ignore_errors=True)
