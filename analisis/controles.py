"""Controles que salieron de una revisión independiente del estudio: tamaño y familia, cuántas direcciones se quitan, criterio estricto,
borrado amplio, borrado doble a dos profundidades, chino con francés de control, y catalán, gallego y euskera modelo a modelo."""
from resumen import *
IDS=('llama8','qwen8','mistral8','latxa8','s2','s7','alia40'); CTL=('fr','de','pt','it'); r3=lambda t:[round(float(x),3) for x in t]
def k85(R): L=int(R['capas']); return min((int(x) for x in R['puntos']),key=lambda x:abs(x-round(.85*L)))
def carga(n,g='cruc_es',k=None,estricto=False):
    """Por idioma borrado: si la respuesta empieza igual y cuántas direcciones se quitan. También la seguridad de partida y qué conceptos cuentan."""
    if n=='llama70':
        Z=dict(np.load(f'{D}resultados/doble_llama70.npz',allow_pickle=True)); base=Z['base']; PF=json.load(open(D+'datos/primeras_llama8.json'))['cruc_es']; ok=np.array([base[i] in PF[i] for i in range(len(C))]); kb=k or max(int(x) for x in Z['suelta']); V={}; r={}
        for x,l in enumerate(str(q) for q in Z['casos']): m=(Z['x']==x)&(Z['capa']==kb); v=np.full(len(C),np.nan); v[Z['de'][m]]=Z['igual'][m]; v[~(ok&Z['hay'][x])]=np.nan; V[l]=v; r[l]=Z['rango'][x].astype(float)
        return V,r,Z['p_base'].astype(float),ok
    R=lee(n); base=R[f'top|{g}'][-1][:,0]; PF=primeras(R,g); ent=np.load(f'{D}resultados/doble_{n}.npz',allow_pickle=True); ok=ent[f'entera|{g}'] if f'entera|{g}' in ent.files else R[f'acierto|{g}']|np.array([base[i] in PF[i] for i in range(len(C))])
    if estricto: ok=R[f'acierto|{g}']
    c=R[f'cir|{g}']; kb=k or max(int(x) for x in R['puntos']); V={}; r={}
    for x,l in enumerate(str(q) for q in R[f'bor_idiomas|{g}']):
        m=(c[:,0]==1)&(c[:,1]==x)&(c[:,2]==kb); v=np.full(len(C),np.nan); v[c[m,3]]=R[f'cirR|{g}'][m,0] if estricto else R[f'cirtop|{g}'][m]==base[c[m,3]]; v[~(ok&(R[f'rango|{g}'][x]>0))]=np.nan; V[l]=v; r[l]=R[f'rango|{g}'][x].astype(float)
    return V,r,R[f'pro|{g}'][-1][:,0].astype(float),ok
