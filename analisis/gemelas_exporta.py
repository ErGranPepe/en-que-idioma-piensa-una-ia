"""Estudio 2, gemelas: de resultados/gem_*.npz a los datos que enseña la página (datos/datos-gemelas.js). Todos los porcentajes e intervalos salen de aquí.
uso: python3 gemelas_exporta.py [familia …]"""
import sys, json; from gemelas import *; import warnings; warnings.filterwarnings('ignore')
INFO=dict(llama=dict(nombre='Llama 3.1 8B',pais='EE. UU.',casa='Meta',eu='Latxa-Llama-3.1-8B',repos=['HiTZ/Latxa-Llama-3.1-8B','HiTZ/cat_Llama-3.1-8B','HiTZ/gl_Llama-3.1-8B','HiTZ/es_Llama-3.1-8B']),
          qwen=dict(nombre='Qwen3 8B',pais='China',casa='Alibaba',repos=['HiTZ/eu_Qwen3-8B-Base','HiTZ/cat_Qwen3-8B-Base','HiTZ/gl_Qwen3-8B-Base','HiTZ/es_Qwen3-8B-Base']),
          llama2=dict(nombre='Llama 2 7B',pais='EE. UU.',casa='Meta',repos=['HiTZ/latxa-7b-v1.2','HiTZ/ca_Llama-2-7B','HiTZ/gl_Llama-2-7B','HiTZ/es_Llama-2-7B']))
VIS=['milk','heart','snow','moon','house','book','bread','cheese','night','fish','butterfly','water']
ZHS={r['en']:r['zh'].split(';') for r in csv.DictReader(open(D+'datos/chino.tsv',encoding='utf-8'),delimiter='\t')}; ZHO={k:v[0] for k,v in ZHS.items()}
cjk=lambda s:any(0x3040<=ord(ch)<=0x30ff or 0x4e00<=ord(ch)<=0x9fff or 0xac00<=ord(ch)<=0xd7af for ch in s)
B=20000; RG=np.random.default_rng(1); W=RG.multinomial(N,np.ones(N)/N,size=B).astype(float)
r3=lambda v:round(float(v),3)
def ic(b,v): return [r3(v),r3(np.percentile(b,2.5)),r3(np.percentile(b,97.5))]
def medias(X):
    """X[…, concepto] con huecos → media y remuestreos"""
    Z=np.nan_to_num(X).reshape(-1,N); H=(~np.isnan(X)).reshape(-1,N).astype(float); S=(W@Z.T)/np.maximum(W@H.T,1e-9); return np.nanmean(X,-1),S.reshape((B,)+X.shape[:-1])
def D4(X):
    A,S=medias(X); n=len(X); dg=lambda M:np.stack([M[...,g,g] for g in range(n)],-1); f=lambda M:(dg(M)-(M.sum(-2)-dg(M))/(n-1)).mean(-1); fu=lambda M:((M.sum(-2)-dg(M))/(n-1)).mean(-1)
    porl=(dg(S)-(S.sum(-2)-dg(S))/(n-1)); pl=(dg(A)-(A.sum(-2)-dg(A))/(n-1))
    return dict(A=[[r3(x) for x in y] for y in A],D=ic(f(S),f(A)),dentro=ic(dg(S).mean(-1),dg(A).mean(-1)),fuera=ic(fu(S),fu(A)),porlengua=[ic(porl[:,g],pl[g]) for g in range(n)])
def lee_(t,i,l,fin,ok):
    """texto y clase de lo que se lee en una capa: en, sal (la lengua en que escribe), zh o nada"""
    s=str(t).strip(); q=s.lower()
    if q in ('sexe','sexo','porn','porno'): return ['','']          # ruido de capas intermedias que no hace falta grabar en la roca
    if not s or s[0]=='#' or s[0]==')' or not all(ch.isalpha() or ch in "'-·" for ch in s) or len(s)>14 or (not cjk(s) and ord(max(s))>=0x250): return ['','']
    if cjk(s): return [s,'zh'] if any(w.startswith(s) or s.startswith(w) for w in ZHS.get(C[i]['en'],[]) if w) else ['','']
    ws=[w.lower() for w in C[i][l].split(';')]; en=[w.lower() for w in C[i]['en'].split(';')]
    if q in ws: return [s,'sal']
    if any(q in (w,w+'s',w+'es',w[:-1]+'ies') for w in en): return [s,'en']
    if any(w.startswith(q) for w in ws) and (len(q)>=3 or (ok and q==fin)): return [s+'…','sal']
    if len(q)>=3 and any(w.startswith(q) for w in en): return [s+'…','en']
    return [s,'']
