"""De los resultados (salida/*.npz) a los datos que enseña la página. Aquí se calculan también todos los porcentajes e intervalos.

Medida principal del borrado: de los conceptos cuya palabra completa acierta el modelo, en cuántos sigue empezando igual la respuesta.
Se borra desde la entrada hasta el 95 % de las capas: en ALIA y en Salamandra 2B el inglés tiene su máximo después del 85 % que fijaba el plan.
Medida del plan (3 letras o más, hasta el 85 %) aparte, en `plan`, para juzgar las predicciones tal como se escribieron."""
import numpy as np, csv, json, os, sys, warnings; warnings.filterwarnings('ignore')
from wordfreq import zipf_frequency as Z
D='../'; IDI=['es','ca','gl','eu','en','fr','pt','it','de']; EN=4; CTL=('fr','de','pt','it')
C=list(csv.DictReader(open(D+'datos/conceptos.tsv',encoding='utf-8'),delimiter='\t')); con=[c['en'] for c in C]; N=len(C)
MOD=[('llama8','Llama 3.1','8B','Meta','EE. UU.'),('qwen8','Qwen3','8B','Alibaba','China'),('mistral8','Ministral 3','8B','Mistral','Francia'),
     ('latxa8','Latxa','8B','HiTZ','UPV/EHU'),('s2','Salamandra','2B','BSC','España'),('s7','Salamandra','7B','BSC','España'),('alia40','ALIA','40B','BSC','España')]
