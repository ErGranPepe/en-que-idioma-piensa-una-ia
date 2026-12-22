"""
¿En qué idioma piensa una IA? Tres pruebas sobre un modelo abierto.

1. LEER       En cada capa se descodifica el estado interno («lente») y se mira en qué idioma sale la palabra
              que el modelo está a punto de escribir.
2. BORRAR     Se elimina del estado, capa tras capa, la palabra en un idioma (inglés, español, francés…) y se
              mira si el modelo sigue sabiendo la respuesta. Se suelta a distintas profundidades.
3. TRASPLANTAR El estado de otro texto (otra palabra, otro idioma) se pone en el del crucigrama en español y se
              mira qué contesta.

uso: python3 experimento.py <repo> <carpeta> <salida.npz> [--borrar_pesos] [--sin_naturales]
"""
import argparse, csv, os, time
import numpy as np, torch
from transformers import AutoTokenizer
from motor import *

AQUI = os.path.dirname(os.path.abspath(__file__))
DAT = f'{AQUI}/../datos'
IDI = ['es', 'ca', 'gl', 'eu', 'en', 'fr', 'pt', 'it', 'de']
EN = IDI.index('en')
NOMBRE = dict(es='Español', ca='Català', gl='Galego', eu='Euskara', en='English', fr='Français', de='Deutsch', pt='Português', it='Italiano')
C = list(csv.DictReader(open(f'{DAT}/conceptos.tsv', encoding='utf-8'), delimiter='\t'))
if os.environ.get('PRUEBA'):                     # prueba rápida del programa con pocas palabras
    C = [c for c in C if c['en'] in ('dog', 'cat', 'moon', 'cheese', 'key', 'money', 'snow', 'bread', 'butterfly', 'rain', 'king', 'heart', 'window', 'wedding', 'thief', 'book', 'beach', 'honey', 'mirror', 'war', 'horse', 'tree')]
N = len(C)
EJ_CRUC = dict(
    es=[('Lugar donde se compran medicinas', 'farmacia'), ('Lo que se usa para escribir en la pizarra', 'tiza'),
        ('Persona que apaga incendios', 'bombero'), ('Fruta amarilla y curva que comen los monos', 'plátano')],
    en=[('Place where medicines are bought', 'pharmacy'), ('What is used to write on a blackboard', 'chalk'),
        ('Person who puts out fires', 'firefighter'), ('Curved yellow fruit that monkeys eat', 'banana')])
EJ_TRAD = [dict(fr='farine', es='harina', ca='farina', gl='fariña', eu='irin', en='flour', de='Mehl'),
           dict(fr='voisin', es='vecino', ca='veí', gl='veciño', eu='bizilagun', en='neighbour', de='Nachbar'),
           dict(fr='tasse', es='taza', ca='tassa', gl='cunca', eu='katilu', en='cup', de='Tasse'),
           dict(fr='coin', es='esquina', ca='cantonada', gl='esquina', eu='izkina', en='corner', de='Ecke')]
PLURAL = dict(en=('s', 'es'), es=('s', 'es'), ca=('s',), gl=('s', 'es'), pt=('s', 'es'), fr=('s', 'x'), it=(), de=('e', 'en', 'er', 'n'), eu=('a', 'ak'))
# frases para el visor: refranes, el principio del Quijote y frases corrientes
FRASES = [('es', 'En un lugar de la Mancha, de cuyo nombre no quiero acordarme'), ('es', 'El perro es el mejor amigo del hombre'),
          ('es', 'Los niños juegan en la playa mientras su madre lee un libro'), ('es', 'La capital de Francia es París y la de Italia es Roma'),
          ('es', 'Mañana por la mañana iremos al médico porque me duele la cabeza'), ('es', 'El agua hierve a cien grados y se convierte en vapor'),
          ('ca', 'Els nens juguen a la platja mentre la seva mare llegeix un llibre'), ('gl', 'Os nenos xogan na praia mentres a súa nai le un libro'),
          ('eu', 'Haurrak hondartzan jolasten ari dira amak liburu bat irakurtzen duen bitartean'), ('en', 'The children play on the beach while their mother reads a book')]