def a_igual(Rs,PF,caso='en'):
    """Lo que pierde de menos la copia que ha leído la lengua comparando respuestas que parten con la misma ventaja: regresión con copia, lengua, ventaja y ventaja², errores agrupados por concepto. No estaba en el plan."""
    fil=[(v[c],m[c],i,j,c,float(i==j)) for i,g in enumerate(LEN) for j,l in enumerate(LEN) for _,v,_ in [vec(Rs[g],f'fr>{l}',caso,0,PF)] for m in [lg(Rs[g][f'pbase|fr>{l}'].astype(float))] for c in np.flatnonzero(~np.isnan(v))]
    Z=np.array(fil); X=np.column_stack([Z[:,5],np.eye(4)[Z[:,2].astype(int)],np.eye(4)[Z[:,3].astype(int)][:,1:],Z[:,1],Z[:,1]**2]); y=Z[:,0]; b=np.linalg.lstsq(X,y,rcond=None)[0]; e=y-X@b; XX=np.linalg.pinv(X.T@X); M=sum(np.outer(s,s) for c in np.unique(Z[:,4]) for s in [X[Z[:,4]==c].T@e[Z[:,4]==c]]); s=np.sqrt(np.diag(XX@M@XX))[0]
    return [r3(b[0]),r3(b[0]-1.96*s),r3(b[0]+1.96*s),len(y)]
