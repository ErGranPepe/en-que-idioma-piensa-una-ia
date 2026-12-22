"""Acento inglés: ¿prefiere el modelo la frase española o el calco? ¿Cambia al quitarle por dentro las palabras inglesas?"""
import sys,csv; from resumen import *
K=list(csv.DictReader(open(D+'datos/calcos.tsv',encoding='utf-8'),delimiter='\t')); cl=np.array([k['estado']=='claro' for k in K]); tip=np.array([k['tipo'] for k in K])
def una(n,ver=True):
    p=f'{D}resultados/doble_{n}.npz'
    if not os.path.exists(p): return None
    Z=np.load(p,allow_pickle=True)
    if 'calcos|nada' not in Z.files: return None
    d=Z['calcos|nada']; dif=d[:,0]-d[:,1]; o=dict(calco=ic(np.where(cl,dif<0,np.nan)),tipos={t:ic((dif<0)[cl&(tip==t)]) for t in('colocacion','amigo','jerga')},peores=[(K[i]['bueno'],K[i]['calco'],round(float(dif[i]),1)) for i in np.argsort(dif) if cl[i]][:8])
    for l in('en','fr'):
        if f'calcos|{l}' in Z.files: e=Z[f'calcos|{l}']; o['sin_'+l]=ic((dif>0)[cl]*0+((e[:,0]-e[:,1])[cl]<0)); r=np.random.default_rng(1); x=((e[:,0]-e[:,1])-dif)[cl]; b=[x[r.integers(0,len(x),len(x))].mean() for _ in range(5000)]; o['cambio_'+l]=(round(float(x.mean()),2),*[round(float(v),2) for v in np.percentile(b,[2.5,97.5])])
    if ver: print(f'\n{n}: prefiere el calco {f(o["calco"])} | por tipo',{t:f'{v[0]:.0f}% ({v[3]})' for t,v in o['tipos'].items()},'| sin inglés',f(o['sin_en']) if 'sin_en' in o else '','sin francés',f(o['sin_fr']) if 'sin_fr' in o else '','| cambio medio en log-prob',o.get('cambio_en'),o.get('cambio_fr')); print('   ',o['peores'])
    return o
if __name__=='__main__':
    for n in sys.argv[1:] or ['s2','llama8','qwen8','mistral8','latxa8','s7','alia40']: una(n)
