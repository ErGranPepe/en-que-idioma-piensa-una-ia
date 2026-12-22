"""Cifras del estudio, modelo a modelo: lo que pide el plan y el análisis de sensibilidad con la primera ficha aunque sea corta."""
import numpy as np, sys, os, csv, json, warnings; warnings.filterwarnings('ignore')
D='../'; IDI=['es','ca','gl','eu','en','fr','pt','it','de']; en=4
C=list(csv.DictReader(open(D+'datos/conceptos.tsv',encoding='utf-8'),delimiter='\t'))
def ic(v,B=20000,s=1):
    v=np.asarray(v,float); v=v[~np.isnan(v)]
    if len(v)==0: return (np.nan,)*3+(0,)
    r=np.random.default_rng(s); m=np.concatenate([v[r.integers(0,len(v),(1000,len(v)))].mean(1) for _ in range(B//1000)]); return (100*v.mean(),*(100*np.percentile(m,[2.5,97.5])),len(v))
f=lambda t:'%.1f [%.1f; %.1f] n=%d'%t
def primeras(R,g):
    """Primera ficha con la que el propio modelo escribe cada respuesta (aunque tenga 1 o 2 letras)."""
    p=D+f'datos/primeras_{R["ident"]}.json'
    return json.load(open(p))[g] if os.path.exists(p) else None
def lee(n): R=dict(np.load(f'{D}resultados/{n}.npz',allow_pickle=True)); R['ident']=n; return R
def analiza(n,ver=True):
    R=lee(n); L=int(R['capas']); o={}; pr=print if ver else (lambda *a:None); pr(f'\n===== {n}: {R["repo"]} · {L} capas · acierta {100*R["acierto|cruc_es"].mean():.0f} % del crucigrama')
    # P1
    P=R['P|cruc_es'].astype(float); h=R['hay|cruc_es']; cur=np.stack([[P[k,h[:,x],x].mean() for k in range(L+1)] for x in range(9)]); pico=cur.max(1); k=int(cur[en].argmax())
    ctl=max(pico[x] for x in (5,6,7,8)); pr('P1 inglés máx %.1f %% (capa %d de %d); ahí español %.1f %%; control mayor %.2f %% -> %.0f veces'%(100*pico[en],k,L,100*cur[0,k],100*ctl,pico[en]/ctl),'| fr %.2f de %.2f pt %.2f it %.2f ca %.2f gl %.2f eu %.2f'%tuple(100*pico[x] for x in(5,8,6,7,1,2,3)))
    pts=[int(x) for x in R['puntos']]; kk=min(pts,key=lambda x:abs(x-.85*L)); c=R['cir|cruc_es']; q=R['cirR|cruc_es']; top=R['cirtop|cruc_es']; idb=[str(x) for x in R['bor_idiomas|cruc_es']]
    base=R['top|cruc_es'][-1][:,0]; res={}
    pf=primeras(R,'cruc_es'); modos=[('plan',R['acierto|cruc_es'],q[:,0])]
    if pf: S=[set(x) for x in pf]; modos.append(('primera ficha',R['acierto|cruc_es']|np.array([base[i] in S[i] for i in range(len(S))]),q[:,0]|np.array([t in S[d] for t,d in zip(top,c[:,3])])))
    modos.append(('misma respuesta',np.ones(len(base),bool),np.array([t==base[d] for t,d in zip(top,c[:,3])])))
    for nm,ac,ok in modos:
        V={}
        for x,l in enumerate(idb):
            m=(c[:,0]==1)&(c[:,1]==x)&(c[:,2]==kk); v=np.full(len(ac),np.nan); v[c[m,3]]=ok[m]; v[~(ac&(R['rango|cruc_es'][x]>0))]=np.nan; V[l]=v
        ctr=np.nanmean(np.stack([V[l] for l in('fr','de','pt','it')]),0); pr(f'P2 [{nm}] base {100*ac.mean():.0f} %, suelta en {kk}: '+' '.join(f'{l} {100*np.nanmean(V[l]):.0f}' for l in idb)); pr('   se pierde de más con el inglés frente a la media de fr/de/pt/it:',f(ic(ctr-V['en'])),'| frente a azar:',f(ic(V['azar']-V['en'])),'| el español frente al inglés:',f(ic(V['en']-V['es'])))
        pr('   a la vez: en frente a fr/de:',f(ic((V['todo_fr']+V['todo_de'])/2-V['todo_en'])),'| en frente a azar',f(ic(V['todo_azar']-V['todo_en']))); res[nm]=dict(V=V,extra=ic(ctr-V['en']))
    # P3
    ac=R['acierto|cruc_es']; par=R['pareja']; fu=[str(x) for x in R['fuentes']]; mitad=np.random.default_rng(3).permutation(len(ac))%2; t=[]
    for x,fz in enumerate(fu):
        if fz=='cruc_es': continue
        ok=ac&ac[par]&R[f'acierto|{fz}'][par]; M={}
        for kt in [int(z) for z in R['capas_t']]:
            m=(c[:,0]==3)&(c[:,1]==x)&(c[:,2]==kt); v=np.full(len(ac),np.nan); v[c[m,3]]=q[m,1]; v[~ok]=np.nan; M[kt]=v
        w=np.full(len(ac),np.nan); el=[]
        for a in (0,1): mj=max(M,key=lambda z:np.nanmean(M[z][mitad==a]) if (ok&(mitad==a)).any() else 0); el.append(mj); w[mitad!=a]=M[mj][mitad!=a]
        t.append(f'{fz} {f(ic(w))} capas {el}')
    pr('P3 contesta B en español:',' | '.join(t))
    # P4
    for g in('fr>ca','fr>gl','fr>eu'):
        P=R[f'P|{g}'].astype(float); h=R[f'hay|{g}']; cu=np.stack([[P[k,h[:,x],x].mean() for k in range(L+1)] for x in range(9)]); ac=R[f'acierto|{g}']; cc=R[f'cir|{g}']; qq=R[f'cirR|{g}']; ib=[str(x) for x in R[f'bor_idiomas|{g}']]; V={}
        for x,l in enumerate(ib):
            m=(cc[:,0]==1)&(cc[:,1]==x)&(cc[:,2]==kk); v=np.full(len(ac),np.nan); v[cc[m,3]]=qq[m,0]; v[~(ac&(R[f'rango|{g}'][x]>0))]=np.nan; V[l]=v
        pr(f'P4 {g}: acierta {100*ac.mean():.0f} %; lee en {100*cu[en].max():.1f} es {100*cu[0].max():.1f} fr {100*cu[5].max():.1f} propio {100*cu[IDI.index(g[-2:])][:-4].max():.1f}; conserva '+' '.join(f'{l} {100*np.nanmean(V[l]):.0f}' for l in ib),'| es-en',f(ic(V['en']-V['es'])),'| en frente a fr',f(ic(V['fr']-V['en'])))
    return res
if __name__=='__main__':
    for n in (sys.argv[1:] or ['s2','s7','llama8']): analiza(n)
