"""
Motor para abrir modelos de lenguaje capa a capa en un ordenador normal.

En vez de cargar el modelo entero, trae una capa del disco, pasa por ella TODOS los textos,
guarda lo que interesa y la suelta. Así un modelo de 81 GB cabe en 16 GB de memoria.

Cubre la familia Llama (Salamandra, ALIA, Llama 3, Latxa), Qwen3 y Ministral.

- `Pesos`   lee los pesos de Hugging Face, descarga cada fichero cuando hace falta,
            comprueba su huella SHA-256 y lo borra cuando ya no se usa.
- `Motor`   hace el cálculo. Los textos van en grupos: un prefijo común (los ejemplos) que se
            calcula una sola vez y muchos finales distintos.
- Las «variantes» son copias del último punto de cada texto a las que se les cambia algo por
  dentro en una capa. Solo se recalcula ese punto, porque lo anterior no cambia. Van en tandas
  completas: una copia de cada texto del grupo, en orden.
"""
import json, math, os, hashlib, threading, time
from concurrent.futures import ThreadPoolExecutor
import mmap
import requests, torch
import torch.nn.functional as F
from safetensors import safe_open

torch.set_num_threads(int(os.environ.get('HILOS', '2')))
torch.set_grad_enabled(False)
torch.set_flush_denormal(True)          # los números casi cero van a cero: exp() es 10 veces más rápida
torch.serialization.set_default_mmap_options(mmap.MAP_SHARED)    # los .bin se proyectan sin reservar memoria: los de 17 GB no caben de otro modo (solo se leen)
HF = 'https://huggingface.co'
BF = torch.bfloat16


# ------------------------------------------------------------------ pesos
class Pesos:
    def __init__(self, repo, carpeta, borrar=False, por_delante=2, revision='main'):
        self.repo, self.dir, self.borrar, self.por_delante, self.rev = repo, carpeta, borrar, por_delante, revision
        os.makedirs(carpeta, exist_ok=True)
        self.s = requests.Session()
        self.s.mount('https://', requests.adapters.HTTPAdapter(pool_connections=16, pool_maxsize=16, max_retries=5))
        self.arbol = {f['path']: f for f in self.s.get(f'{HF}/api/models/{repo}/tree/{revision}', timeout=60).json()}
        self.commit = self.s.get(f'{HF}/api/models/{repo}/revision/{revision}', timeout=60).json().get('sha')
        self.config = json.loads(self.texto('config.json'))
        if 'model.safetensors.index.json' in self.arbol:
            self.mapa = json.loads(self.texto('model.safetensors.index.json'))['weight_map']
        elif 'pytorch_model.bin.index.json' in self.arbol:       # formato antiguo de PyTorch (copias de Llama 2)
            self.mapa = json.loads(self.texto('pytorch_model.bin.index.json'))['weight_map']
        elif 'pytorch_model.bin' in self.arbol and 'model.safetensors' not in self.arbol:      # un solo fichero de PyTorch (las datamix de OpenEuroLLM)
            f = self.traer('pytorch_model.bin')
            self.mapa = {k: 'pytorch_model.bin' for k in torch.load(f, mmap=True, weights_only=True, map_location='cpu')}
        else:
            f = self.traer('model.safetensors')
            with safe_open(f, 'pt') as a:
                self.mapa = {k: 'model.safetensors' for k in a.keys()}
        self.cerrojos, self.abiertos, self.hilo = {}, {}, ThreadPoolExecutor(1)
        self.bajados = 0

    def texto(self, nombre):
        p = os.path.join(self.dir, nombre)
        if not os.path.exists(p):
            r = self.s.get(f'{HF}/{self.repo}/resolve/{self.rev}/{nombre}', timeout=60)
            r.raise_for_status()
            open(p, 'wb').write(r.content)
        return open(p, encoding='utf-8').read()

    def traer(self, nombre, trozo=64 << 20, hilos=8):
        """Descarga en paralelo y comprueba la huella publicada por Hugging Face."""
        p = os.path.join(self.dir, nombre)
        if os.path.exists(p):
            return p
        total = self.arbol[nombre]['size']
        tmp = p + '.parte'
        fd = os.open(tmp, os.O_RDWR | os.O_CREAT)
        os.ftruncate(fd, total)
        url = f'{HF}/{self.repo}/resolve/{self.rev}/{nombre}'

        def uno(a):
            b = min(a + trozo, total) - 1
            for intento in range(8):
                try:
                    r = self.s.get(url, headers={'Range': f'bytes={a}-{b}'}, timeout=90)
                    if r.status_code in (200, 206) and len(r.content) == b - a + 1:
                        os.pwrite(fd, r.content, a)
                        return
                except requests.RequestException:
                    pass
                time.sleep(1.5 * (intento + 1))
            raise RuntimeError(f'no se pudo bajar {nombre} desde {a}')
        with ThreadPoolExecutor(hilos) as ex:
            list(ex.map(uno, range(0, total, trozo)))
        os.close(fd)
        esperada = (self.arbol[nombre].get('lfs') or {}).get('oid')
        if esperada:
            h = hashlib.sha256()
            with open(tmp, 'rb') as f:
                while b := f.read(16 << 20):
                    h.update(b)
            if h.hexdigest() != esperada:
                os.remove(tmp)
                raise RuntimeError(f'la huella de {nombre} no coincide')
        os.rename(tmp, p)
        return p

    def _asegura(self, fichero):
        c = self.cerrojos.setdefault(fichero, threading.Lock())
        with c:
            return self.traer(fichero)

    def adelanta(self, ficheros):
        for f in ficheros:
            self.hilo.submit(self._asegura, f)

    def tensor(self, nombre):
        f = self.mapa[nombre]
        p = self._asegura(f)
        if f.endswith('.bin'):                                   # solo números: weights_only no deja ejecutar nada
            if f not in self.abiertos: self.abiertos[f] = torch.load(p, mmap=True, weights_only=True, map_location='cpu')
            return self.abiertos[f][nombre].clone()
        with safe_open(p, 'pt') as a:
            return a.get_tensor(nombre)

    def suelta(self, ficheros_usados_luego):
        if not self.borrar:
            return
        for f in list(os.listdir(self.dir)):
            if f.endswith(('.safetensors', '.bin')) and f not in ficheros_usados_luego:
                self.abiertos.pop(f, None)
                os.remove(os.path.join(self.dir, f))