ZHO={r['en']:r['zh'].split(';')[0] for r in csv.DictReader(open(D+'datos/chino.tsv',encoding='utf-8'),delimiter='\t')}
VIS=['dog','cat','moon','cheese','key','money','snow','bread','butterfly','rain','king','heart','window','wedding','thief','book','beach','honey','mirror','war']
def ic(v,B=10000,s=1):
    v=np.asarray(v,float); v=v[~np.isnan(v)]
    if len(v)==0: return None
    r=np.random.default_rng(s); m=np.concatenate([v[r.integers(0,len(v),(500,len(v)))].mean(1) for _ in range(B//500)])
    return [round(100*float(x),3) for x in (v.mean(),*np.percentile(m,[2.5,97.5]))]+[len(v)]      # sin redondear del todo: redondea quien lo enseña, una sola vez
cjk=lambda s:any(0x3040<=ord(ch)<=0x30ff or 0x4e00<=ord(ch)<=0x9fff or 0xac00<=ord(ch)<=0xd7af for ch in s)
def clase(t,i,obj):                                   # de qué idioma es la ficha que lee la lente (solo para colorear)
    s=t.strip(); q=s.lower()
    if not q: return ''
    if cjk(s): return 'zh'
    def pre(l): return any(w.lower().startswith(q) or q in (w.lower()+'s',w.lower()+'es') for w in C[i][l].split(';')) and len(q)>=min(3,min(len(w) for w in C[i][l].split(';')))
    if pre(obj): return obj
    if pre('en'): return 'en'
    for l in IDI:
        if pre(l): return 'xx' if l not in ('es',) else 'es'
    if len(q)<3 or not q.isalpha() or not t.startswith(' '): return ''
    z={l:Z(q,l) for l in ('en','es','fr','de','pt','it','ca')}; m=max(z,key=z.get)
    if z[m]<3.2: return ''
    resto=max(v for l,v in z.items() if l!=m)
    if m=='en' and z['en']-resto>=.7: return 'en'
    if m=='es' and z['es']-resto>=.6: return 'es'
    return 'xx' if z[m]>=3.6 and z['en']<z[m]-.5 else ''
def limpia(t):
    s=t.strip(); return '' if not s else (s if len(s)<=14 and all(ch.isalpha() or ch in "'-·" for ch in s) and (ord(max(s))<0x250 or cjk(s)) else '·')
def lee(t,i,fin='',ok=False):
    """Texto y color de una lectura. Los trozos de palabra llevan puntos suspensivos; el trozo con el que empieza la respuesta correcta se marca como español."""
    s=limpia(t); q=s.lower(); ws=[w.lower() for w in C[i]['es'].split(';')]
    if s in ('','·'): return s,''
    cl=clase(t,i,'es')
    if not cl and ok and q==fin.strip().lower() and any(w.startswith(q) for w in ws): cl='es'
    ent=lambda l:any(q in (w.lower(),w.lower()+'s',w.lower()+'es') for w in C[i][l].split(';'))
    trozo=not cjk(s) and q.isalpha() and ((cl=='es' and not ent('es') and any(w.startswith(q) for w in ws)) or (not cl and max(Z(q,l) for l in ('en','es','fr','de','pt','it','ca'))<2.6 and s[1:]==s[1:].lower() and len(q)>=3 and t.startswith(' ')))
    return (s+'…' if trozo else s),cl
def modelo(id_,nom,tam,casa,pais):
    f=f'{D}resultados/{id_}.npz'
    if not os.path.exists(f): return None
    R=dict(np.load(f,allow_pickle=True))
    if 'cir|fr>eu' not in R: return None
    L=int(R['capas']); txt=R['txt']; o=dict(id=id_,nombre=nom,tam=tam,casa=casa,pais=pais,capas=L,ancho=int(R['ancho']),version=str(R['commit'])[:10],repo=str(R['repo']))
    fd=f'{D}resultados/doble_{id_}.npz'; Dd=dict(np.load(fd,allow_pickle=True)) if os.path.exists(fd) else None; fp=f'{D}datos/primeras_{id_}.json'; PF=json.load(open(fp)) if os.path.exists(fp) else None
    o['aciertos']={}; o['curva']={}; o['pico']={}; o['borrar']={}; o['plan']={}; o['tras']={}
    k85=int(round(.85*L)); pts=[int(x) for x in R['puntos']]; k85=min(pts,key=lambda x:abs(x-k85)); o['capa85']=k85; o['capa95']=max(pts); o['puntos']=pts
    for g in ('cruc_es','cruc_en','fr>es','fr>ca','fr>gl','fr>eu'):
        P=R[f'P|{g}'].astype(float); h=R[f'hay|{g}']; plan=R[f'acierto|{g}']; T=g[-2:]; base=R[f'top|{g}'][-1][:,0]
        prim=plan|(np.array([base[i] in PF[g][i] for i in range(N)]) if PF else False); ent=Dd[f'entera|{g}'] if Dd and f'entera|{g}' in Dd else None; ac=prim if ent is None else ent
        o['aciertos'][g]=dict(plan=ic(plan),primera=ic(prim),entera=ic(ent) if ent is not None else None)
        cur={l:[round(100*float(P[k,h[:,x],x].mean()),2) for k in range(1,L+1)] for x,l in enumerate(IDI)}; o['curva'][g]=cur
        tp,pr=R[f'top|{g}'],R[f'pro|{g}']; zh=np.array([cjk(str(t)) for t in txt]); cur['zh']=[round(100*float((pr[k]*zh[tp[k]]).sum(-1).mean()),2) for k in range(1,L+1)]     # al menos esto: solo se miran las 8 fichas más probables
        o['pico'][g]={l:(lambda j:[ic(P[j+1,h[:,x],x]),j+1])(int(np.argmax(cur[l]))) for x,l in enumerate(IDI)}; o['pico'][g]['zh']=[max(cur['zh']),int(np.argmax(cur['zh']))+1]
        if T!='en': k=int(np.argmax(cur['en'])); o['pico'][g]['en_su_capa']={l:cur[l][k] for l in IDI}
        if f'cir|{g}' in R:
            c=R[f'cir|{g}']; q=R[f'cirR|{g}'][:,0]; ct=R[f'cirtop|{g}']; idb=[str(x) for x in R[f'bor_idiomas|{g}']]
            for clave,okv,acv in (('borrar',ct==base[c[:,3]],ac),('plan',q,plan)):
                B={}; vec={}; todos={}; kb=max(pts) if clave=='borrar' and g=='cruc_es' else k85
                for x,l in enumerate(idb):
                    ok=acv&(R[f'rango|{g}'][x]>0); r={}
                    for kk in pts+[None]:
                        m=(c[:,0]==(1 if kk is not None else 0))&(c[:,1]==x)&((c[:,2]==kk) if kk is not None else True)
                        if not m.any(): continue
                        v=np.full(N,np.nan); v[c[m,3]]=okv[m]; v[~ok]=np.nan; r[str(kk) if kk else 'fin']=ic(v)
                        todos.setdefault(kk,{})[l]=v
                        if kk==kb: vec[l]=v
                    B[l]=r
                E={}
                if g=='cruc_es':       # diferencias emparejadas: los mismos conceptos en las dos condiciones
                    ctr=np.nanmean(np.stack([vec[l] for l in CTL]),0); E=dict(en=ic(ctr-vec['en']),en_azar=ic(vec['azar']-vec['en']),en_es=ic(vec['en']-vec['es']),todo_en=ic((vec['todo_fr']+vec['todo_de'])/2-vec['todo_en'])); E['fr']=ic(np.nanmean(np.stack([vec[l] for l in CTL if l!='fr']),0)-vec['fr']); media=lambda V:np.nanmean(np.stack([V[l] for l in CTL]),0); B['control']={str(kk) if kk else 'fin':ic(media(V)) for kk,V in todos.items()}; E['porpunto']={str(kk) if kk else 'fin':ic(media(V)-V['en']) for kk,V in todos.items()}
                else: E=dict(es=ic(vec['en']-vec['es']),fr=ic(vec['fr']-vec['en']))
                o[clave][g]=B; o[clave].setdefault('extra',{})[g]=E
                if clave=='borrar' and g=='cruc_es': o['_v']=dict(en=vec['en'],ctr=ctr,p0=R[f'pro|{g}'][-1][:,0].astype(float),prim=prim,vec=vec)
    # trasplantes: la capa se elige con la mitad de los conceptos y se mide en la otra
    c=R['cir|cruc_es']; q=R['cirR|cruc_es']; ct=R['cirtop|cruc_es']; par=R['pareja']; fu=[str(x) for x in R['fuentes']]; mitad=np.random.default_rng(3).permutation(N)%2
    for t,nm in ((2,'entero'),(3,'concepto')):
        for x,f in enumerate(fu):
            for medida in ('plan','primera'):
                if medida=='primera' and not PF: continue
                a0,af=R['acierto|cruc_es'],R[f'acierto|{f}']
                if medida=='primera':
                    b0=R['top|cruc_es'][-1][:,0]; bf=R[f'top|{f}'][-1][:,0]; a0=a0|np.array([b0[i] in PF['cruc_es'][i] for i in range(N)]); af=af|np.array([bf[i] in PF[f][i] for i in range(N)])
                    dist=np.array([not(set(PF['cruc_es'][i])&set(PF['cruc_es'][par[i]])) for i in range(N)]); a0=a0&dist
                ok=a0&(a0 if medida=='plan' else True)[par] if medida=='plan' else a0&a0[par]; ok=ok&af[par]; M={}
                for kk in [int(k) for k in R['capas_t']]:
                    m=(c[:,0]==t)&(c[:,1]==x)&(c[:,2]==kk)
                    if not m.any(): continue
                    B_=q[m,1].astype(float) if medida=='plan' else np.array([tk in PF['cruc_es'][par[d]] or s for tk,d,s in zip(ct[m],c[m,3],q[m,1])],float); v=np.full(N,np.nan); v[c[m,3]]=B_; v[~ok]=np.nan; M[kk]=v
                if not M or not ok.any(): continue
                w=np.full(N,np.nan); eleg=[]
                for a in (0,1): mej=max(M,key=lambda kk:np.nanmean(M[kk][mitad==a]) if (ok&(mitad==a)).any() else 0); eleg.append(mej); w[mitad!=a]=M[mej][mitad!=a]
                o['tras'].setdefault(f'{nm}|{f}',{})[medida]=dict(B_es=ic(w),capas=eleg,porcapa={str(kk):ic(M[kk]) for kk in M})
    if Dd:                                             # borrado doble: se suelta en el primer punto medido después de la capa donde más inglés se lee
        ent=Dd['entera|cruc_es']; V={}
        for f2 in (fd,f'{D}resultados/doble_{id_}_95.npz'):
            if not os.path.exists(f2): continue
            Z=dict(np.load(f2,allow_pickle=True))
            for x,cs in enumerate(str(c) for c in Z['casos']):
                for s in (int(k) for k in Z['suelta']): m=(Z['x']==x)&(Z['capa']==s); v=np.full(N,np.nan); v[Z['de'][m]]=Z['igual'][m]; v[~(ent&Z['hay'][x])]=np.nan; V.setdefault(s,{})[cs]=v
        pk=o['pico']['cruc_es']['en'][1]; s=min([k for k in V if k>pk] or [max(V)]); W=V[s]; tr=('es','en','fr','es+en','es+fr'); com=~np.isnan(np.stack([W[k] for k in tr])).any(0)
        o['doble']=dict(suelta=s,**{k:ic(np.where(com,W[k],np.nan)) for k in tr},resta=ic(np.where(com,W['es+fr']-W['es+en'],np.nan)))
    fs=f'{D}resultados/solape_{id_}.npz'
    if os.path.exists(fs): Zs=np.load(fs); o['solape']={str(l):round(100*float(np.nanmean(Zs['So'][x])),1) for x,l in enumerate(Zs['idb'])}
    # pistas del visor
    top=R['top|cruc_es']; pro=R['pro|cruc_es']; P=R['P|cruc_es']; o['pistas']={}; ac=(Dd['entera|cruc_es'] if Dd else R['acierto|cruc_es']|(np.array([top[-1][i,0] in PF['cruc_es'][i] for i in range(N)]) if PF else False))
    for w in VIS:
        i=con.index(w); fila=[]
        for k in range(1,L+1): fila.append([*lee(str(txt[top[k,i,0]]),i,str(txt[top[-1,i,0]]),bool(ac[i])),round(float(pro[k,i,0]),3)])
        o['pistas'][w]=dict(w=fila,p=[[round(float(P[k,i,EN]),4),round(float(P[k,i,0]),4)] for k in range(1,L+1)],ok=bool(ac[i]))
    fz=f'{D}resultados/doble_{id_}_zh.npz'
    if os.path.exists(fz):                            # la IA china: lo que se lee de la palabra china y qué pasa si se borra
        Z=dict(np.load(fz,allow_pickle=True)); cz=[str(x) for x in Z['casos']]; ent=Dd['entera|cruc_es'] if Dd else ac; kb=max(int(x) for x in Z['suelta']); V={}
        for x,cs in enumerate(cz): m=(Z['x']==x)&(Z['capa']==kb); v=np.full(N,np.nan); v[Z['de'][m]]=Z['igual'][m]; v[~(ent&Z['hay'][x])]=np.nan; V[cs]=v
        cu=[round(100*float(Z['lee_zh'][k].mean()),2) for k in range(1,L+1)]; j=int(np.argmax(cu)); tr=[l for l in ('zh','en','azh','azar','zh+en')]
        if 'zh_sin_en' in Z: o['_se']=[round(100*float(Z['zh_sin_en'][k].mean()),2) for k in range(1,L+1)]
        o['chino']=dict(sin_en=o.pop('_se',None),pegadas=json.load(open(D+'datos/chino_solape.json')) if os.path.exists(D+'datos/chino_solape.json') else None,curva=cu,pico=[ic(Z['lee_zh'][j+1]),j+1],suelta=kb,**{k:ic(V[k]) for k in tr+['es']},resta=ic(V['zh']-V['en']),propio=ic(V['azh']-V['zh']))
        for w in VIS:
            i=con.index(w)
            for k in range(1,L+1): o['pistas'][w]['p'][k-1].append(round(float(Z['lee_zh'][k,i]),4))
    if 'demo_top' in R:                               # trasplante con parejas elegidas: qué se lee después, capa a capa
        cp=[int(x) for x in R['demo_capas']]; o['demo']=dict(capa=int(R['demo_capa']),de={})
        for x,f in enumerate(R['demo_fuentes']):
            d={}
            for j,(a,b) in enumerate(zip(R['demo_A'],R['demo_B'])):
                ib=con.index(str(b)); fin=int(R['demo_top'][-1,x,j]); bien=(fin in PF['cruc_es'][ib]) if PF else str(txt[fin]).strip().lower() and any(w.startswith(str(txt[fin]).strip().lower()) for w in C[ib]['es'].split(';'))
                fl=[[*lee(str(txt[R['demo_top'][n,x,j]]),ib,str(txt[fin]),bool(bien)),round(float(R['demo_pro'][n,x,j]),3),round(float(R['demo_P'][n,x,j,2]),3),round(float(R['demo_P'][n,x,j,1]),3)] for n,k in enumerate(cp)]
                d[str(a)]=[str(b),fl,bool(bien)]
            o['demo']['de'][str(f)]=d
    v=R['vig|cruc_es']; vi=[str(x) for x in R['vigila']]; j=vi.index('en'); h=R['hay|cruc_es']
    lee_en=lambda c:max(round(100*float(v[k,c,h[:,EN],EN].astype(float).mean()),2) for k in range(1,L+1)); o['queda']=dict(en=lee_en(j),azar=lee_en(vi.index('azar')))      # comprobación: lo máximo que se lee de la inglesa después de borrarla, o de borrar otra
    o['sin_en']={'es':[round(100*float(v[k,j,h[:,0],0].mean()),2) if v[k,j].any() else None for k in range(1,L+1)]}
    z=h[:,0]&ac; ja=vi.index('azar'); o['llega']={'en':[round(100*float(v[k,j,z,0].astype(float).mean()),1) for k in range(1,L+1)],'azar':[round(100*float(v[k,ja,z,0].astype(float).mean()),1) for k in range(1,L+1)]}      # lo que se lee del español borrando la inglesa, u otra inglesa cualquiera, hasta el final
    return o
def grande(id_='llama70',ref='llama8',nom='Llama 3.1',tam='70B'):
    """Control de tamaño: el mismo borrado en el hermano grande de Llama. Solo cuentan los conceptos que empiezan bien los dos."""
    f=f'{D}resultados/doble_{id_}.npz'
    if not os.path.exists(f): return None
    Z=dict(np.load(f,allow_pickle=True)); PF=json.load(open(f'{D}datos/primeras_{ref}.json'))['cruc_es']; ok=np.array([Z['base'][i] in PF[i] for i in range(N)]); cas=[str(x) for x in Z['casos']]; L=int(Z['capas']); pts=[int(x) for x in Z['suelta']]; V={}
    for x,l in enumerate(cas):
        for kk in pts+[0]:
            m=(Z['x']==x)&(Z['capa']==kk); v=np.full(N,np.nan); v[Z['de'][m]]=Z['igual'][m]; v[~(ok&Z['hay'][x])]=np.nan; V[l,kk]=v
    ct=[l for l in CTL if l in cas]; B={l:{str(kk) if kk else 'fin':ic(V[l,kk]) for kk in pts+[0]} for l in cas}; med=lambda kk:np.nanmean(np.stack([V[l,kk] for l in ct]),0); B['control']={str(kk) if kk else 'fin':ic(med(kk)) for kk in pts+[0]}
    h=Z['lee_hay']; cur={l:[round(100*float(Z['lee'][k,h[:,j],j].mean()),2) for k in range(1,L+1)] for j,l in enumerate(('en','es'))}; j=int(np.argmax(cur['en'])); kb=max(pts)
    return dict(id=id_,nombre=nom,tam=tam,pais='EE. UU.',capas=L,puntos=pts,capa95=kb,acierta=ic(ok),curva=cur,pico=dict(en=[ic(Z['lee'][j+1,h[:,0],0]),j+1],es=cur['es'][j]),borrar=B,extra=ic(med(kb)-V['en',kb]),porpunto={str(kk) if kk else 'fin':ic(med(kk)-V['en',kk]) for kk in pts+[0]},version=str(Z['commit'])[:10],repo=str(Z['repo']),_v=dict(en=V['en',kb],ctr=med(kb),p0=Z['p_base'].astype(float),prim=ok))
def frente(a,b):
    """Lo que se pierde de más sin la palabra inglesa en `a` y en `b`, con los mismos conceptos; y otra vez solo con los que los dos contestan muy seguros."""
    A,B=a['_v'],b['_v']; da,db=A['ctr']-A['en'],B['ctr']-B['en']; z=A['prim']&B['prim']&~np.isnan(da)&~np.isnan(db); s=z&(A['p0']>.9)&(B['p0']>.9); w=lambda v,q:np.where(q,v,np.nan)
    return dict(a=ic(w(da,z)),b=ic(w(db,z)),resta=ic(w(da-db,z)),seguros=dict(a=ic(w(da,s)),b=ic(w(db,s)),resta=ic(w(da-db,s))))
if __name__=='__main__':
    ms=[m for m in (modelo(*x) for x in MOD) if m]; G=grande(); al=next((m for m in ms if m['id']=='alia40'),None); fr={m['id']:frente(m,al) for m in ms+([G] if G else []) if al and m is not al}; fr70=frente(next(m for m in ms if m['id']=='llama8'),G) if G else None
    ll,lx=[next((m for m in ms if m['id']==k),None) for k in ('llama8','latxa8')]; lat=__import__('latxa').compara() if ll and lx else None
    for m in ms+([G] if G else []): m.pop('_v'); m.pop('_eu',None)
    out=dict(modelos=ms,grande=G,frente_alia=fr,frente_70=fr70,latxa=lat,fichas=json.load(open(D+'datos/fichas_control.json')) if os.path.exists(D+'datos/fichas_control.json') else None,controles=json.load(open(D+'datos/controles.json')) if os.path.exists(D+'datos/controles.json') else None,vis=[dict(id=w,zh=ZHO[w],es=C[con.index(w)]['es'].split(';')[0],en=C[con.index(w)]['en'].split(';')[0],eu=C[con.index(w)]['eu'].split(';')[0],pista=C[con.index(w)]['pista_es']) for w in VIS],n=N)
    t=json.dumps(out,ensure_ascii=False,separators=(',',':')); web=os.path.isdir(D+'web'); sal=D+('web/datos.json' if web else 'resultados/cifras.json'); open(sal,'w').write(t); web and open(D+'web/datos.js','w').write('export default '+t+';\n'); print([m['id'] for m in ms],sal,os.path.getsize(sal)//1024,'KB')
    for a,v in fr.items(): print('frente a ALIA:',a,v)
    if lat: print('LATXA',lat)
    if G: print('GRANDE',{k:G[k] for k in ('acierta','pico','borrar','extra','porpunto')},fr70)
    for m in ms:
        b=m['borrar']['cruc_es']; k=str(m['capa95']); print(m['nombre'],m['tam'],'| aciertos',{a:(v[0] if v else None) for a,v in m['aciertos']['cruc_es'].items()},'| en',m['pico']['cruc_es']['en'],'zh',m['pico']['cruc_es']['zh'],'| conserva',{l:b[l][k][0] for l in ('es','en','fr','de','pt','it','azar','todo_en','todo_fr')},'| extra',m['borrar']['extra']['cruc_es']['en'],'fr',m['borrar']['extra']['cruc_es']['fr'],'plan',m['plan']['extra']['cruc_es']['en'],'| tras',{a:(v.get('primera',v['plan'])['B_es']) for a,v in m['tras'].items() if a.startswith('conc')})
