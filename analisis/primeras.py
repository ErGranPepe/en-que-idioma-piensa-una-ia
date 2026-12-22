"""Primera ficha con la que cada modelo empieza a escribir cada respuesta (para el análisis de sensibilidad)."""
import sys,json; sys.path.insert(0,'../codigo'); from experimento import textos,C; from transformers import AutoTokenizer
n,ruta=sys.argv[1:3]; tk=AutoTokenizer.from_pretrained(ruta,**(dict(fix_mistral_regex=True) if 'istral' in ruta else {})); o={}
for g in('cruc_es','cruc_en','fr>es','fr>ca','fr>gl','fr>eu'):
    pre,fin,l=textos(g); r=[]
    for c,f in zip(C,fin):
        a=tk(pre+f).input_ids; s=[]
        for w in c[l].split(';'):
            b=tk(pre+f+w).input_ids; k=0
            while k<min(len(a),len(b)) and a[k]==b[k]: k+=1
            if k==len(a): s.append(int(b[k]))
        r.append(sorted(set(s)))
    o[g]=r
json.dump(o,open(f'../datos/primeras_{n}.json','w')); t=tk.convert_ids_to_tokens([x for y in o['cruc_es'] for x in y]); print(n,'respuestas cuya primera ficha tiene menos de 3 letras:',sum(len(x.replace('▁','').replace('Ġ',''))<3 for x in t),'de',len(t), 'sin ficha limpia',sum(not x for x in o['cruc_es']))