# ------------------------------------------------------------------ motor
def rmsnorm(x, w, eps):
    x = x.float()
    return x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + eps) * w


class Grupo:
    """Un prefijo común y muchos finales. `finales` es una lista de listas de fichas."""

    def __init__(self, nombre, prefijo, finales):
        self.nombre, self.prefijo, self.finales = nombre, list(prefijo), [list(f) for f in finales]
        self.n = len(self.finales)
        self.largo = torch.tensor([len(f) for f in self.finales])
        self.S, self.P = int(self.largo.max()), len(self.prefijo)
        self.ids = torch.zeros(self.n, self.S, dtype=torch.long)
        for i, f in enumerate(self.finales):
            self.ids[i, :len(f)] = torch.tensor(f)
        self.ult = self.largo - 1


class Motor:
    def __init__(self, pesos):
        self.p = pesos
        c = pesos.config
        self.c = c = c.get('text_config', c)
        self.L = c['num_hidden_layers']
        self.d = c['hidden_size']
        self.H = c['num_attention_heads']
        self.KV = c.get('num_key_value_heads') or self.H
        self.hd = c.get('head_dim') or self.d // self.H
        self.eps = c['rms_norm_eps']
        claves = pesos.mapa
        self.raiz = next(k[:-len('embed_tokens.weight')] for k in claves if k.endswith('embed_tokens.weight') and 'vision' not in k)
        self.atada = not any(k.endswith('lm_head.weight') for k in claves)
        self.qknorm = any(k.endswith('layers.0.self_attn.q_norm.weight') for k in claves)
        self._rope()

    # posiciones -------------------------------------------------------
    def _rope(self):
        from transformers import LlamaConfig
        from transformers.models.llama.modeling_llama import LlamaRotaryEmbedding
        c = self.c
        rp = c.get('rope_parameters') or c.get('rope_scaling') or {}
        rp = dict(rp)
        rp.setdefault('rope_type', rp.pop('type', 'default'))
        rp.setdefault('rope_theta', c.get('rope_theta', 10000.0))
        cfg = LlamaConfig(hidden_size=self.d, num_attention_heads=self.H, num_key_value_heads=self.KV, head_dim=self.hd,
                          max_position_embeddings=c['max_position_embeddings'], rope_parameters=rp)
        self.rot = LlamaRotaryEmbedding(cfg)

    def cs(self, pos):
        """cos y sen para unas posiciones; devuelve (…, hd)."""
        pos = torch.as_tensor(pos)
        f = pos.reshape(1, -1)
        cos, sen = self.rot(torch.zeros(1, dtype=torch.float32), f)
        return cos.reshape(*pos.shape, self.hd), sen.reshape(*pos.shape, self.hd)

    @staticmethod
    def gira(x, cos, sen):
        a, b = x.chunk(2, -1)
        return x * cos + torch.cat((-b, a), -1) * sen

    # pesos de una capa -------------------------------------------------
    def nombres_capa(self, l):
        b = f'{self.raiz}layers.{l}.'
        n = {k: b + v for k, v in dict(q='self_attn.q_proj.weight', k='self_attn.k_proj.weight', v='self_attn.v_proj.weight',
                                       o='self_attn.o_proj.weight', g='mlp.gate_proj.weight', u='mlp.up_proj.weight', b='mlp.down_proj.weight',
                                       n1='input_layernorm.weight', n2='post_attention_layernorm.weight').items()}
        if self.qknorm:
            n.update(qn=b + 'self_attn.q_norm.weight', kn=b + 'self_attn.k_norm.weight')
        return n

    def carga_capa(self, l):
        w = {k: self.p.tensor(n) for k, n in self.nombres_capa(l).items()}
        for k in w:
            w[k] = w[k].float() if k in ('n1', 'n2', 'qn', 'kn') else w[k].to(BF)
        return w

    def cabeza(self):
        n = next((k for k in self.p.mapa if k.endswith('lm_head.weight')), None) or self.raiz + 'embed_tokens.weight'
        return self.p.tensor(n).to(BF)

    def norma_final(self):
        return self.p.tensor(self.raiz + 'norm.weight').float()

    # cálculo -----------------------------------------------------------
    def qkv(self, w, x):
        x = x.to(BF)
        f = lambda m, n: F.linear(x, w[m]).float().reshape(*x.shape[:-1], n, self.hd).transpose(-2, -3)
        q, k, v = f('q', self.H), f('k', self.KV), f('v', self.KV)
        if self.qknorm:
            q, k = rmsnorm(q, w['qn'], self.eps), rmsnorm(k, w['kn'], self.eps)
        return q, k, v

    # Las cabezas de consulta que comparten clave se tratan juntas: q pasa a (…, KV, r·S, hd).
    def junta(self, q):
        S = q.shape[-2]
        return q.reshape(*q.shape[:-3], self.KV, (self.H // self.KV) * S, self.hd)

    def salida_at(self, w, a):
        r = self.H // self.KV
        S = a.shape[-2] // r
        a = a.reshape(*a.shape[:-3], self.H, S, self.hd).transpose(-2, -3).flatten(-2)
        return F.linear(a.to(BF), w['o']).float()

    def mlp(self, w, h):
        x = rmsnorm(h, w['n2'], self.eps).to(BF)
        return F.linear(F.silu(F.linear(x, w['g'])) * F.linear(x, w['u']), w['b']).float()

    def capa(self, w, g, hp, hs, var=None):
        """Pasa una capa por el prefijo (P,d), los finales (N,S,d) y, si las hay, las variantes (V,d)."""
        esc, r = 1 / math.sqrt(self.hd), self.H // self.KV
        # prefijo
        cos, sen = self.cs(torch.arange(g.P))
        q, k, vp = self.qkv(w, rmsnorm(hp, w['n1'], self.eps))
        q, kp = self.junta(self.gira(q, cos, sen)), self.gira(k, cos, sen)
        kpt = kp.transpose(-1, -2)
        s = (q @ kpt) * esc
        s = s.masked_fill(torch.triu(torch.ones(g.P, g.P, dtype=torch.bool), 1).repeat(r, 1), -torch.inf)
        hp = hp + self.salida_at(w, s.softmax(-1) @ vp)
        hp = hp + self.mlp(w, hp)
        # finales, por tandas. El prefijo es común: se junta todo en un solo producto por cabeza.
        KV, hd = self.KV, self.hd

        def con_prefijo(q, m):                              # q (n,KV,m,hd) -> (n,KV,m,P)
            n = q.shape[0]
            return (q.transpose(0, 1).reshape(KV, n * m, hd) @ kpt).reshape(KV, n, m, g.P).transpose(0, 1)

        def suma_prefijo(p, m):                             # p (n,KV,m,P) -> (n,KV,m,hd)
            n = p.shape[0]
            return (p.transpose(0, 1).reshape(KV, n * m, g.P) @ vp).reshape(KV, n, m, hd).transpose(0, 1)

        nuevos = torch.empty_like(hs)
        cs_, ss_ = self.cs(torch.arange(g.P, g.P + g.S))
        tri = torch.triu(torch.ones(g.S, g.S, dtype=torch.bool), 1).repeat(r, 1)
        if var is not None:                                 # las variantes van siempre en tandas completas: (M, N, d)
            Mv = len(var['h']) // g.n
            assert torch.equal(var['de'], torch.arange(g.n).repeat(Mv))
            vh = var['h'].reshape(Mv, g.n, -1)
            var_out = torch.empty_like(vh)
            cv, sv = self.cs(g.P + g.ult)
        tanda = max(1, 4096 // g.S)
        for a in range(0, g.n, tanda):
            b = min(g.n, a + tanda)
            n = b - a
            q, k, v = self.qkv(w, rmsnorm(hs[a:b], w['n1'], self.eps))
            q, k = self.junta(self.gira(q, cs_, ss_)), self.gira(k, cs_, ss_)
            s = torch.cat((con_prefijo(q, r * g.S), (q @ k.transpose(-1, -2)).masked_fill(tri, -torch.inf)), -1) * esc
            p = s.softmax(-1)
            h = hs[a:b] + self.salida_at(w, suma_prefijo(p[..., :g.P], r * g.S) + p[..., g.P:] @ v)
            nuevos[a:b] = h + self.mlp(w, h)
            if var is None:
                continue
            fuera = (torch.arange(g.S)[None] >= g.ult[a:b, None])[:, None, None]
            kt = k.transpose(-1, -2)
            paso = max(1, 4096 // n)
            for t in range(0, Mv, paso):
                hv = vh[t:t + paso, a:b].transpose(0, 1).contiguous()         # (n, m, d); si no es contiguo va 50 veces más lento
                m = hv.shape[1]
                qv, kv, vv = self.qkv(w, rmsnorm(hv, w['n1'], self.eps))      # (n, H|KV, m, hd)
                qv = self.junta(self.gira(qv, cv[a:b, None, None], sv[a:b, None, None]))
                kv = self.gira(kv, cv[a:b, None, None], sv[a:b, None, None])
                kr, vr = kv.repeat(1, 1, r, 1), vv.repeat(1, 1, r, 1)         # cada copia se atiende a sí misma
                s = torch.cat((con_prefijo(qv, r * m), (qv @ kt).masked_fill(fuera, -torch.inf), (qv * kr).sum(-1, keepdim=True)), -1) * esc
                p = s.softmax(-1)
                o = suma_prefijo(p[..., :g.P], r * m) + p[..., g.P:g.P + g.S] @ v + p[..., -1:] * vr
                h = hv + self.salida_at(w, o)
                var_out[t:t + paso, a:b] = (h + self.mlp(w, h)).transpose(0, 1)
        return hp, nuevos, (None if var is None else var_out.reshape(Mv * g.n, -1))

    def entrada(self, grupos):
        E = self.p.tensor(self.raiz + 'embed_tokens.weight')
        for g in grupos:
            g.hp, g.hs = E[torch.tensor(g.prefijo)].float(), E[g.ids].float()

    def recorre(self, grupos, en_capa, variantes=None, aviso=None, hasta=None, retoca=None, punto=None, desde=0):
        """
        Pasa todos los grupos por todas las capas.
        en_capa(l, g)      se llama con g.hs ya en la salida de la capa l (l = 0 es la entrada).
        variantes(l, g)    devuelve {de, h, …} para añadir copias modificadas tras la capa l, o None.
        retoca(l, g)       se llama tras cada capa si hay variantes, para volver a aplicar un cambio fijo.
        punto(l)           se llama al acabar la capa l (para guardar y poder seguir si algo se corta).
        desde              capa por la que se sigue: g.hp, g.hs y g.var ya vienen puestos.
        """
        ficheros = [sorted({self.p.mapa[n] for n in self.nombres_capa(l).values()}) for l in range(self.L)]
        fijos = {self.p.mapa[n] for n in self.p.mapa if n.endswith(('lm_head.weight', 'embed_tokens.weight')) or n == self.raiz + 'norm.weight'}
        self.p.adelanta([f for l in range(desde, min(self.L, desde + 4)) for f in ficheros[l]])
        if not desde:
            for g in grupos:
                g.var = None
            self.entrada(grupos)
        for l in range(desde + 1 if desde else 0, self.L + 1):
            t0 = time.time()
            if l:
                w = self.carga_capa(l - 1)
                t1 = time.time()
                for g in grupos:
                    g.hp, g.hs, h = self.capa(w, g, g.hp, g.hs, g.var)
                    if g.var is not None:
                        g.var['h'] = h
                        if retoca:
                            retoca(l, g)
                del w
                luego = set(f for m in range(l, self.L) for f in ficheros[m])
                self.p.suelta(luego | fijos)
                self.p.adelanta([f for m in range(l, min(self.L, l + 7)) for f in ficheros[m]])
                if aviso:
                    aviso(l, t1 - t0, time.time() - t1)
            for g in grupos:
                en_capa(l, g)
                nv = variantes(l, g) if variantes and l < self.L else None
                if nv is not None:                      # diccionario con 'de', 'h' y lo que se quiera arrastrar
                    g.var = {k: v.clone() for k, v in nv.items()} if g.var is None else {k: torch.cat((g.var[k], nv[k])) for k in nv}
            if punto:
                punto(l)
            if hasta is not None and l == hasta:
                break
