"""Estudio 2, gemelas. Cuentas de PLAN-gemelas.md. uso: python3 gemelas.py [familia …]"""
import sys, json, os, csv, numpy as np
D='/home/claude/idioma/'; C=list(csv.DictReader(open(D+'datos/conceptos.tsv',encoding='utf-8'),delimiter='\t')); N=len(C); LEN=['eu','ca','gl','es']; NOM=dict(eu='euskera',ca='catalán',gl='gallego',es='español',orig='original')
FAM=dict(llama=('Llama 3.1 8B','llama8'),qwen=('Qwen3 8B','qwen8'),llama2=('Llama 2 7B','llama2'),qwen14=('Qwen3 14B','qwen8'))
lg=lambda p:np.log(np.clip(p,1e-6,1-1e-6)/(1-np.clip(p,1e-6,1-1e-6)))
def lee(f,g): p=f'{D}salida/gem_{f}_{g}.npz'; return dict(np.load(p,allow_pickle=True)) if os.path.exists(p) else None
def vec(R,t,caso,prof,PF):
    """Por concepto: si aguanta, cuánta ventaja pierde y si empezaba bien. prof: 0 = 85 %, 1 = 95 %."""
    b=R[f'base|{t}']; ok=R[f'acierto|{t}']|np.array([int(b[i]) in PF[t][i] for i in range(N)]); x=[str(q) for q in R[f'casos|{t}']].index(caso); k=int(R['suelta'][prof]); m=(R[f'x|{t}']==x)&(R[f'capa|{t}']==k); d=R[f'de|{t}'][m]
    a=np.full(N,np.nan); v=np.full(N,np.nan); a[d]=R[f'top|{t}'][m]==b[d]; v[d]=lg(R[f'p|{t}'][m].astype(float))-lg(R[f'pbase|{t}'][d].astype(float)); z=ok&(R[f'rango|{t}'][x]>0); a[~z]=np.nan; v[~z]=np.nan; return a,v,ok
def tabla(f,caso='en',prof=0,med=0,ver=False,tareas=None):
    """Devuelve X[gemela, lengua, concepto] con hueco donde no las cuatro empiezan bien, y la original aparte."""
    PF=json.load(open(f'{D}datos/primeras_{FAM[f][1]}.json')); Rs={g:lee(f,g) for g in LEN+['orig']}; t=tareas or [f'fr>{g}' for g in LEN]
    X=np.stack([np.stack([vec(Rs[g],q,caso,prof,PF)[med] for q in t]) for g in LEN]); O=np.stack([vec(Rs['orig'],q,caso,prof,PF)[med] for q in t]) if Rs['orig'] else None
    com=~np.isnan(X).any(0); X=np.where(com[None],X,np.nan); return X,O,com
def D_(X,idx):
    """Diagonal menos fuera de la diagonal, equilibrada."""
    A=np.nanmean(X[:,:,idx],2); n=len(A); return np.mean([A[g,g]-(A[:,g].sum()-A[g,g])/(n-1) for g in range(n)]),A
def boot(fn,B=20000,s=1):
    r=np.random.default_rng(s); v=np.array([fn(r.integers(0,N,N)) for _ in range(B)]); return np.nanpercentile(v,[2.5,97.5],axis=0)
def rapido(X,B=20000,s=1):
    """Remuestreo de conceptos con pesos (mismo resultado que repetir filas, mucho más rápido)."""
    r=np.random.default_rng(s); W=r.multinomial(N,np.ones(N)/N,size=B).astype(float); Z=np.nan_to_num(X); H=(~np.isnan(X)).astype(float); S=np.einsum('bi,mgi->bmg',W,Z)/np.maximum(np.einsum('bi,mgi->bmg',W,H),1e-9); n=X.shape[0]; di=np.stack([S[:,g,g] for g in range(n)],1); fu=(S.sum(1)-di)/(n-1); return S,(di-fu).mean(1)
def cuenta(f,caso='en',prof=0,med=0):
    X,O,com=tabla(f,caso,prof,med); q=[g for g in range(4) if com[g].sum()>=15]; X=X[np.ix_(q,q)]; d,A=D_(X,np.arange(N)); _,b=rapido(X); return dict(D=d,ic=np.percentile(b,[2.5,97.5]),A=A,n=com[q].sum(1),len=[LEN[g] for g in q],X=X,O=None if O is None else O[q])
def main(fs):
    for f in fs:
        print(f'\n===== {FAM[f][0]}'); PF=json.load(open(f'{D}datos/primeras_{FAM[f][1]}.json')); Rs={g:lee(f,g) for g in ['orig']+LEN}
        print('G0 aciertos (%), filas = qué ha leído, columnas = en qué escribe',LEN); AC={g:[100*vec(R,f'fr>{l}','en',0,PF)[2].mean() for l in LEN] for g,R in Rs.items() if R}
        for g in AC: print(f'   {NOM[g]:9}',' '.join('%5.0f'%x for x in AC[g]))
        for nom,med,e in (('G1 AGUANTE',0,100),('G2 VENTAJA',1,1)):
            for prof in (0,1):
                r=cuenta(f,'en',prof,med); c=cuenta(f,'azar',prof,med); print(f"{nom} soltando al {(85,95)[prof]} %: D = {e*r['D']:.2f} [{e*r['ic'][0]:.2f}; {e*r['ic'][1]:.2f}] conceptos {dict(zip(r['len'],r['n'].tolist()))} | control, palabra de otro concepto: D = {e*c['D']:.2f} [{e*c['ic'][0]:.2f}; {e*c['ic'][1]:.2f}]")
                for i,g in enumerate(r['len']): print(f'   leyó {NOM[g]:9}',' '.join(('[%6.2f]' if i==j else ' %6.2f ')%(e*r['A'][i,j]) for j in range(len(r['len']))))
                if r['O'] is not None:
                    z=~np.isnan(r['X'][0]); O=np.where(z,r['O'],np.nan); print('   original      ',' '.join(' %6.2f '%(e*np.nanmean(O[j])) for j in range(len(r['len']))),'(solo los conceptos que ella también empieza bien)')
                    Y=r['X']-O[None]; S,_=rapido(Y); n=len(r['len']); di=S[:,range(n),range(n)].mean(1); fu=(S.sum((1,2))-S[:,range(n),range(n)].sum(1))/(n*(n-1)); A=np.nanmean(Y,2); print('   frente a la original: en su lengua %+.2f [%.2f; %.2f] · en las otras tres %+.2f [%.2f; %.2f]'%(e*np.trace(A)/n,*(e*np.percentile(di,[2.5,97.5])),e*(A.sum()-np.trace(A))/(n*(n-1)),*(e*np.percentile(fu,[2.5,97.5]))))
        print('G4 inglés por dentro, máximo entre capas (%)'); 
        for g,R in Rs.items():
            if R: print(f'   {NOM[g]:9}',' '.join('%5.1f'%(100*max(R[f"lee|fr>{l}"][k][R[f"hay|fr>{l}"][:,4],4].mean() for k in range(1,int(R["capas"])+1))) for l in LEN))
if __name__=='__main__': main(sys.argv[1:] or ['llama','qwen'])
