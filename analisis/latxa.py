"""Latxa frente a Llama 3.1 8B: el mismo modelo antes y después de leer 4.200 millones de fichas en euskera. Predicciones en PLAN-latxa.md.

Conserva: de los conceptos que empiezan bien los dos modelos, en cuántos la respuesta empieza igual después de borrar la palabra inglesa.
Se borra desde la entrada hasta la capa 27 de 32, que es la profundidad del plan (85 %)."""
from resumen import *
F=lambda t:f(tuple(t))
LENG=(('fr>eu','Euskera'),('cruc_es','Español'),('fr>ca','Catalán'),('fr>gl','Gallego'))
def vec(n,g,k,l='en'):
    R=lee(n); base=R[f'top|{g}'][-1][:,0]; p0=R[f'pro|{g}'][-1][:,0].astype(float); PF=primeras(R,g); ok=R[f'acierto|{g}']|np.array([base[i] in PF[i] for i in range(len(C))])
    c=R[f'cir|{g}']; x=[str(q) for q in R[f'bor_idiomas|{g}']].index(l); m=(c[:,0]==(1 if k else 0))&(c[:,1]==x)&((c[:,2]==k) if k else True); v=np.full(len(C),np.nan); v[c[m,3]]=R[f'cirtop|{g}'][m]==base[c[m,3]]; v[~(ok&(R[f'rango|{g}'][x]>0))]=np.nan
    L=int(R['capas']); P=R[f'P|{g}'].astype(float); h=R[f'hay|{g}']; return v,ok,p0,100*max(P[q,h[:,en],en].mean() for q in range(1,L+1))
def compara(ver=False):
    o={}
    for g,nom in LENG:
        (a,oa,pa,ia),(b,ob,pb,ib)=[vec(n,g,27) for n in ('llama8','latxa8')]; z=oa&ob&~np.isnan(a)&~np.isnan(b); s=z&(pa>.5)&(pb>.5); w=lambda v,q:[round(float(x),3) for x in ic(np.where(q,v,np.nan))]
        o[g]=dict(nombre=nom,acierta=[w(oa.astype(float),oa|True),w(ob.astype(float),ob|True)],a=w(a,z),b=w(b,z),resta=w(b-a,z),seguros=dict(a=w(a,s),b=w(b,s),resta=w(b-a,s)),ingles=[round(ia,2),round(ib,2)])
        if ver: print(f"{nom:8} acierta {oa.mean():.0%} -> {ob.mean():.0%} · sin la inglesa conserva {F(o[g]['a'])} -> {F(o[g]['b'])} · diferencia {F(o[g]['resta'])} · las dos seguras {F(o[g]['seguros']['resta'])} · inglés leído {ia:.0f} -> {ib:.0f}")
    (a,oa,*_),(b,ob,*_)=[vec(n,'cruc_es',30) for n in ('llama8','latxa8')]; o['L3']=[round(float(x),3) for x in ic(np.where(oa&ob,b-a,np.nan))]
    if ver: e=o['fr>eu']; print(f"L1 acierta más en euskera: {e['acierta'][1][0]>e['acierta'][0][0]} | L2 depende menos del inglés en euskera: {e['resta'][1]>0} | L3 en español cambia menos de 10 puntos: {abs(o['L3'][0])<10} ({F(o['L3'])})")
    return o
if __name__=='__main__': compara(True)
