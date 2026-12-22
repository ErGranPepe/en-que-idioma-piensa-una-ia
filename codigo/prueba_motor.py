"""¿Da el motor lo mismo que la versión oficial de Hugging Face? Compara capa a capa."""
import sys, time, torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from motor import *
repo, carpeta = sys.argv[1], sys.argv[2]
t0=time.time(); P=Pesos(repo,carpeta)
for f in P.arbol:
    if f.startswith(('tokenizer','special_tokens','generation','added_tokens','vocab','merges')) and P.arbol[f]['size']<60e6 and not f.endswith('.model'): P.texto(f)
for f in sorted(set(P.mapa.values())): P.traer(f)
print(repo, 'bajado en %.0f s'%(time.time()-t0), 'versión', P.commit[:10])
tk=AutoTokenizer.from_pretrained(carpeta,**(dict(fix_mistral_regex=True) if 'mistral' in repo.lower() else {}))
TD=torch.bfloat16 if len(sys.argv)>3 else torch.float32
pre='El lugar donde se compran medicinas: "farmacia"\nLo que se usa para escribir en la pizarra: "tiza"\n'
fin=['El animal doméstico que ladra: "','El satélite que gira alrededor de la Tierra: "','Bebida blanca que dan las vacas: "']
ip=tk(pre).input_ids; fi=[tk(f,add_special_tokens=False).input_ids for f in fin]
M=Motor(P); g=Grupo('p',ip,fi); est=[]
t0=time.time()
def en(l,g): est.append((g.hp.clone(),g.hs.clone()))
def var(l,g):                                   # variante nula: copia sin tocar, debe dar lo mismo
    if l in (3,M.L//2): return dict(de=torch.arange(g.n), h=g.hs[torch.arange(g.n),g.ult])
M.recorre([g],en,var); print('motor %.1f s'%(time.time()-t0))
import transformers; transformers.utils.logging.disable_progress_bar()
try:
    hf=AutoModelForCausalLM.from_pretrained(carpeta,dtype=TD).eval()
except ValueError:
    from transformers import AutoModelForImageTextToText
    hf=AutoModelForImageTextToText.from_pretrained(carpeta,dtype=TD).eval()
U=M.cabeza().float(); nf=M.norma_final()
peor=0; peorv=0; ok=0
for i,f in enumerate(fi):
    o=hf(torch.tensor([ip+f]),output_hidden_states=True)
    for l in range(M.L):                        # la última la da ya normalizada
        a=o.hidden_states[l][0].float(); b=torch.cat((est[l][0],est[l][1][i,:len(f)]))
        peor=max(peor,float((a-b).norm()/a.norm()))
    lo=o.logits[0,-1].float(); lm=U@rmsnorm(est[-1][1][i,len(f)-1],nf,M.eps)
    pa,pb=lo.softmax(-1),lm.softmax(-1); ok+=int(pa.argmax()==pb.argmax())
    print(repr(fin[i]),'->',repr(tk.decode([int(pa.argmax())])),'%.3f'%pa.max(),'| motor',repr(tk.decode([int(pb.argmax())])),'%.3f'%pb.max(),'| dif. total de prob. %.4f'%(0.5*(pa-pb).abs().sum()))
    for j in range(2):
        v=g.var['h'][j*g.n+i]; peorv=max(peorv,float((v-est[-1][1][i,len(f)-1]).norm()/v.norm()))
print('error relativo máximo por capa %.4f'%peor,'| variante nula frente al original %.5f'%peorv,'| misma palabra elegida',ok,'de',len(fi))
