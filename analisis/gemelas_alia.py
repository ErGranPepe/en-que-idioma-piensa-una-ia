"""La medida nueva (cuánta ventaja pierde cada respuesta sin la palabra inglesa) aplicada a los modelos del primer estudio. Crucigrama en español, soltando al 95 % de las capas.
No estaba en ningún plan: se hizo al ver que leer una lengua no la suelta del inglés, para comprobar que lo de ALIA no era también seguridad."""
import numpy as np, json, os
D='../'; N=171; lg=lambda p:np.log(np.clip(p,1e-6,1-1e-6)/(1-np.clip(p,1e-6,1-1e-6)))
NOM=dict(qwen8='Qwen3 8B',mistral8='Ministral 3 8B',llama70='Llama 3.1 70B',latxa8='Latxa 8B',llama8='Llama 3.1 8B',s7='Salamandra 7B',s2='Salamandra 2B',alia40='ALIA 40B'); PRI=dict(llama70='llama8')
def ic(v,B=20000,s=1):
    v=v[~np.isnan(v)]; r=np.random.default_rng(s); m=np.concatenate([v[r.integers(0,len(v),(1000,len(v)))].mean(1) for _ in range(B//1000)]); return [round(float(x),3) for x in (v.mean(),*np.percentile(m,[2.5,97.5]))]+[len(v)]
def lee(f,caso='en',cual=-1):
    PF=json.load(open(f'{D}datos/primeras_{PRI.get(f,f)}.json'))['cruc_es']
    if f=='llama8':        # en el primer estudio esta se soltó como mucho en la 27; al 95 % está medida en la original de las gemelas
        R=np.load(D+'resultados/gem_llama_orig.npz',allow_pickle=True); g='|cruc_es'; cas=[str(c) for c in R['casos'+g]]; base,pb,x,capa,de,top,p,rg=(R[k+g] for k in ('base','pbase','x','capa','de','top','p','rango')); su=R['suelta']
    else:
        q=f'{D}resultados/doble_{f}_95.npz'; R=np.load(q if os.path.exists(q) and cual==-1 else f'{D}resultados/doble_{f}.npz',allow_pickle=True); cas=[str(c) for c in R['casos']]; base,pb,x,capa,de,top,p,rg=(R[k] for k in ('base','p_base','x','capa','de','top','p','rango')); su=R['suelta']
    if caso not in cas: return None
    k=int(np.sort(su)[cual]); m=(x==cas.index(caso))&(capa==k); d=de[m]; v=np.full(N,np.nan); a=np.full(N,np.nan); m0=lg(pb.astype(float)); v[d]=lg(p[m].astype(float))-m0[d]; a[d]=top[m]==base[d]
    z=np.array([int(base[i]) in PF[i] for i in range(N)])&(rg[cas.index(caso)]>0); v[~z]=np.nan; a[~z]=np.nan; return dict(v=v,a=a,m0=np.where(z,m0,np.nan),capa=k,de=int(R['capas']))
def a_igual(a,b,cual=-1):
    """Lo que pierde de menos a que b entre respuestas que parten con la misma ventaja (regresión con ventaja y ventaja², errores agrupados por concepto)."""
    A,B=lee(a,'en',cual),lee(b,'en',cual); Z=np.array([(T['v'][c],T['m0'][c],k,c) for k,T in ((1.,A),(0.,B)) for c in range(N) if not np.isnan(T['v'][c])]); X=np.column_stack([Z[:,2],np.ones(len(Z)),Z[:,1],Z[:,1]**2]); y=Z[:,0]; q=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@q; XX=np.linalg.pinv(X.T@X)
    M=sum(np.outer(s,s) for c in np.unique(Z[:,3]) for s in [X[Z[:,3]==c].T@e[Z[:,3]==c]]); s=np.sqrt(np.diag(XX@M@XX))[0]; return [round(float(x),3) for x in (q[0],q[0]-1.96*s,q[0]+1.96*s)]+[round(float(100*q[0]/abs(np.nanmean(B['v']))),1)]
if __name__=='__main__':
    o={'iguales':{f'{a}-{b}':a_igual(a,b) for a,b in (('alia40','llama70'),('alia40','s7'),('alia40','llama8'),('llama70','llama8'),('latxa8','llama8'))}}; print(o['iguales'])
    for cual,n in ((-1,'95'),(0,'85')):
        T={f:lee(f,'en',cual) for f in NOM}; o[n]={}
        for f,t in T.items():
            if t is None: print('sin datos',f,n); continue
            o[n][f]=dict(nombre=NOM[f],capa=t['capa'],capas=t['de'],aguanta=[100*x if i<3 else x for i,x in enumerate(ic(t['a']))],pierde=ic(t['v']),partida=ic(t['m0'])); e=o[n][f]; print(n,f"{NOM[f]:15} capa {t['capa']}/{t['de']} aguanta {e['aguanta'][0]:5.1f} | parte {e['partida'][0]:.2f} | pierde {e['pierde'][0]:.2f} [{e['pierde'][1]:.2f}; {e['pierde'][2]:.2f}] | opciones entre {np.exp(-e['pierde'][0]):6.1f} [{np.exp(-e['pierde'][2]):.1f}; {np.exp(-e['pierde'][1]):.1f}] n={e['pierde'][3]}")
        o[n+'_pares']={}
        for a,b in (('alia40','llama70'),('alia40','s7'),('alia40','llama8'),('llama70','llama8'),('latxa8','llama8'),('s7','llama8')):
            if T[a] is None or T[b] is None: continue
            r=ic(T[a]['v']-T[b]['v']); o[n+'_pares'][f'{a}-{b}']=r; print('   ',n,f'{NOM[a]} pierde menos que {NOM[b]}: {r[0]:+.2f} [{r[1]:+.2f}; {r[2]:+.2f}] n={r[3]}')
        for c in ('es','fr'):
            print('   ',n,c,{f:(lambda t:None if t is None else round(float(np.exp(-np.nanmean(t['v']))),1))(lee(f,c,cual)) for f in NOM})
    json.dump(o,open(D+'datos/gemelas_alia.json','w'),ensure_ascii=False)