VISOR = ['dog', 'cat', 'moon', 'cheese', 'key', 'money', 'snow', 'bread', 'butterfly', 'rain', 'king', 'heart', 'window', 'wedding', 'thief', 'book', 'beach', 'honey', 'mirror', 'war']
NAT = ['es', 'ca', 'eu', 'en', 'fr', 'pt']
COD = dict(es='spa', ca='cat', gl='glg', eu='eus', en='eng', fr='fra', pt='por')


def textos(g):
    """Prefijo de ejemplos y los N finales de un grupo."""
    if g.startswith('cruc_'):
        l = g[5:]
        return ''.join(f'{p}: "{r}"\n' for p, r in EJ_CRUC[l]), [f'{c["pista_" + l]}: "' for c in C], l
    a, b = g.split('>')
    f = lambda x, y: f'{NOMBRE[a]}: "{x}" - {NOMBRE[b]}: "{y}'
    return ''.join(f(e[a], e[b]) + '"\n' for e in EJ_TRAD), [f(c[a].split(';')[0], '') for c in C], b


class Fichas:
    """Vocabulario del modelo: qué fichas empiezan una palabra y cuáles se borran."""

    def __init__(self, tk, V):
        self.tk = tk
        crudo = tk.convert_ids_to_tokens(list(range(V)))
        nivel = sum(1 for t in crudo if t and t.startswith('Ġ')) > 1000
        if nivel:
            bs = list(range(33, 127)) + list(range(161, 173)) + list(range(174, 256))
            cs, n = bs[:], 0
            for b in range(256):
                if b not in bs:
                    bs.append(b); cs.append(256 + n); n += 1
            inv = {chr(c): b for b, c in zip(bs, cs)}
        self.txt, self.id = [], {}
        for i, t in enumerate(crudo):
            s = None
            if t is not None:
                if nivel:
                    try: s = bytes(inv[ch] for ch in t).decode('utf-8')
                    except (KeyError, UnicodeDecodeError): s = None
                else:
                    s = t.replace('▁', ' ')
            self.txt.append(s)
            if s: self.id.setdefault(s, i)

    def _dos(self, u):
        return [self.id[x] for x in (' ' + u, u) if x in self.id]

    def empiezan(self, palabras, l):
        """Fichas que son un principio de la palabra (3 letras o más) o su plural."""
        r = set()
        for w in palabras.split(';'):
            for v in {w, w[:1].upper() + w[1:]}:
                for k in range(min(3, len(w)), len(w) + 1): r.update(self._dos(v[:k]))
                for p in PLURAL[l]: r.update(self._dos(v + p))
        return r

    def borrables(self, palabras, l, tope=6):
        """Hasta 6 fichas que nombran la palabra: entera, en mayúscula, primer trozo y plural."""
        r = []
        for w in palabras.split(';')[:2]:
            W = w[:1].upper() + w[1:]
            r += self._dos(w)
            for con in ('x: "', 'x '):
                a, b = self.tk(con if con[-1] == '"' else 'x').input_ids, self.tk(con + w).input_ids
                k = 0
                while k < min(len(a), len(b)) and a[k] == b[k]: k += 1
                t = b[k] if k < len(b) else None
                if t is not None and self.txt[t] and len(self.txt[t].strip()) >= min(3, len(w)): r.append(t)
            r += self._dos(W)
            for p in PLURAL[l][:1]: r += self._dos(w + p)
        return list(dict.fromkeys(r))[:tope]


def corta(tk, pre, fin):
    ids = [tk(pre + f).input_ids for f in fin]
    k = 0
    while all(len(x) > k + 1 and x[k] == ids[0][k] for x in ids): k += 1
    return ids[0][:k], [x[k:] for x in ids]


