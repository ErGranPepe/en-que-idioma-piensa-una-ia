"""En Qwen, ¿cuánto de la palabra china se lleva el borrado de la inglesa, y al revés? Parte de la dirección (al cuadrado) que cae dentro de lo borrado."""
from solape import *
R=lee('qwen8'); W=matriz(str(R['repo']),str(R['commit']),['lm_head.weight','model.norm.weight']); U,nf=W['lm_head.weight'],W['model.norm.weight'].float(); med=torch.stack([U[a:a+8192].float().sum(0) for a in range(0,len(U),8192)]).sum(0)/len(U)
tk=AutoTokenizer.from_pretrained('../tokenizadores/qwen8'); Fi=E.Fichas(tk,min(len(U),len(tk))); S=[Fi.empiezan(c['es'],'es') for c in C]; ZH=[list(dict.fromkeys(t for w in r['zh'].split(';') for t in Fi._dos(w)))[:6] for r in csv.DictReader(open(D+'datos/chino.tsv',encoding='utf-8'),delimiter='\t')]
N=len(C); otra=R['otra']; d=lambda ts:(U[ts].float()-med)*nf
def base(ts): u,s,vt=torch.linalg.svd(d(ts),full_matrices=False); return vt[:int((s>1e-3*s[0]).sum())]
def dentro(ts,B): v=d(ts); v=v/v.norm(dim=1,keepdim=True); return float(((v@B.t())**2).sum(1).mean())
F={l:[[t for t in Fi.borrables(c[l],l) if l=='es' or t not in S[i]] for i,c in enumerate(C)] for l in ('es','en','fr','de')}; F['zh']=ZH; F['azar']=[F['en'][int(o)] for o in otra]; F['azh']=[ZH[int(o)] for o in otra]
o={a:{b:round(100*float(np.nanmean([dentro(F[a][i],base(F[b][i])) if F[a][i] and F[b][i] else np.nan for i in range(N)])),1) for b in ('zh','azh','en','azar','es','fr','de') if a!=b} for a in ('zh','en','es')}
json.dump(o,open(D+'datos/chino_solape.json','w')); print('parte de la palabra (fila) que se lleva cada borrado (columna), en %'); [print(a,v) for a,v in o.items()]