def familia(f):
    PF=json.load(open(f'{D}datos/primeras_{FAM[f][1]}.json')); Rs={g:lee(f,g) for g in ['orig']+LEN}
    if any(v is None for v in Rs.values()): return None
    R0=Rs['orig']; L=int(R0['capas']); I=[str(x) for x in R0['idiomas']]; zh='zh|fr>eu' in R0 and R0['zh|fr>eu'].any(); o=dict(id=f,capas=L,capa85=int(R0['suelta'][0]),capa95=int(R0['suelta'][1]),**INFO[f],versiones={g:str(Rs[g]['commit'])[:10] for g in Rs})
    ac=np.stack([np.stack([vec(Rs[g],f'fr>{l}','en',0,PF)[2].astype(float) for l in LEN]) for g in ['orig']+LEN]); A,S=medias(ac); o['acierto']=[[r3(100*x) for x in y] for y in A]
    di=lambda M:np.stack([M[...,g+1,g] for g in range(4)],-1).mean(-1); fu=lambda M:(M[...,1:,:].sum((-1,-2))-4*di(M))/12; o['gana']=dict(antes=ic(100*S[:,0].mean(-1),100*A[0].mean()),suya=ic(100*di(S),100*di(A)),otras=ic(100*fu(S),100*fu(A)),mas=ic(100*(di(S)-S[:,0].mean(-1)),100*(di(A)-A[0].mean())),menos=ic(100*(fu(S)-S[:,0].mean(-1)),100*(fu(A)-A[0].mean())))
    for clave,med,e in (('aguante',0,100),('ventaja',1,1)):
        for prof,s in ((0,'85'),(1,'95')):
            for caso,k in (('en',''),('azar','_control')):
                X,O,com=tabla(f,caso,prof,med); q=[j for j in range(4) if tabla(f,'en',0,0)[2][j].sum()>=15]; X=X[np.ix_(q,q)]; O=O[q]; com=com[q]; m=len(q)     # regla del plan: con menos de 15 palabras comunes, la lengua y su copia salen de la tabla
                d=D4(e*X); d['n']=com.sum(1).tolist(); d['len']=[LEN[j] for j in q]
                if not k:
                    z=~np.isnan(X[0]); O=np.where(z,O,np.nan); d['O']=[r3(e*np.nanmean(O[j])) for j in range(m)]; Y=e*(X-O[None]); A_,S_=medias(Y); g=range(m); d['frente_suya']=ic(S_[:,g,g].mean(1),np.trace(A_)/m); d['frente_otras']=ic((S_.sum((1,2))-S_[:,g,g].sum(1))/(m*(m-1)),(A_.sum()-np.trace(A_))/(m*(m-1)))
                o[clave+s+k]=d
    o['a_igual']=a_igual(Rs,PF); X,_,com=tabla(f,'en',0,1); P=np.stack([np.stack([lg(Rs[g][f'pbase|fr>{l}'].astype(float)) for l in LEN]) for g in LEN]); P=np.where(com[None],P,np.nan); q=[j for j in range(4) if com[j].sum()>=15]; o['partida']=D4(P[np.ix_(q,q)]); o['partida']['len']=[LEN[j] for j in q]
    o['curva']={l:{g:{k:v for k,v in dict(en=[round(100*float(Rs[g][f'lee|fr>{l}'][k][Rs[g][f'hay|fr>{l}'][:,4],4].mean()),1) for k in range(1,L+1)],sal=[round(100*float(Rs[g][f'lee|fr>{l}'][k][Rs[g][f'hay|fr>{l}'][:,I.index(l)],I.index(l)].mean()),1) for k in range(1,L+1)],zh=[round(100*float(Rs[g][f'zh|fr>{l}'][k].mean()),1) for k in range(1,L+1)] if zh else None).items() if v} for g in ['orig']+LEN} for l in LEN}
    W4=np.concatenate([np.ones((1,N)),W[:4000]])
    def pico(M,h): h=h.astype(float); return (W4@(M*h).T/(W4@h)[:,None])[:,1:].max(1)
    def resumen(saca):
        X={g:np.stack([pico(*saca(Rs[g],l)) for l in LEN],1)*100 for g in Rs}; d=np.stack([X[g]-X['orig'] for g in LEN],1); i=lambda M:[r3(M[0]),r3(np.percentile(M[1:],2.5)),r3(np.percentile(M[1:],97.5))]; t=range(4)
        return dict(tabla=[[r3(x) for x in X[g][0]] for g in ['orig']+LEN],antes=i(X['orig'].mean(1)),despues=i(np.stack([X[g] for g in LEN],1).mean((1,2))),cambio=i(d.mean((1,2))),suya=i(d[:,t,t].mean(1)),suben=int((d[0]>0).sum()),parte=[r3(100*X[g][0][j]/X['orig'][0][j]) for j,g in enumerate(LEN)])
    o['ingles']=resumen(lambda R,l:(R[f'lee|fr>{l}'][:,:,4],R[f'hay|fr>{l}'][:,4]))
    if zh:
        o['chino']=resumen(lambda R,l:(R[f'zh|fr>{l}'],np.ones(N)))
        for caso in ('zh','en'):
            d=np.full((4,4,N),np.nan); a=np.full((4,4,N),np.nan)
            for i,g in enumerate(LEN):
                for j,l in enumerate(LEN): v0=vec(R0,f'fr>{l}',caso,0,PF)[1]; v1=vec(Rs[g],f'fr>{l}',caso,0,PF)[1]; d[i,j]=v1-v0; a[i,j]=np.where(np.isnan(v1-v0),np.nan,v0)
            A_,S_=medias(d); o['chino']['pierde_'+caso]=dict(antes=r3(np.nanmean(a,2).mean()),cambio=ic(S_.mean((1,2)),A_.mean()))
    o['escapa']={g:{l:[sum(int(b[i]) in PF[f'fr>{g}'][i] and int(b[i]) not in PF[f'fr>{l}'][i] for i in range(N)) for b in (R0[f'base|fr>{l}'],Rs[g][f'base|fr>{l}'])] for l in LEN if l!=g} for g in LEN}
    VF={g:dict(np.load(f'{D}resultados/vis_{f}_{g}.npz')) for g in LEN} if all(os.path.exists(f'{D}resultados/vis_{f}_{g}.npz') for g in LEN) else {}; en=[c['en'] for c in C]; txt=R0['txt']; o['desde']=d0=max(1,int(L*.44)); o['vis']={}
    for w in VIS:
        i=next(k for k,e in enumerate(en) if e.split(';')[0]==w); o['vis'][w]={}
        for l in LEN:
            o['vis'][w][l]={}
            for g in LEN:
                R=Rs[g]; t=f'fr>{l}'; b=int(R[f'base|{t}'][i]); ok=bool(R[f'acierto|{t}'][i] or b in PF[t][i]); fin=str(txt[b]).strip().lower(); q=R[f'lee|{t}']; h=R[f'hay|{t}'][i]
                lin=[lee_(R['txt'][int(R[f'topcapa|{t}'][k][i])],i,l,fin,ok) for k in range(d0,L+1)]; 
                ult=max([k for k,x in enumerate(lin) if x[1]=='en'],default=len(lin)-7); lin=[x if x[1] or k>ult else ['',''] for k,x in enumerate(lin)]     # antes de la palabra inglesa, solo lo que se reconoce
                if not lin[-1][0]: lin[-1]=[fin[:10],'']
                if not lin[-1][1] and not lin[-1][0].endswith('…') and not cjk(lin[-1][0]): lin[-1][0]+='…'
                v=[[round(float(q[k][i,4]),2),round(float(q[k][i,I.index(l)]),2)]+([round(float(R[f'zh|{t}'][k][i]),2)] if zh else []) for k in range(d0,L+1)]; V=VF.get(g)
                if V is not None: j=VIS.index(w); v=[[round(float(x),2) for x in V[f'p|{l}'][k][j][:3 if zh else 2]] for k in range(d0,L+1)]       # la ficha con la que empieza la respuesta cuenta aunque sea corta
                elif ok: v[-1][1]=max(v[-1][1],round(float(R[f'pbase|{t}'][i]),2))
                o['vis'][w][l][g]=dict(ok=ok,p=r3(R[f'pbase|{t}'][i]),w=lin,v=v)
    return o