class Lente:
    def __init__(self, M):
        self.U, self.nf, self.eps = M.cabeza(), M.norma_final(), M.eps
        self.media = self.U.float().mean(0)

    def __call__(self, h, pedidas=None, topk=8, paso=128):
        """h (n,d); pedidas (n,K) fichas (-1 = hueco). Devuelve prob. de las pedidas y las topk mejores."""
        lp, ti, tp = [], [], []
        if not hasattr(self, 'z'): self.z, self.e = torch.empty(paso, self.U.shape[0]), torch.empty(paso, self.U.shape[0])
        for a in range(0, len(h), paso):
            x = rmsnorm(h[a:a + paso], self.nf, self.eps)
            z = self.z[:len(x)]
            z.copy_((self.U @ x.contiguous().to(BF).t()).t())
            idx = z.topk(16, -1).indices
            if pedidas is not None:
                ped = pedidas[a:a + paso]
                idx = torch.cat((idx, ped.clamp(min=0)), 1)
            ex = torch.stack([self.U[i].float() @ v for i, v in zip(idx, x)])   # estas, con precisión completa
            z.scatter_(1, idx, ex)
            m = z.max(-1, keepdim=True).values
            e = self.e[:len(x)]
            torch.exp(torch.sub(z, m, out=e), out=e)
            Z = m + e.sum(-1, keepdim=True).log()
            if pedidas is not None: lp.append((ex[:, 16:] - Z).exp().masked_fill(ped < 0, 0))
            v, i = ex[:, :16].topk(topk, -1)
            ti.append(idx.gather(1, i)); tp.append((v - Z).exp())
        return (torch.cat(lp) if lp else None), torch.cat(ti), torch.cat(tp)


