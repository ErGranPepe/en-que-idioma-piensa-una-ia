"""Lee la segunda pasada: palabra entera y borrado doble, con intervalos."""
import sys; from resumen import *
def doble(n,ver=True):
    p=f'{D}resultados/doble_{n}.npz'
    if not os.path.exists(p): return None
    Z=dict(np.load(p,allow_pickle=True)); N=len(C); cas=[str(x) for x in Z['casos']]; ent=Z['entera|cruc_es']; o={}
    for s in [int(x) for x in Z['suelta']]:
        V={}
        for x,c in enumerate(cas):
            m=(Z['x']==x)&(Z['capa']==s); v=np.full(N,np.nan); v[Z['de'][m]]=Z['igual'][m]; v[~(ent&Z['hay'][x])]=np.nan; V[c]=v
        o[s]=V
        if ver:
            print(f'\n{n} · suelta en {s} de {int(Z["capas"])} · palabra entera bien {100*ent.mean():.0f} % ({int(ent.sum())})'); print('  conserva: '+' · '.join(f'{c} {f(ic(V[c]))}' for c in cas))
            esp=1-((1-V['es'])+(1-V['en'])); print('  es+en frente a es+fr (mismos conceptos):',f(ic(V['es+fr']-V['es+en'])),'| en frente a fr:',f(ic(V['fr']-V['en'])))
    return ent,o
if __name__=='__main__':
    for n in sys.argv[1:] or ['s2','llama8','qwen8','mistral8','latxa8','s7','alia40']: doble(n)