def main(fs):
    F=[x for x in (familia(f) for f in fs) if x]; pal={w:{k:next(c for c in C if c['en'].split(';')[0]==w)[k].split(';')[0] for k in ('fr','es','ca','gl','eu','en')}|{'zh':ZHO.get(next(c['en'] for c in C if c['en'].split(';')[0]==w),'')} for w in VIS}
    A=json.load(open(D+'datos/gemelas_alia.json')); W1={m['id']:m for m in json.load(open(D+'resultados/cifras.json'))['modelos']}     # las del primer estudio, con la medida nueva
    otras=[dict(id=k,nombre=n,tam=t,capas=W1[k]['capas'],en=W1[k]['curva']['cruc_es']['en'],es=W1[k]['curva']['cruc_es']['es'],zh=(W1[k].get('chino') or {}).get('curva')) for k,n,t in (('qwen8','Qwen3','8B'),('llama8','Llama 3.1','8B'),('s7','Salamandra','7B'),('alia40','ALIA','40B'))]
    o=dict(n=N,familias=F,palabras=pal,vara=A['95'],vara85=A['85'],pares=A['95_pares'],iguales=A['iguales'],otras=otras); s=json.dumps(o,ensure_ascii=False,separators=(',',':')); open(D+'datos/datos-gemelas.js','w',encoding='utf-8').write('export default '+s); json.dump(o,open(D+'datos/gemelas.json','w'),ensure_ascii=False); print(len(s)//1000,'KB',[x['id'] for x in F])
    for x in F: print(x['id'],'a igual ventaja',x['a_igual'],'= %.0f %%'%(100*x['a_igual'][0]/abs(x['ventaja85']['fuera'][0])),'D aguante',x['aguante85']['D'],'ventaja',x['ventaja85']['D'],'dentro',x['ventaja85']['dentro'],'fuera',x['ventaja85']['fuera'],'partida',x['partida']['D'],'gana',x['gana'],'inglés',{k:v for k,v in x['ingles'].items() if k!='tabla'},'chino',{k:v for k,v in x.get('chino',{}).items() if k!='tabla'},'\n  por lengua',x['ventaja85']['porlengua'])
if __name__=='__main__': main(sys.argv[1:] or ['llama','qwen','llama2'])
