"""Prepara lo que la página necesita además de las capas (que se leen directamente de Hugging Face):
vocabulario recortado a nueve idiomas, sus filas de entrada y salida en 4 bits, tabla de idioma de cada ficha, normas e índice."""
import json, numpy as np, collections, os, sys, csv, re
sys.path.insert(0,'../codigo')
from gguf import GGUFReader
from gguf.quants import quantize, dequantize
from gguf import GGMLQuantizationType as Q
from transformers import AutoTokenizer
from safetensors import safe_open
import torch
from wordfreq import top_n_list, word_frequency
D='../'; tk=AutoTokenizer.from_pretrained(D+'modelos/s2'); V=256000
inv=tk.convert_ids_to_tokens(list(range(V)))
IDI=['es','en','ca','fr','pt','it','de','gl','eu']; COD=dict(es='spa',ca='cat',gl='glg',eu='eus',en='eng',fr='fra',pt='por',it='ita',de='deu')
cu=np.zeros((V,9))
for j,l in enumerate(IDI):                                            # frecuencia de cada ficha en cada idioma
    if l not in ('gl','eu'):
        ws=top_n_list(l,60000 if l in('es','en') else 30000); fr=[word_frequency(w,l) for w in ws]
        for var in (lambda w:' '+w, lambda w:' '+w.capitalize(), lambda w:'"'+w):
            for w,f,ids in zip(ws,fr,tk([var(w) for w in ws],add_special_tokens=False).input_ids):
                for i in ids: cu[i,j]+=f*(1 if var(w)==' '+w else .25)
    t=open(D+f'datos/ntrex_{COD[l]}.txt',encoding='utf-8').read().splitlines(); n=0; c=collections.Counter()
    for ids in tk(t,add_special_tokens=False).input_ids: c.update(ids); n+=len(ids)
    for i,k in c.items(): cu[i,j]+=(1.0 if l in('gl','eu') else .5)*k/n
C=list(csv.DictReader(open(D+'datos/conceptos.tsv',encoding='utf-8'),delimiter='\t'))
fijas=set(range(0,3))|{i for i,s in enumerate(inv) if re.fullmatch(r'<0x..>',s or '')}|{i for i,s in enumerate(inv) if s and len(s.replace('▁',''))<=1 and i<260000 and (s.replace('▁','')=='' or ord(s.replace('▁',''))<0x250 or s in '«»“”‘’…–—¿¡€')}
for c in C:
    for l in IDI:
        for w in c[l].split(';'):
            for p in (' '+w,'"'+w,' '+w+'s'): fijas.update(tk(p,add_special_tokens=False).input_ids)
    fijas.update(tk(c['pista_es'],add_special_tokens=False).input_ids); fijas.update(tk(c['pista_en'],add_special_tokens=False).input_ids)
import experimento as E0
for g in ('cruc_es','cruc_en','fr>es','fr>ca','fr>gl','fr>eu'):          # todos los textos del estudio, tal cual
    pre,fin,_=E0.textos(g)
    for t in [pre+f for f in fin]: fijas.update(tk(t,add_special_tokens=False).input_ids)
    for c,f in zip(C,fin):
        l=dict(cruc_es='es',cruc_en='en').get(g,g[-2:])
        for w in c[l].split(';'): fijas.update(tk(pre+f+w+'"\n',add_special_tokens=False).input_ids)
peso=cu/cu.sum(0,keepdims=True); orden=np.argsort(-(peso*np.array([3,2.2,1,1,.8,.8,.8,1,1])).sum(1)); NV=int(os.environ.get('NV',49152))
K=set(fijas); vocab={s:i for i,s in enumerate(inv)}
def cierre(i,vis):                                                    # los trozos intermedios también tienen que estar
    s=inv[i]
    if not s or s.startswith('<0x') or len(s)<2 or i in vis: return
    vis.add(i); mej=None
    for a in range(1,len(s)):
        x,y=vocab.get(s[:a]),vocab.get(s[a:])
        if x is not None and y is not None and x<i and y<i and (mej is None or max(x,y)<max(mej)): mej=(x,y)
    if mej:
        for z in mej: vis_=vis; cierre(z,vis_); vis_.add(z)
vis=set()
for i in list(K): cierre(i,vis)
K|=vis
for i in orden:
    if len(K)>=NV or cu[i].sum()==0: break
    if i in K: continue
    v=set(); cierre(int(i),v); K|=v|{int(i)}