neto=lambda V:np.nanmean(np.stack([V[l] for l in CTL if l in V]),0)-V['en']
def todo():
    o={}; T={n:carga(n) for n in IDS+('llama70',)}; N={n:neto(T[n][0]) for n in T}; w=lambda q,v:np.where(q,v,np.nan)
    Q=('llama8','llama70','s7','alia40'); z=np.all([~np.isnan(N[n]) for n in Q],0); o['cuatro']={n:r3(ic(w(z,N[n]))) for n in Q}
    o['pares']={f'{a}-{b}':r3(ic(N[a]-N[b])) for a,b in (('llama8','llama70'),('s7','alia40'),('llama8','s7'),('llama70','alia40'),('llama70','s7'))}
    o['seguras']={}
    for a,b in (('llama70','alia40'),('s7','alia40')): s=(T[a][2]>.9)&(T[b][2]>.9)&~np.isnan(N[a])&~np.isnan(N[b]); o['seguras'][f'{a}-{b}']=[r3(ic(w(s,N[a]))),r3(ic(w(s,N[b]))),r3(ic(w(s,N[a]-N[b])))]
    o['direcciones']={n:[round(float(np.mean([T[n][1][l][T[n][1][l]>0].mean() for l in ('en',)])),2)]+[round(float(f_([T[n][1][l][T[n][1][l]>0].mean() for l in CTL if l in T[n][1]])),2) for f_ in (min,max)] for n in T}
    def parejo(n):
        V,r,_,_=T[n]; d=np.full(len(C),np.nan)
        for i in range(len(C)):
            q=[V[l][i] for l in CTL if l in V and not np.isnan(V[l][i]) and r[l][i]>=r['en'][i]]
            if q and not np.isnan(V['en'][i]): d[i]=np.mean(q)-V['en'][i]
        return d
    P={n:parejo(n) for n in T}; o['parejo']={n:r3(ic(P[n])) for n in T}; o['parejo_70_alia']=r3(ic(P['llama70']-P['alia40']))
    o['estricto']={}; o['cortas']={}
    for n in IDS: V=carga(n,estricto=True)[0]; o['estricto'][n]=[r3(ic(V['en'])),r3(ic(neto(V)))]; R=lee(n); b=R['top|cruc_es'][-1][:,0]; ok=T[n][3]; o['cortas'][n]=[int(sum(len(str(R['txt'][b[i]]).strip())<3 for i in range(len(C)) if ok[i])),int(ok.sum())]
    o['amplio']={n:[r3(ic(T[n][0]['todo_en'])),r3(ic((T[n][0]['todo_fr']+T[n][0]['todo_de'])/2)),r3(ic((T[n][0]['todo_fr']+T[n][0]['todo_de'])/2-T[n][0]['todo_en']))] for n in IDS}
    o['doble']={}
    for n in IDS:
        E=np.load(f'{D}resultados/doble_{n}.npz',allow_pickle=True)['entera|cruc_es']; R=lee(n); L=int(R['capas']); h=R['hay|cruc_es'][:,en]; pk=1+int(np.argmax([R['P|cruc_es'][k,h,en].astype(float).mean() for k in range(1,L+1)])); W={}
        for f2 in (f'{D}resultados/doble_{n}.npz',f'{D}resultados/doble_{n}_95.npz'):
            if not os.path.exists(f2): continue
            Z=dict(np.load(f2,allow_pickle=True))
            for s in (int(x) for x in Z['suelta']):
                for x,cs in enumerate(str(c) for c in Z['casos']): m=(Z['x']==x)&(Z['capa']==s); v=np.full(len(C),np.nan); v[Z['de'][m]]=Z['igual'][m]; v[~(E&Z['hay'][x])]=np.nan; W.setdefault(s,{})[cs]=v
        o['doble'][n]=[]
        for s in sorted(W):
            V=W[s]
            if s/L<.8 or not all(k in V for k in ('es','es+en','es+fr')): continue
            z=~np.isnan(np.stack([V[k] for k in ('es','es+en','es+fr')])).any(0); o['doble'][n].append(dict(capa=s,capas=L,parte=round(100*s/L),pico=pk,**{k:r3(ic(w(z,V[k]))) for k in ('es','es+fr','es+en')},resta=r3(ic(w(z,V['es+fr']-V['es+en'])))))
    Z=dict(np.load(f'{D}resultados/doble_qwen8_zh.npz',allow_pickle=True)); E=np.load(f'{D}resultados/doble_qwen8.npz',allow_pickle=True)['entera|cruc_es']; s=max(int(x) for x in Z['suelta']); V={}
    for x,cs in enumerate(str(q) for q in Z['casos']): m=(Z['x']==x)&(Z['capa']==s); v=np.full(len(C),np.nan); v[Z['de'][m]]=Z['igual'][m]; v[~(E&Z['hay'][x])]=np.nan; V[cs]=v
    cu=('zh','en','zh+en','zh+fr'); z=~np.isnan(np.stack([V[k] for k in cu])).any(0); o['chino']=dict(quedan={k:r3(ic(w(z,V[k]))) for k in cu},en=r3(ic(w(z,V['zh']-V['zh+en']))),fr=r3(ic(w(z,V['zh']-V['zh+fr']))),resta=r3(ic(w(z,V['zh+fr']-V['zh+en']))))
    o['lenguas']={n:{g[-2:]:(lambda V:[r3(ic(V['en'])),r3(ic(V['es'])),r3(ic(V['es']-V['en']))])(carga(n,g,k85(lee(n)))[0]) for g in ('fr>ca','fr>gl','fr>eu')} for n in IDS}
    V={n:carga(n,'cruc_es',k85(lee(n)),True)[0] for n in IDS}; o['p2']={n:[r3(ic(neto(V[n]))),r3(ic(V[n]['en']-V[n]['es']))] for n in IDS}
    return o
if __name__=='__main__':
    o=todo(); json.dump(o,open(D+'datos/controles.json','w'),ensure_ascii=False)
    for k,v in o.items(): print(k); [print('   ',a,b) for a,b in (v.items() if isinstance(v,dict) else [('',v)])]
