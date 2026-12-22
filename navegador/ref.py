"""Referencia: el mismo cálculo en NumPy/PyTorch con los pesos descodificados por la librería oficial de GGUF."""
import numpy as np, torch, json, sys, math
from gguf import GGUFReader; from gguf.quants import dequantize
torch.set_num_threads(1); torch.set_grad_enabled(False)
G=GGUFReader('q4km.gguf'); T={x.name:x for x in G.tensors}; K=np.load('K.npy'); V=len(K); D=2048
def lee(n): t=T[n]; return torch.from_numpy(np.ascontiguousarray(dequantize(t.data,t.tensor_type))).float()
def afin(n):
    b=open('pub/'+n+'.bin','rb').read(); w=np.frombuffer(b[:V*D//2],'u1').reshape(V,D//64,32); s=np.frombuffer(b[V*D//2:],'f2').astype('f4').reshape(V,D//32,2)
    q=np.stack([w&15,w>>4],2).reshape(V,D//32,32); return torch.from_numpy(((q*s[...,:1]+s[...,1:])/256).reshape(V,D))
def corre(ids,Qb=None):
    E=afin('entrada'); h=E[torch.tensor(ids)].clone(); del E; n=len(ids); pos=torch.arange(n).float(); fr=10000**(-torch.arange(0,64).float()*2/128); an=pos[:,None]*fr; c,s=an.cos(),an.sin()
    def gira(x): a,b=x[...,0::2],x[...,1::2]; return torch.stack((a*c-b*s,a*s+b*c),-1).flatten(-2)
    norm=lambda x,w:x*torch.rsqrt(x.pow(2).mean(-1,keepdim=True)+1e-5)*w; m=torch.triu(torch.ones(n,n,dtype=torch.bool),1); est=[]
    def cir():
        if Qb is not None: h[-1]-=(Qb@h[-1])@Qb
        est.append(h[-1].clone())
    cir()
    for l in range(24):
        p=f'blk.{l}.'; x=norm(h,lee(p+'attn_norm.weight')); f=lambda k:(x@lee(p+k+'.weight').T).reshape(n,16,128).transpose(0,1); q,k,v=gira(f('attn_q')),gira(f('attn_k')),f('attn_v')
        a=(q@k.transpose(1,2)/math.sqrt(128)).masked_fill(m,-torch.inf).softmax(-1); h=h+(a@v).transpose(0,1).reshape(n,D)@lee(p+'attn_output.weight').T
        x=norm(h,lee(p+'ffn_norm.weight')); h=h+(torch.nn.functional.silu(x@lee(p+'ffn_gate.weight').T)*(x@lee(p+'ffn_up.weight').T))@lee(p+'ffn_down.weight').T; cir()
    U=afin('salida'); z=norm(torch.stack(est),lee('output_norm.weight'))@U.T; return torch.stack(est).numpy(),z
if __name__=='__main__':
    from transformers import AutoTokenizer
    tk=AutoTokenizer.from_pretrained('../modelos/s2'); inv={int(o):i for i,o in enumerate(K)}
    import sys as _s; _s.path.insert(0,'../codigo'); import experimento as E
    pre,fin,_=E.textos('cruc_es'); i=[c['en'] for c in E.C].index('dog'); txt=['\n'+fin[i],pre+fin[i],'«¿Qué tal, señor Núñez?», dijo la niña; 27 % más: "','Haurrak hondartzan jolasten ari dira. Os nenos xogan na praia. Els nens juguen.']+[pre+f for f in fin]
    o=[tk(t).input_ids for t in txt]; print('fichas fuera del vocabulario recortado',[sum(i not in inv for i in x) for x in o[:4]],'en todos los textos del estudio',sum(i not in inv for x in o[4:] for i in x)); print('largo',[len(x) for x in o[:4]]); json.dump(dict(txt=txt,ids=[[inv.get(i,-1) for i in x] for x in o]),open('pub/prueba.json','w'),ensure_ascii=False)
    voc=json.load(open('pub/vocab.json')); ids=[inv[i] for i in o[0]]; e,z=corre(ids); np.save('ref_e.npy',e); p=z.softmax(-1); print('referencia',len(ids),'fichas:',' · '.join(voc[int(i)] for i in p.argmax(-1))); print('última: ',[(voc[int(i)],round(float(p[-1,i]),3)) for i in p[-1].topk(4).indices])
    Qb=torch.from_numpy(np.fromfile('pub/quita_en.bin','f4').reshape(128,D)); e,z=corre(ids,Qb); np.save('ref_q.npy',e); p=z.softmax(-1); print('sin inglés:',' · '.join(voc[int(i)] for i in p.argmax(-1))); print('última: ',[(voc[int(i)],round(float(p[-1,i]),3)) for i in p[-1].topk(4).indices])