K=np.array(sorted(K)); assert len(K)==NV,len(K)
print('vocabulario',len(K),'cobertura por idioma',{l:round(float(peso[K,j].sum()),4) for j,l in enumerate(IDI)})
cu=cu[K]; tot=cu.sum(1)+1e-12; en=cu[:,1]; es=cu[:,0]; txt=[inv[i].replace('▁',' ') for i in K]
leng=np.zeros(len(K),np.uint8); alfa=np.array([len(s.strip())>=2 and s.strip().isalpha() for s in txt])
leng[(en>.80*tot)&alfa&(tot>1e-7)]=1; leng[(es>.18*tot)&(es>5*en)&alfa&(tot>1e-7)]=2; leng[(leng==0)&alfa&(en<.35*tot)&(es<.10*tot)&(tot>1e-7)]=3
print('fichas inglesas',int((leng==1).sum()),'españolas',int((leng==2).sum()),'otras',int((leng==3).sum())); print('p. ej. inglesas',[txt[i] for i in np.where(leng==1)[0][::1700]][:12],'españolas',[txt[i] for i in np.where(leng==2)[0][::1500]][:12])
G=GGUFReader('q4km.gguf'); T={t.name:t for t in G.tensors}; O='pub/'; os.makedirs(O,exist_ok=True)
with safe_open(D+'modelos/s2/model.safetensors','pt') as a:
    U=a.get_tensor('lm_head.weight').float().numpy(); nf=a.get_tensor('model.norm.weight').float().numpy(); EM=a.get_tensor('model.embed_tokens.weight').float().numpy()[K]
def afin4(X):
    """4 bits con escala y mínimo por cada 32 pesos, en el mismo orden que usa la tarjeta (64 pesos: 32 en los medios bytes bajos y 32 en los altos)."""
    n,d=X.shape; B=X.reshape(n,d//32,32); lo=B.min(-1,keepdims=True); es=(B.max(-1,keepdims=True)-lo)/15; es=np.maximum(es,1e-9)
    for _ in range(3):                                              # ajuste por mínimos cuadrados
        q=np.clip(np.rint((B-lo)/es),0,15); qm=q.mean(-1,keepdims=True); bm=B.mean(-1,keepdims=True); es=((q-qm)*(B-bm)).sum(-1,keepdims=True)/np.maximum(((q-qm)**2).sum(-1,keepdims=True),1e-9); es=np.maximum(es,1e-9); lo=bm-es*qm
    e16,l16=es.astype('f2'),lo.astype('f2'); q=np.clip(np.rint((B-l16)/np.maximum(e16.astype('f4'),1e-9)),0,15).astype('u1'); Y=(q*e16.astype('f4')+l16.astype('f4')).reshape(n,d)
    q=q.reshape(n,d//64,2,32); by=(q[:,:,0]|(q[:,:,1]<<4)).reshape(n,-1); S=np.concatenate([e16,l16],-1).reshape(n,-1); return by.astype('u1'),S.astype('f2'),float(np.linalg.norm(Y-X)/np.linalg.norm(X))
for nm,X in (('entrada',EM),('salida',U[K])):
    by,S,er=afin4(X); open(O+nm+'.bin','wb').write(by.tobytes()+(S.astype('f4')*256).astype('f2').tobytes()); print(nm,'error de 4 bits %.3f'%er,round((by.nbytes+S.nbytes)/1e6,1),'MB')
L=24; nor=np.stack([T[f'blk.{l}.{n}.weight'].data for l in range(L) for n in('attn_norm','ffn_norm')]+[T['output_norm.weight'].data]).astype('f4'); nor.tofile(O+'normas.bin'); assert np.allclose(nor[-1],nf,atol=1e-3)
ind=dict(repo='jrosell/salamandra-2b-GGUF',rev='b1b994e92d5b7c99bb630663b692c534148e2860',fichero='models/salamandra-2b-Q4_K_M.gguf',L=L,D=2048,H=16,FF=5440,V=len(K),capas=[{k:[int(T[f'blk.{l}.{n}.weight'].data_offset),int(T[f'blk.{l}.{n}.weight'].n_bytes),T[f'blk.{l}.{n}.weight'].tensor_type.name] for k,n in dict(q='attn_q',k='attn_k',v='attn_v',o='attn_output',g='ffn_gate',u='ffn_up',d='ffn_down').items()} for l in range(L)])
json.dump(ind,open(O+'indice.json','w')); leng.tofile(O+'idioma.bin'); json.dump([inv[i] for i in K],open(O+'vocab.json','w'),ensure_ascii=False,separators=(',',':')); np.save('K.npy',K)
# subespacios: las palabras inglesas (o españolas) más usadas, 128 direcciones, igual que en el estudio
import experimento as E
Fi=E.Fichas(tk,V); med=U.mean(0)
for l in ('en','es'):
    fs=sorted({t for c in C for t in Fi.borrables(c[l],l)}); q=np.linalg.svd((U[fs]-med)*nf,full_matrices=False)[2][:128].astype('f4'); q.tofile(O+f'quita_{l}.bin')
print({f:round(os.path.getsize(O+f)/1e6,1) for f in os.listdir(O)})
