"""La IA china: ¿qué pasa si se le borra la palabra china, la inglesa o las dos?"""
from resumen import *
def chino(ver=True):
    Z=dict(np.load(f'{D}resultados/doble_qwen8_zh.npz',allow_pickle=True)); ent=np.load(f'{D}resultados/doble_qwen8.npz',allow_pickle=True)['entera|cruc_es']; N=len(C); cas=[str(x) for x in Z['casos']]; o={}
    for s in [int(x) for x in Z['suelta']]+[0]:
        V={}
        for x,c in enumerate(cas): m=(Z['x']==x)&(Z['capa']==s); v=np.full(N,np.nan); v[Z['de'][m]]=Z['igual'][m]; v[~(ent&Z['hay'][x])]=np.nan; V[c]=v
        o[s]=V
        if ver: print(f'suelta en {s or "nunca"}: '+' · '.join(f'{c} {f(ic(V[c]))}' for c in cas)); print('    china - otra china:',f(ic(V['azh']-V['zh'])),'| inglesa - otra inglesa',f(ic(V['azar']-V['en'])),'| inglesa hace más daño que china:',f(ic(V['zh']-V['en'])),'| las dos frente a la inglesa sola',f(ic(V['en']-V['zh+en'])),'| china+francesa frente a china',f(ic(V['zh']-V['zh+fr'])))
    return Z,ent,o
if __name__=='__main__':
    Z,ent,o=chino(); h=Z['lee_hay']; L=int(Z['capas']); print('capa: chino/inglés/español',' '.join(f"{k}: {100*Z['lee_zh'][k].mean():.0f}/{100*Z['lee'][k,h[:,0],0].mean():.0f}/{100*Z['lee'][k,h[:,1],1].mean():.0f}" for k in range(20,L+1)))
    con=[c['en'] for c in C]; t=Z['txt']; [print(w,' '.join(str(t[Z['top1'][k,con.index(w)]]).strip() or '·' for k in range(22,L+1))) for w in ('wedding','dog','moon','key','bread','king','war','thief')]
