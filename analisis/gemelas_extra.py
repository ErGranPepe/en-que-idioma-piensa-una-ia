"""Estudio 2, gemelas: lo que el plan dejaba sin predicción. uso: python3 gemelas_extra.py [familia …]"""
import sys; from gemelas import *; import warnings; warnings.filterwarnings('ignore')
def ic(v,B=20000,s=1):
    v=np.asarray(v,float); v=v[~np.isnan(v)]; 
    if len(v)<5: return (np.nan,)*3+(len(v),)
    r=np.random.default_rng(s); m=np.concatenate([v[r.integers(0,len(v),(1000,len(v)))].mean(1) for _ in range(B//1000)]); return (v.mean(),*np.percentile(m,[2.5,97.5]),len(v))
F=lambda t,e=100:'%+.*f [%+.*f; %+.*f] n=%d'%(0 if e==100 else 2,e*t[0],0 if e==100 else 2,e*t[1],0 if e==100 else 2,e*t[2],t[3])
def main(fs):
    for f in fs:
        PF=json.load(open(f'{D}datos/primeras_{FAM[f][1]}.json')); Rs={g:lee(f,g) for g in ['orig']+LEN}; print(f'\n===== {FAM[f][0]}')
        print('Cada gemela frente a la original, de dos en dos (conceptos que las dos empiezan bien)')
        for g in LEN:
            for l in LEN+(['cruc'] if g in('es','eu') else []):
                t='cruc_es' if l=='cruc' else f'fr>{l}'; a0,v0,_=vec(Rs['orig'],t,'en',0,PF); a1,v1,_=vec(Rs[g],t,'en',0,PF); z=~np.isnan(a0)&~np.isnan(a1); m0=lg(Rs['orig'][f'pbase|{t}'].astype(float)); m1=lg(Rs[g][f'pbase|{t}'].astype(float))
                print(f"  leyó {NOM[g]:8} escribe {l:4}{'<<' if l==g else '  '} aguanta {100*a0[z].mean():3.0f} -> {100*a1[z].mean():3.0f} ({F(ic(np.where(z,a1-a0,np.nan)))}) | ventaja que pierde {v0[z].mean():.2f} -> {v1[z].mean():.2f} ({F(ic(np.where(z,v1-v0,np.nan)),1)}) | ventaja de partida {m0[z].mean():.2f} -> {m1[z].mean():.2f}")
        print('Regresión: aguanta ~ ventaja de partida + ventaja que pierde. ¿Queda algo para la diagonal?')
        fil=[]
        for i,g in enumerate(LEN):
            for j,l in enumerate(LEN):
                a,v,_=vec(Rs[g],f'fr>{l}','en',0,PF); m=lg(Rs[g][f'pbase|fr>{l}'].astype(float))
                for c in np.flatnonzero(~np.isnan(a)): fil.append((a[c],v[c],m[c],i,j,c,float(i==j)))
        Z=np.array(fil); gem=np.eye(4)[Z[:,3].astype(int)]; len_=np.eye(4)[Z[:,4].astype(int)][:,1:]
        def mco(y,X,con):
            b=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@b; XX=np.linalg.pinv(X.T@X); M=np.zeros((X.shape[1],)*2)
            for c in np.unique(con): m=con==c; s=X[m].T@e[m]; M+=np.outer(s,s)
            V=XX@M@XX; return b,np.sqrt(np.diag(V))
        for nom,y,ex in (('aguanta, sin tener en cuenta la seguridad',Z[:,0],[]),('aguanta, a igual ventaja de partida',Z[:,0],[Z[:,2],Z[:,2]**2]),('ventaja de partida',Z[:,2],[]),('ventaja que pierde',Z[:,1],[]),('ventaja que pierde, a igual ventaja de partida',Z[:,1],[Z[:,2],Z[:,2]**2])):
            X=np.column_stack([Z[:,6],gem,len_]+ex); b,s=mco(y,X,Z[:,5]); print(f'  {nom:48} diagonal {b[0]:+.3f} [{b[0]-1.96*s[0]:+.3f}; {b[0]+1.96*s[0]:+.3f}]  (observaciones {len(y)})')
        if 'zh' in [str(x) for x in Rs['orig']['casos|fr>eu']]:
            print('Chino por dentro, máximo entre capas (%), y cuántas aguantan sin la palabra china')
            for g in ['orig']+LEN:
                R=Rs[g]; print(f'  {NOM[g]:9}',' '.join('%5.1f'%(100*R[f"zh|fr>{l}"].mean(1).max()) for l in LEN),' | aguantan',' '.join('%4.0f'%(100*np.nanmean(vec(R,f'fr>{l}','zh',0,PF)[0])) for l in LEN),' | otra palabra china',' '.join('%4.0f'%(100*np.nanmean(vec(R,f'fr>{l}','azh',0,PF)[0])) for l in LEN),' | ventaja que pierden',' '.join('%5.2f'%np.nanmean(vec(R,f'fr>{l}','zh',0,PF)[1]) for l in LEN))
        print('Se le escapa su lengua: respuestas que empiezan por la palabra de la lengua que leyó cuando se le pide otra')
        for g in LEN:
            fila=[]
            for l in LEN:
                if l==g: continue
                n={}
                for q in ('orig',g):
                    b=Rs[q][f'base|fr>{l}']; n[q]=sum(int(b[i]) in PF[f'fr>{g}'][i] and int(b[i]) not in PF[f'fr>{l}'][i] for i in range(N))
                fila.append(f"en {l}: {n['orig']} -> {n[g]}")
            print(f'  leyó {NOM[g]:8}',' · '.join(fila),f'(de {N}; original -> gemela)')
if __name__=='__main__': main(sys.argv[1:] or ['llama','qwen'])
