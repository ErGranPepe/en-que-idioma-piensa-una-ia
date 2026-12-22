"""¿Aguanta ALIA porque su vocabulario tiene la palabra española entera y Llama la escribe a trozos? Se repite la cuenta solo con las palabras que cada modelo escribe con una sola ficha."""
import sys; sys.path.insert(0,'../codigo')
from resumen import *; import experimento as E
from transformers import AutoTokenizer
def ficha(n,ruta):
    tk=AutoTokenizer.from_pretrained(ruta); return tk
def datos(n,ruta):
    tk=ficha(n,ruta)
    if n=='llama70':
        Z=dict(np.load(f'{D}resultados/doble_llama70.npz',allow_pickle=True)); base=Z['base']; PF=json.load(open(D+'datos/primeras_llama8.json'))['cruc_es']; ok=np.array([base[i] in PF[i] for i in range(len(C))]); cas=[str(x) for x in Z['casos']]; kb=max(int(x) for x in Z['suelta']); V={}
        for x,l in enumerate(cas): m=(Z['x']==x)&(Z['capa']==kb); v=np.full(len(C),np.nan); v[Z['de'][m]]=Z['igual'][m]; v[~(ok&Z['hay'][x])]=np.nan; V[l]=v
        ctr=np.nanmean(np.stack([V[l] for l in ('fr','de','pt')]),0)
    else:
        R=lee(n); base=R['top|cruc_es'][-1][:,0]; PF=primeras(R,'cruc_es'); ok=R['acierto|cruc_es']|np.array([base[i] in PF[i] for i in range(len(C))]); c=R['cir|cruc_es']; top=R['cirtop|cruc_es']; idb=[str(x) for x in R['bor_idiomas|cruc_es']]; kb=max(int(x) for x in R['puntos']); V={}
        for x,l in enumerate(idb): m=(c[:,0]==1)&(c[:,1]==x)&(c[:,2]==kb); v=np.full(len(C),np.nan); v[c[m,3]]=top[m]==base[c[m,3]]; v[~(ok&(R['rango|cruc_es'][x]>0))]=np.nan; V[l]=v
        ctr=np.nanmean(np.stack([V[l] for l in ('fr','de','pt','it')]),0)
    txt=[tk.decode([int(t)]).strip().lower() for t in base]; ent=np.array([t in [w.lower() for w in c['es'].split(';')] for t,c in zip(txt,C)]); return ctr-V['en'],ent,ok
if __name__=='__main__':
    T={n:datos(n,r) for n,r in (('llama8','../tokenizadores/llama'),('llama70','../tokenizadores/llama'),('qwen8','../tokenizadores/qwen8'),('mistral8','../tokenizadores/istral8'),('s7','../tokenizadores/salamandra'),('alia40','../tokenizadores/salamandra'))}
    for n,(d,e,ok) in T.items(): print(f'{n}: palabra entera en una ficha {int((e&ok).sum())} de {int(ok.sum())} | se pierde de más: enteras {f(ic(np.where(e,d,np.nan)))} · a trozos {f(ic(np.where(~e,d,np.nan)))}')
    json.dump({n:dict(enteras=int((e&ok).sum()),total=int(ok.sum()),entera=[round(float(x),3) for x in ic(np.where(e,d,np.nan))],trozos=[round(float(x),3) for x in ic(np.where(~e,d,np.nan))]) for n,(d,e,ok) in T.items()},open(D+'datos/fichas_control.json','w'))
    a,b=T['llama70'],T['alia40']; z=a[1]&b[1]; print('mismas palabras, enteras en los dos:',f(ic(np.where(z,a[0],np.nan))),'Llama 70B |',f(ic(np.where(z,b[0],np.nan))),'ALIA | diferencia',f(ic(np.where(z,a[0]-b[0],np.nan))))
