"""Estudio 2: para las palabras que se enseñan en la página, la probabilidad en cada capa de la palabra inglesa, de la china y de la ficha con la que empieza la respuesta
(en gemelas.py la lengua de salida solo cuenta con trozos de 3 letras o más, y «esne» empieza por «es»). No entra en ninguna cuenta.
uso: python3 gemelas_vis.py <familia> <copia> <repo>"""
import sys, json, csv, os, numpy as np, torch; sys.path.insert(0,'../codigo')
from transformers import AutoTokenizer; from motor import *; from experimento import C, IDI, EN, N, textos, corta, Fichas, Lente, pedidas
VIS=['milk','heart','snow','moon','house','book','bread','cheese','night','fish','butterfly','water']      # las de gemelas_exporta.py
B='../'; f,g,repo=sys.argv[1:4]; car=f'{B}modelos/v_{f}_{g}'; PR=dict(llama='llama8',qwen='qwen8',llama2='llama2')[f]; PF=json.load(open(f'{B}datos/primeras_{PR}.json'))
P=Pesos(repo,car,borrar=True)
for x in P.arbol:
    if x.startswith(('tokenizer','special_tokens','added_tokens','vocab','merges')) and P.arbol[x]['size']<60e6 and not x.endswith('.model'): P.texto(x)
tk=AutoTokenizer.from_pretrained(car); M=Motor(P); lente=Lente(M); Fi=Fichas(tk,min(lente.U.shape[0],len(tk))); qui=[next(i for i,c in enumerate(C) if c['en'].split(';')[0]==w) for w in VIS]
zhs=[r['zh'] for r in csv.DictReader(open(B+'datos/chino.tsv',encoding='utf-8'),delimiter='\t')]; gr=[]
for l in ('eu','ca','gl','es'):
    pre,fin,_=textos(f'fr>{l}'); pr,fi=corta(tk,pre,fin); q=Grupo(l,pr,[fi[i] for i in qui]); en=[Fi.empiezan(C[i]['en'],'en') for i in qui]; sal=[set(PF[f'fr>{l}'][i])|(Fi.empiezan(C[i][l],l)-e) for i,e in zip(qui,en)]; zh=[set(t for w in zhs[i].split(';') for t in Fi._dos(w)) for i in qui]
    en=[e-s for e,s in zip(en,sal)]; q.se=[pedidas([sorted(s) for s in S]) for S in (en,sal,zh)]; q.p=np.zeros((M.L+1,len(qui),3),'f4'); q.t=np.zeros((M.L+1,len(qui)),'i4'); gr.append(q)
def en_capa(l,q):
    h=q.hs[torch.arange(q.n),q.ult]
    for x,ped in enumerate(q.se): a,ti,_=lente(h,ped,topk=1); q.p[l,:,x]=a.sum(-1).numpy(); q.t[l]=ti[:,0].numpy()
M.recorre(gr,en_capa)
np.savez_compressed(f'{B}resultados/vis_{f}_{g}.npz',vis=VIS,**{f'p|{q.nombre}':q.p for q in gr},**{f't|{q.nombre}':q.t for q in gr})
for x in os.listdir(car):
    if x.endswith(('.safetensors','.bin','.parte')): os.remove(os.path.join(car,x))
R=np.load(f'{B}resultados/gem_{f}_{g}.npz',allow_pickle=True); print(f,g,'mismas palabras que en la medida:',np.mean([[(q.t[k]==R[f'topcapa|fr>{q.nombre}'][k][qui]).mean() for k in range(1,M.L+1)] for q in gr]).round(3),'esne',q.p.shape, gr[0].p[-4:,0].round(2).tolist(),flush=True)
