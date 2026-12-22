"""Estudio 2, gemelas: segunda cuenta, escrita aparte y sin usar gemelas.py. Bucles sencillos, y errores por jackknife de conceptos."""
import sys, json, math, numpy as np
D='../'; L=['eu','ca','gl','es']; PR=dict(llama='llama8',qwen='qwen8',llama2='llama2')
def logit(p): p=min(max(float(p),1e-6),1-1e-6); return math.log(p)-math.log(1-p)
def filas(f,caso,cual):
    """{(gemela, lengua, concepto): (aguanta, ventaja que pierde)} de las respuestas que empiezan bien."""
    PF=json.load(open(f'{D}datos/primeras_{PR[f]}.json')); o={}
    for g in L+['orig']:
        R=np.load(f'{D}resultados/gem_{f}_{g}.npz',allow_pickle=True); k=int(R['suelta'][cual])
        for l in L:
            t=f'fr>{l}'; casos=[str(c) for c in R[f'casos|{t}']]; x0=casos.index(caso); base=R[f'base|{t}']; pb=R[f'pbase|{t}']; ac=R[f'acierto|{t}']; rg=R[f'rango|{t}']
            for x,capa,de,top,p in zip(R[f'x|{t}'],R[f'capa|{t}'],R[f'de|{t}'],R[f'top|{t}'],R[f'p|{t}']):
                if x!=x0 or capa!=k: continue
                i=int(de)
                if not (ac[i] or int(base[i]) in PF[t][i]) or rg[x0][i]==0: continue
                o[g,l,i]=(float(top==base[i]),logit(p)-logit(pb[i]),logit(pb[i]))
    return o
def usa(o): return [l for l in L if sum(all((g,l,i) in o for g in L) for i in range(171))>=15]      # regla del plan: con menos de 15 palabras comunes, la lengua y su copia salen
def D_de(o,q,fuera=None):
    s=[]; U=usa(o)
    for l in U:
        com=[i for i in range(171) if i!=fuera and all((g,l,i) in o for g in L)]
        m={g:sum(o[g,l,i][q] for i in com)/len(com) for g in U}; s.append(m[l]-sum(m[g] for g in U if g!=l)/(len(U)-1))
    return sum(s)/len(s),s
def base_(o,q):
    """media de lo que está fuera de la diagonal, para poner D en proporción"""
    r=[]; U=usa(o)
    for l in U:
        com=[i for i in range(171) if all((g,l,i) in o for g in L)]
        r+=[sum(o[g,l,i][q] for i in com)/len(com) for g in U if g!=l]
    return sum(r)/len(r)
for f in sys.argv[1:] or ['llama','qwen']:
    print('=====',f)
    for caso in ('en','azar'):
        for cual in (0,1):
            o=filas(f,caso,cual)
            for q,nom,e in ((0,'AGUANTE',100),(1,'VENTAJA',1),(2,'ventaja de partida',1)):
                if q==2 and (caso!='en' or cual): continue
                d,s=D_de(o,q); usados=[i for i in range(171) if any((g,l,i) in o for g in L for l in L)]
                j=np.array([D_de(o,q,i)[0] for i in usados]); n=len(j); se=math.sqrt((n-1)/n*((j-j.mean())**2).sum())
                print(f'  {caso:4} {(85,95)[cual]} % {nom:19} D = {e*d:6.2f}  ± {1.96*e*se:5.2f} → [{e*(d-1.96*se):.2f}; {e*(d+1.96*se):.2f}]  por lengua',[round(e*x,2) for x in s],f'| fuera de la diagonal {e*base_(o,q):.2f}')
