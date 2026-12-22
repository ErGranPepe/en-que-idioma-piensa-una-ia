"""¿El efecto de borrar el inglés se debe solo a que la palabra inglesa apunta casi al mismo sitio que la española?
Mide cuánto de la dirección de la RESPUESTA se lleva por delante cada borrado y compara con el mismo solape en otros idiomas."""
import sys,os,json,struct,numpy as np,requests,torch; from concurrent.futures import ThreadPoolExecutor
os.environ['HILOS']='1'; sys.path.insert(0,'../codigo'); torch.set_grad_enabled(False)
from resumen import *; import experimento as E; from transformers import AutoTokenizer
HF='https://huggingface.co'; SES=requests.Session()
def trozo(u,a,b): 
    import time
    for k in range(9):
        try:
            r=SES.get(u,headers={'Range':f'bytes={a}-{b-1}'},timeout=90)
            if r.status_code==206 and len(r.content)==b-a: return r.content
        except requests.RequestException: pass
        time.sleep(1.5*(k+1))
    raise RuntimeError(u)
def matriz(repo,commit,nombres):
    """Trae solo un tensor de los pesos publicados."""
    base=f'{HF}/{repo}/resolve/{commit}/'; r=SES.get(base+'model.safetensors.index.json',timeout=60); mapa=r.json()['weight_map'] if r.ok else None; o={}
    for n in nombres:
        alt=[n]+(['model.embed_tokens.weight'] if n=='lm_head.weight' else [])
        alt+=[x.replace('model.','language_model.model.',1) if x.startswith('model.') else 'language_model.'+x for x in alt]+[x.replace('model.','model.language_model.',1) for x in alt if x.startswith('model.')]
        for nn in alt:
            f=mapa.get(nn) if mapa else 'model.safetensors'
            if not f: continue
            h=struct.unpack('<Q',trozo(base+f,0,8))[0]; cab=json.loads(trozo(base+f,8,8+h))
            if nn in cab: break
        c=cab[nn]; a,b=[8+h+x for x in c['data_offsets']]; buf=np.empty(b-a,'u1')
        def uno(s): buf[s-a:min(s+(32<<20),b)-a]=np.frombuffer(trozo(base+f,s,min(s+(32<<20),b)),'u1')
        with ThreadPoolExecutor(8) as ex: list(ex.map(uno,range(a,b,32<<20)))
        t=torch.from_numpy(buf).view({'BF16':torch.bfloat16,'F16':torch.float16,'F32':torch.float32}[c['dtype']]).reshape(c['shape']); o[n]=t
    return o
def main(n,ruta):
    R=lee(n); repo,com=str(R['repo']),str(R['commit']); W=matriz(repo,com,['lm_head.weight','model.norm.weight']); U,nf=W['lm_head.weight'],W['model.norm.weight'].float(); med=torch.stack([U[a:a+8192].float().sum(0) for a in range(0,len(U),8192)]).sum(0)/len(U)
    tk=AutoTokenizer.from_pretrained(ruta,**(dict(fix_mistral_regex=True) if 'istral' in ruta else {})); Fi=E.Fichas(tk,min(len(U),len(tk))); S=[[Fi.empiezan(c[l],l) for l in IDI] for c in C]
    g='cruc_es'; idb=[str(x) for x in R[f'bor_idiomas|{g}']][:10]; L=int(R['capas']); pts=[int(x) for x in R['puntos']]; kk=min(pts,key=lambda x:abs(x-.85*L)); c,q,top,cp=R[f'cir|{g}'],R[f'cirR|{g}'],R[f'cirtop|{g}'],R[f'cirP|{g}']; base=R[f'top|{g}'][-1][:,0]; pf=primeras(R,g)
    ac=R[f'acierto|{g}']|np.array([base[i] in set(pf[i]) for i in range(len(C))]); N=len(C); So=np.full((len(idb),N),np.nan); Ok=np.full((len(idb),N),np.nan); otra=R['otra']; Rg=np.zeros((len(idb),N))
    for i in range(N):
        v=(U[int(base[i])].float()-med)*nf; v/=v.norm()
        for x,l in enumerate(idb):
            k,qq=(int(otra[i]),'en') if l=='azar' else (i,l); fs=[t for t in Fi.borrables(C[k][qq],qq) if qq=='es' or t not in S[i][0]]
            if not fs or not ac[i]: continue
            u,s,vt=torch.linalg.svd((U[fs].float()-med)*nf,full_matrices=False); r=int((s>1e-3*s[0]).sum()); So[x,i]=float((vt[:r]@v).pow(2).sum()); Rg[x,i]=r
    for x in range(len(idb)):
        m=(c[:,0]==1)&(c[:,1]==x)&(c[:,2]==kk); v=np.array([t==base[d] or t in set(pf[d]) for t,d in zip(top[m],c[m,3])])|q[m,0].astype(bool); Ok[x,c[m,3]]=v
    Ok[np.isnan(So)]=np.nan; e=idb.index('en'); K=[idb.index(l) for l in('fr','de','pt','it','ca','gl','eu')]
    print(f'\n== {n}: {int(ac.sum())} conceptos que acierta. Parte de la dirección de la respuesta que se lleva cada borrado (y dimensiones):',' '.join(f'{l} {100*np.nanmean(So[x]):.1f}% ({np.nanmean(np.where(Rg[x]>0,Rg[x],np.nan)):.1f})' for x,l in enumerate(idb)))
    print('   conserva:',' '.join(f'{l} {100*np.nanmean(Ok[x]):.0f}' for x,l in enumerate(idb)))
    # emparejado: mismo concepto, control que se lleva TANTO O MÁS de la respuesta que el inglés
    d=[]; 
    for i in range(N):
        w=[Ok[x,i] for x in K if So[x,i]>=So[e,i]] if not np.isnan(So[e,i]) else []
        d.append(np.mean(w)-Ok[e,i] if w else np.nan)
    print('   mismos conceptos, solo controles que se llevan tanto o más de la respuesta que el inglés: el inglés hace perder de más',f(ic(d)))
    # regresión: conserva ~ solape + es_inglés, remuestreando conceptos
    X=[(So[x,i],x==e,Ok[x,i],i) for x in [e]+K for i in range(N) if not np.isnan(Ok[x,i])]; X=np.array(X,float); rg=np.random.default_rng(1); ids=np.unique(X[:,3]); por={i:np.where(X[:,3]==i)[0] for i in ids}
    def aj(Z): A=np.stack([np.ones(len(Z)),Z[:,0],Z[:,1]],1); return np.linalg.lstsq(A,Z[:,2],rcond=None)[0]
    b=aj(X); B=np.array([aj(X[np.concatenate([por[i] for i in rg.choice(ids,len(ids))])]) for _ in range(2000)]); lo,hi=np.percentile(B,[2.5,97.5],0)
    print('   regresión: efecto propio del inglés %.1f puntos [%.1f; %.1f]; por cada 10 %% de solape %.1f [%.1f; %.1f]'%(100*b[2],100*lo[2],100*hi[2],10*b[1],10*lo[1],10*hi[1]))
    np.savez(f'{D}resultados/solape_{n}.npz',So=So,Ok=Ok,Rg=Rg,idb=idb)
if __name__=='__main__': main(*sys.argv[1:3])
