"""Baja solo el tokenizador de cada modelo a ../tokenizadores/<nombre> (lo necesitan solape.py, chino_solape.py y fichas_control.py)."""
import os,sys,requests
REPO={'llama':'unsloth/Meta-Llama-3.1-8B','qwen8':'Qwen/Qwen3-8B-Base','istral8':'mistralai/Ministral-3-8B-Base-2512','salamandra':'BSC-LT/salamandra-2b'}
D='../tokenizadores/'
for n in sys.argv[1:] or REPO:
    os.makedirs(D+n,exist_ok=True)
    for f in ('config.json','tokenizer.json','tokenizer_config.json','special_tokens_map.json','tokenizer.model'):
        r=requests.get(f'https://huggingface.co/{REPO[n]}/resolve/main/{f}',timeout=120)
        if r.ok: open(f'{D}{n}/{f}','wb').write(r.content)
    print(n,sorted(os.listdir(D+n)))
