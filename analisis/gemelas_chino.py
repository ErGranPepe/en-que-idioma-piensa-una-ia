"""Estudio 2, sin predicción: en la familia Qwen, cuánto chino y cuánto inglés se lee por dentro en cada copia frente a la original."""
import numpy as np, json
from gemelas import *
f='qwen'; Rs={g:lee(f,g) for g in ['orig']+LEN}; PF=json.load(open(f'{D}datos/primeras_{FAM[f][1]}.json')); Lc=int(Rs['orig']['capas']); r=np.random.default_rng(3)
W=np.concatenate([np.ones((1,N)),r.multinomial(N,np.ones(N)/N,size=4000)]).astype(float)
def pico(M,h=None):
    """M[capa,concepto] → máximo entre capas de la media, para cada remuestreo"""
    h=np.ones(N) if h is None else h.astype(float); return (W@(M*h).T/(W@h)[:,None])[:,1:].max(1)
R={}
for nom,saca in (('chino',lambda R,l:(R[f'zh|fr>{l}'],None)),('inglés',lambda R,l:(R[f'lee|fr>{l}'][:,:,4],R[f'hay|fr>{l}'][:,4]))):
    X={g:np.stack([pico(*saca(Rs[g],l)) for l in LEN],1) for g in Rs}; R[nom]=X
    print(nom,'por dentro (máximo entre capas, %)')
    for g in Rs: print(f'  {NOM[g]:9}',' '.join('%5.1f'%(100*X[g][0,j]) for j in range(4)))
    dif=np.stack([X[g]-X['orig'] for g in LEN],1); 
    print('  copias − original: media de las 16 casillas %+.1f [%+.1f; %+.1f]'%(100*dif[0].mean(),*np.percentile(100*dif[1:].mean((1,2)),[2.5,97.5])),'| casillas que suben',int((dif[0]>0).sum()),'de 16')
    n=4; di=dif[:,range(n),range(n)].mean(1); fu=(dif.sum((1,2))-di*n)/(n*(n-1)); print('  en la lengua que han leído %+.1f [%+.1f; %+.1f] · en las otras %+.1f [%+.1f; %+.1f]'%(100*di[0],*np.percentile(100*di[1:],[2.5,97.5]),100*fu[0],*np.percentile(100*fu[1:],[2.5,97.5])))
z={g:np.stack([Rs[g][f'zh|fr>{l}'].mean(1) for l in LEN]).mean(0) for g in Rs}; e={g:np.stack([Rs[g][f'lee|fr>{l}'][:,Rs[g][f'hay|fr>{l}'][:,4],4].mean(1) for l in LEN]).mean(0) for g in Rs}
print('por capas, media de las cuatro lenguas (chino / inglés)'); 
for k in range(18,Lc+1): print('  %2d'%k,' | '.join(f'{NOM[g][:5]:5} {100*z[g][k]:4.0f}/{100*e[g][k]:3.0f}' for g in Rs))
print('Al borrar la palabra: ventaja que pierden (conceptos que las dos empiezan bien, media de las 16 casillas), original → copias')
for caso in ('zh','en'):
    d=np.full((4,4,N),np.nan); a=np.full((4,4,N),np.nan)
    for i,g in enumerate(LEN):
        for j,l in enumerate(LEN):
            v0=vec(Rs['orig'],f'fr>{l}',caso,0,PF)[1]; v1=vec(Rs[g],f'fr>{l}',caso,0,PF)[1]; d[i,j]=v1-v0; a[i,j]=np.where(np.isnan(v1-v0),np.nan,v0)
    Z=np.nan_to_num(d); H=(~np.isnan(d)).astype(float); S=np.einsum('bi,mgi->bmg',W,Z)/np.maximum(np.einsum('bi,mgi->bmg',W,H),1e-9); m=S.mean((1,2)); print(f'  {caso}: original {np.nanmean(a,2).mean():.2f}; cambio {m[0]:+.2f} [{np.percentile(m[1:],2.5):+.2f}; {np.percentile(m[1:],97.5):+.2f}]')