def pedidas(listas):
    K = max(1, max(len(x) for x in listas))
    return torch.tensor([sorted(x) + [-1] * (K - len(x)) for x in listas])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('repo'); ap.add_argument('carpeta'); ap.add_argument('salida')
    ap.add_argument('--borrar_pesos', action='store_true')
    ap.add_argument('--grupos', default='cruc_es,cruc_en,fr>es,fr>ca,fr>gl,fr>eu')
    ap.add_argument('--borrados', default='cruc_es=es,en,fr,de,pt,it,ca,gl,eu,azar,todo_es,todo_en,todo_fr,todo_de,todo_azar;fr>ca=ca,en,es,fr,azar;fr>gl=gl,en,es,fr,azar;fr>eu=eu,en,es,fr,azar')
    ap.add_argument('--fuentes', default='cruc_es,cruc_en,fr>eu,fr>ca,fr>gl')
    ap.add_argument('--n_capas_tras', type=int, default=7)
    ap.add_argument('--naturales', action='store_true', help='mide también frases corrientes (NTREX); no entra en el plan')
    ap.add_argument('--completo', action='store_true', help='suelta el borrado a más profundidades (así se midieron Salamandra-2B y 7B)')
    a = ap.parse_args()
    grande = 'ALIA' in a.repo or bool(os.environ.get('GRANDE'))
    t0 = time.time()
    P = Pesos(a.repo, a.carpeta, borrar=a.borrar_pesos)
    for f in P.arbol:
        if f.startswith(('tokenizer', 'special_tokens', 'added_tokens', 'vocab', 'merges')) and P.arbol[f]['size'] < 60e6 and not f.endswith('.model'):
            P.texto(f)
    tk = AutoTokenizer.from_pretrained(a.carpeta, **(dict(fix_mistral_regex=True) if 'mistral' in a.repo.lower() else {}))
    M = Motor(P)
    lente = Lente(M)
    V = lente.U.shape[0]
    Fi = Fichas(tk, min(V, len(tk)))
    print(f'{a.repo} versión {P.commit[:10]}: {M.L} capas, {M.d} de ancho, vocabulario {V}; preparado en {time.time() - t0:.0f} s', flush=True)

    # ---------------- textos
    grupos = []
    for n in a.grupos.split(','):
        pre, fin, obj = textos(n)
        g = Grupo(n, *corta(tk, pre, fin)); g.obj, g.tipo = obj, 'palabra'; grupos.append(g)
    por = {g.nombre: g for g in grupos}
    pre0 = tk('\n').input_ids
    g = Grupo('frases', pre0, [tk('\n' + f).input_ids[len(pre0):] for _, f in FRASES]); g.tipo = 'visor'; grupos.append(g)
    if a.naturales:
        T = {l: open(f'{DAT}/ntrex_{COD[l]}.txt', encoding='utf-8').read().splitlines() for l in NAT}
        cand = [i for i, s in enumerate(T['en']) if 9 <= len(s.split()) <= 20 and all(len(T[l][i].split()) <= 26 for l in NAT)]
        sel = sorted(np.random.default_rng(7).choice(cand, 30, replace=False).tolist())
        for l in NAT:
            g = Grupo('nat_' + l, pre0, [tk('\n' + T[l][i]).input_ids[len(pre0):] for i in sel]); g.tipo = 'natural'
            r = np.random.default_rng(11)
            g.pos = [(i, int(p)) for i in range(g.n) for p in sorted(r.choice(np.arange(3, len(g.finales[i]) - 1), min(8, len(g.finales[i]) - 4), replace=False))]
            grupos.append(g)

    # ---------------- qué fichas cuentan para cada idioma
    S = [[Fi.empiezan(c[l], l) for l in IDI] for c in C]
    cuenta = [{} for _ in C]
    for i in range(N):
        for s in S[i]:
            for t in s: cuenta[i][t] = cuenta[i].get(t, 0) + 1
    Ex = [[{t for t in s if cuenta[i][t] == 1} for s in S[i]] for i in range(N)]
    for g in por.values():
        o = IDI.index(g.obj)
        sets = [[(S[i][o] - (S[i][EN] if o != EN else set())) if x == o else Ex[i][x] for x in range(9)] for i in range(N)]
        juntas = [sorted(set().union(*sets[i])) for i in range(N)]
        g.ped = pedidas(juntas)
        g.masc = torch.zeros(N, 9, g.ped.shape[1], dtype=torch.bool)
        for i in range(N):
            for x in range(9):
                for j, t in enumerate(juntas[i]): g.masc[i, x, j] = t in sets[i][x]
        g.hay = g.masc.any(-1)
        g.P_ = np.zeros((M.L + 1, N, 9), 'f4'); g.top = np.zeros((M.L + 1, N, 8), 'i4'); g.pro = np.zeros((M.L + 1, N, 8), 'f4')

    # ---------------- borrado: base ortonormal de las fichas de cada palabra en cada idioma
    rng = np.random.default_rng(20261222)
    pareja, otra = np.zeros(N, int), np.zeros(N, int)
    for i in range(N):
        while True:
            j = int(rng.integers(N))
            if j != i and all(not (S[i][x] & S[j][x]) for x in range(9)): break
        pareja[i] = j
        otra[i] = rng.choice([k for k in range(N) if k not in (i, j)])
    bor = {x.split('=')[0]: x.split('=')[1].split(',') for x in a.borrados.split(';') if x}
    R = 6
    RT = 128                                                 # borrado amplio: las palabras de los 171 conceptos a la vez
    amplio = {}
    ocupadas = set().union(*[x for si in S for x in si])
    libres = [i for i, t in enumerate(Fi.txt) if t and t.startswith(' ') and t[1:].isalpha() and t.isascii() and len(t) > 4 and i not in ocupadas]
    for l in ('es', 'en', 'fr', 'de', 'azar'):
        fs = sorted({t for c in C for t in Fi.borrables(c[l], l)}) if l != 'azar' else sorted(np.random.default_rng(5).choice(libres, 500, replace=False).tolist())
        amplio[l] = torch.linalg.svd((lente.U[fs].float() - lente.media) * lente.nf, full_matrices=False)[2][:RT]
    for gn, idis in bor.items():
        g = por[gn]; o = IDI.index(g.obj)
        g.Q, g.rango = torch.zeros(len(idis), N, R, M.d), np.zeros((len(idis), N), int)
        for x, l in enumerate(idis):
            if l.startswith('todo_'):
                g.rango[x] = RT
                continue
            for i in range(N):
                k, q = (otra[i], 'en') if l == 'azar' else (i, l)
                fs = [t for t in Fi.borrables(C[k][q], q) if q == g.obj or t not in S[i][o]]
                if not fs: continue
                B = (lente.U[fs].float() - lente.media) * lente.nf
                u, s, vt = torch.linalg.svd(B, full_matrices=False)
                r = int((s > 1e-3 * s[0]).sum())
                g.Q[x, i, :r], g.rango[x, i] = vt[:r], r
        g.idis = idis
    k85 = int(round(.85 * M.L))
    puntos = sorted({int(round(f * M.L)) for f in ((.5, .65, .75, .85, .95) if a.completo else (.75, .85, .95) if grande else (.65, .75, .85, .95))})
    capas_t = sorted({int(round(f)) for f in np.linspace((.15 if a.completo else .5) * M.L, M.L - 1, 6 if grande else a.n_capas_tras)})
    fuentes = [f for f in a.fuentes.split(',') if f in por]
    print('fichas borradas por palabra (media):', {l: round(float(por['cruc_es'].rango[x].mean()), 1) for x, l in enumerate(por['cruc_es'].idis)} if 'cruc_es' in bor else '',
          '| se suelta en', puntos, '| trasplantes en', capas_t, flush=True)

    # ---------------- qué se guarda en cada capa
    vis_i = [i for i, c in enumerate(C) if c['en'] in VISOR]
    visor, nat_top, nat_med = {}, {}, {}
    ult = lambda g: g.hs[torch.arange(g.n), g.ult]

    def en_capa(l, g):
        if g.tipo == 'palabra':
            pp, ti, tp = lente(ult(g), g.ped)
            for x in range(9): g.P_[l, :, x] = (pp * g.masc[:, x]).sum(-1).numpy()
            g.top[l], g.pro[l] = ti.numpy(), tp.numpy()
            if g.nombre == 'cruc_es':
                h = torch.cat([g.hs[i, :g.largo[i]] for i in vis_i])
                _, ti, tp = lente(h, topk=6); visor.setdefault('pistas', []).append((ti.numpy(), tp.numpy()))
        elif g.tipo == 'visor':
            h = torch.cat([g.hs[i, :g.largo[i]] for i in range(g.n)])
            _, ti, tp = lente(h, topk=6); visor.setdefault('frases', []).append((ti.numpy(), tp.numpy()))
        else:
            if l % 4 == 0 or l == M.L:
                h = torch.stack([g.hs[i, p] for i, p in g.pos])
                _, ti, tp = lente(h, topk=5)
                nat_top.setdefault(g.nombre, []).append((l, ti.numpy(), tp.numpy()))
                m = torch.stack([g.hs[i, 1:g.largo[i]].mean(0) for i in range(g.n)])
                nat_med.setdefault(g.nombre, []).append(m.half().numpy() if m.abs().max() < 6e4 else m.numpy())

    # tipo 0 borrado hasta el final · 1 borrado y soltado en la capa l · 2 trasplante · 3 cambio de concepto
    #      4 demostración: cambio de concepto con parejas elegidas (perro -> gato…), siguiendo la lente hasta el final
    con = [c['en'] for c in C]
    sig = np.arange(N); sig[[con.index(w) for w in VISOR]] = [con.index(w) for w in VISOR[1:] + VISOR[:1]]
    capa_d, demo = int(round(.8 * M.L)), []
    f_demo = [f for f in fuentes if f != 'cruc_es']
    def quita(g, h, x, i):
        h = h.clone()
        for y in x.unique().tolist():
            m = (x == y).nonzero()[:, 0]
            if g.idis[y].startswith('todo_'):
                Q = amplio[g.idis[y][5:]]
                h[m] -= (h[m] @ Q.t()) @ Q
            else:
                Q = g.Q[y, i[m]]
                h[m] -= torch.einsum('nr,nrd->nd', torch.einsum('nd,nrd->nr', h[m], Q), Q)
        return h

    def variantes(l, g):
        if g.nombre not in bor: return None
        partes = []
        todos = torch.arange(N)
        if l == 0:
            for x in range(len(g.idis)):
                partes.append((todos, quita(g, ult(g), torch.full((N,), x), todos), 0, x, 0))
        elif l in puntos and (g.nombre == 'cruc_es' or l == k85 or a.completo):
            m = (g.var['tipo'] == 0).nonzero()[:, 0]
            partes.append((g.var['de'][m], g.var['h'][m], 1, g.var['x'][m], l))
        if g.nombre == 'cruc_es' and l in capas_t:
            hA, B = ult(g), torch.tensor(pareja)
            for x, f in enumerate(fuentes):
                hs = ult(por[f])
                if f.startswith('cruc_'): partes.append((todos, hs[B], 2, x, l))
                if f != 'cruc_es': partes.append((todos, hA + hs[B] - hs, 3, x, l))
        if g.nombre == 'cruc_es' and l == capa_d:
            hA, B = ult(g), torch.tensor(sig)
            for x, f in enumerate(f_demo):
                hs = ult(por[f])
                partes.append((todos, hA + hs[B] - hs, 4, x, l))
        if not partes: return None
        lleno = lambda v, n: v.clone() if torch.is_tensor(v) else torch.full((n,), v)
        return dict(de=torch.cat([p[0] for p in partes]), h=torch.cat([p[1] for p in partes]),
                    tipo=torch.cat([lleno(p[2], len(p[0])) for p in partes]), x=torch.cat([lleno(p[3], len(p[0])) for p in partes]),
                    capa=torch.cat([lleno(p[4], len(p[0])) for p in partes]))

    VIGILA = ['en', 'azar', 'todo_en', 'todo_azar']
    por['cruc_es'].vig = np.zeros((M.L + 1, len(VIGILA), N, 9), 'f4')

    vi = torch.tensor([con.index(w) for w in VISOR])
    ped_d = pedidas([sorted(set().union(*[S[k][x] for k in (i, sig[i]) for x in (0, EN)])) for i in vi.tolist()])

    def sigue(l, g):                                         # qué lee la lente en la demostración, capa a capa
        m = (g.var['tipo'] == 4).nonzero()[:, 0].reshape(len(f_demo), N)[:, vi].reshape(-1)
        pp, ti, tp = lente(g.var['h'][m], ped_d.repeat(len(f_demo), 1), topk=1)
        fam = [[S[i][0], S[sig[i]][0] - S[i][0], S[sig[i]][EN] - S[sig[i]][0]] for i in vi.tolist()] * len(f_demo)
        ids = ped_d.repeat(len(f_demo), 1)
        P3 = np.array([[sum(float(pp[r, j]) for j in range(ids.shape[1]) if int(ids[r, j]) in s) for s in fam[r]] for r in range(len(ids))])
        demo.append((l, ti[:, 0].numpy().reshape(len(f_demo), -1), tp[:, 0].numpy().reshape(len(f_demo), -1), P3.reshape(len(f_demo), -1, 3)))

    def retoca(l, g):
        if g.nombre == 'cruc_es' and l > capa_d: sigue(l, g)
        m = (g.var['tipo'] == 0).nonzero()[:, 0]
        g.var['h'][m] = quita(g, g.var['h'][m], g.var['x'][m], g.var['de'][m])
        if g.nombre == 'cruc_es' and (l % 2 == 0 or l >= .6 * M.L):
            for j, v in enumerate(VIGILA):
                k = ((g.var['tipo'] == 0) & (g.var['x'] == g.idis.index(v))).nonzero()[:, 0]
                pp, _, _ = lente(g.var['h'][k], g.ped)
                for x in range(9): g.vig[l, j, :, x] = (pp * g.masc[:, x]).sum(-1).numpy()

    tc = time.time()
    seguro, desde = a.salida + '.seguro', 0                  # copia de seguridad cada 6 capas en los modelos grandes
    CAMPOS = ('hp', 'hs', 'var', 'P_', 'top', 'pro', 'vig')
    if os.path.exists(seguro):
        c = torch.load(seguro, weights_only=False)
        desde, demo[:] = c['l'], c['demo']; visor.update(c['visor'])
        for g, v in zip(grupos, c['g']): g.__dict__.update(v)
        print('sigue desde la capa', desde, flush=True)

    def punto(l):
        if grande and l and l % 6 == 0 and l < M.L:
            torch.save(dict(l=l, demo=demo, visor=visor, g=[{k: g.__dict__[k] for k in CAMPOS if k in g.__dict__} for g in grupos]), seguro + '.tmp')
            os.replace(seguro + '.tmp', seguro)

    M.recorre(grupos, en_capa, variantes, retoca=retoca, punto=punto, desde=desde,
              aviso=lambda l, tcarga, tcal: print(f'capa {l}/{M.L}  espera {tcarga:.1f} s  cálculo {tcal:.1f} s  total {time.time() - tc:.0f} s', flush=True) if (l % 8 == 0 or M.L > 40) else None)

    # ---------------- resultado
    out = dict(repo=a.repo, commit=P.commit, idiomas=IDI, conceptos=[c['en'] for c in C], grupos=list(por), pareja=pareja, otra=otra, capas=M.L, ancho=M.d, vocab=V,
               puntos=puntos, capas_t=capas_t, fuentes=fuentes, demo_capa=capa_d, demo_fuentes=f_demo, demo_A=[con[i] for i in vi.tolist()], demo_B=[con[sig[i]] for i in vi.tolist()],
               demo_capas=[d[0] for d in demo], demo_top=np.stack([d[1] for d in demo]).astype('i4'), demo_pro=np.stack([d[2] for d in demo]).astype('f4'), demo_P=np.stack([d[3] for d in demo]).astype('f4'), txt=np.array([s or '' for s in Fi.txt]), vis_conceptos=vis_i)
    for k, v in visor.items():
        out[f'vis_top|{k}'], out[f'vis_pro|{k}'] = np.stack([x[0] for x in v]).astype('i4'), np.stack([x[1] for x in v]).astype('f4')
    out['vis_ids|pistas'] = np.concatenate([por['cruc_es'].finales[i] for i in vis_i]); out['vis_largo|pistas'] = [len(por['cruc_es'].finales[i]) for i in vis_i]
    gf = next(g for g in grupos if g.nombre == 'frases')
    out['vis_ids|frases'] = np.concatenate(gf.finales); out['vis_largo|frases'] = [len(f) for f in gf.finales]
    for k in nat_top:
        out[f'nat_capa|{k}'] = [x[0] for x in nat_top[k]]; out[f'nat_top|{k}'] = np.stack([x[1] for x in nat_top[k]]).astype('i4')
        out[f'nat_pro|{k}'] = np.stack([x[2] for x in nat_top[k]]).astype('f4'); out[f'nat_med|{k}'] = np.stack(nat_med[k])
        g = next(g for g in grupos if g.nombre == k); out[f'nat_pos|{k}'] = np.array(g.pos); out[f'nat_sig|{k}'] = np.array([g.finales[i][p + 1] for i, p in g.pos])
    for g in por.values():
        out.update({f'P|{g.nombre}': g.P_, f'top|{g.nombre}': g.top, f'pro|{g.nombre}': g.pro, f'hay|{g.nombre}': g.hay.numpy()})
    np.savez_compressed(a.salida, **out)                    # por si algo falla después
    for g in por.values():
        k, o = g.nombre, IDI.index(g.obj)
        out[f'P|{k}'], out[f'top|{k}'], out[f'pro|{k}'], out[f'hay|{k}'] = g.P_, g.top, g.pro, g.hay.numpy()
        ac = np.array([g.top[-1][i, 0] in S[i][o] for i in range(N)]); out[f'acierto|{k}'] = ac
        print(f'{k:8s} aciertos {ac.mean():.0%}', flush=True)
        if g.var is None: continue
        de, tipo, xs = g.var['de'], g.var['tipo'].numpy(), g.var['x'].numpy()
        # conjuntos: A y B en el idioma de salida, A y B en inglés, B en el idioma de la fuente
        lf = [IDI.index(por[f].obj) for f in fuentes]
        fam = [[sorted(S[i][o] - S[pareja[i]][o]) for i in range(N)], [sorted(S[pareja[i]][o]) for i in range(N)],
               [sorted(S[i][EN] - S[i][o]) for i in range(N)], [sorted(S[pareja[i]][EN] - S[pareja[i]][o]) for i in range(N)],
               [sorted(S[pareja[i]][IDI.index('eu')] - S[pareja[i]][o]) for i in range(N)]]
        pp = [pedidas(x) for x in fam]; cor = np.cumsum([0] + [x.shape[1] for x in pp])
        cols, tops = [], []
        for t in range(0, len(de), 4096):
            d = de[t:t + 4096]
            q, ti, _ = lente(g.var['h'][t:t + 4096], torch.cat([x[d] for x in pp], 1), topk=1)
            cols.append(torch.stack([q[:, cor[j]:cor[j + 1]].sum(-1) for j in range(5)], 1).numpy()); tops.append(ti[:, 0].numpy())
        top = np.concatenate(tops); d = de.numpy()
        es = lambda x, B: np.array([top[j] in S[pareja[d[j]] if B else d[j]][x] for j in range(len(d))])
        out[f'cir|{k}'] = np.stack([tipo, xs, g.var['capa'].numpy(), d], 1).astype('i4')
        out[f'cirP|{k}'] = np.concatenate(cols).astype('f4')
        out[f'cirR|{k}'] = np.stack([es(o, 0), es(o, 1), es(EN, 0), es(EN, 1), es(IDI.index('eu'), 1)], 1)
        out[f'cirtop|{k}'] = top.astype('i4'); out[f'bor_idiomas|{k}'] = g.idis; out[f'rango|{k}'] = g.rango
        if hasattr(g, 'vig'): out[f'vig|{k}'], out['vigila'] = g.vig, VIGILA
    np.savez_compressed(a.salida, **out)
    if os.path.exists(seguro): os.remove(seguro)
    print(f'guardado {a.salida}; total {time.time() - t0:.0f} s', flush=True)


if __name__ == '__main__':
    main()
