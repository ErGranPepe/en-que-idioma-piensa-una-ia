"""Segunda cuenta del estudio 3, escrita aparte de mezclas.py y sin usar nada suyo: concepto a concepto, con bucles.
Comprueba lo que pierde cada modelo sin la palabra inglesa (crucigrama, 95 %), el contraste 90-10 / 50-50 y el de tamaño.
uso: python3 mezclas_doble.py"""
import math, random
import numpy as np

CARPETA = '/home/claude/idioma/salida/'


def logodds(p):
    p = min(max(float(p), 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))


def cargar(nombre, tarea='cruc_es', caso='en', hondo=True):
    """{concepto: (pérdida, ventaja de partida)} con los conceptos que acierta y en los que se borra algo."""
    R = np.load(f'{CARPETA}mez_{nombre}.npz', allow_pickle=True)
    t = '|' + tarea; casos = list(map(str, R['casos' + t])); xi = casos.index(caso)
    capa = max(R['suelta']) if hondo else min(R['suelta'])
    sale = {}
    for k in range(len(R['x' + t])):
        if int(R['x' + t][k]) != xi or int(R['capa' + t][k]) != capa: continue
        c = int(R['de' + t][k])
        if not bool(R['acierto' + t][c]) or int(R['rango' + t][xi][c]) == 0: continue
        antes = logodds(R['pbase' + t][c]); despues = logodds(R['p' + t][k])
        sale[c] = (antes - despues, antes)
    return sale


def media(xs): return sum(xs) / len(xs)


def intervalo(dif, veces=20000, semilla=7):
    r = random.Random(semilla); n = len(dif); ms = sorted(media([dif[r.randrange(n)] for _ in range(n)]) for _ in range(veces))
    return round(media(dif), 3), round(ms[int(.025 * veces)], 3), round(ms[int(.975 * veces) - 1], 3), n


if __name__ == '__main__':
    import os
    hay = [m for m in ('en', '9010', '8020', '7030', '6040', '5050', '9b8020', '9b6040') if os.path.exists(f'{CARPETA}mez_{m}.npz')]
    T = {m: cargar(m) for m in hay}
    for m in hay:
        if len(T[m]) >= 15:
            pe = [v[0] for v in T[m].values()]
            print(f'{m:7s} n {len(pe):3d}  pierde {media(pe):.3f}  se divide entre {math.exp(media(pe)):.2f}  parte {media([v[1] for v in T[m].values()]):.2f}')
    def contraste(a, b):
        c = sorted(set(T[a]) & set(T[b]))
        return intervalo([T[a][i][0] - T[b][i][0] for i in c])     # positivo: a pierde más que b
    if '9010' in T and '5050' in T: print('la 90-10 pierde más que la 50-50:', contraste('9010', '5050'))
    for g, p in (('9b8020', '8020'), ('9b6040', '6040')):
        if g in T and p in T: print(f'la de 2B pierde más que la de 9B ({p}):', contraste(p, g))
    if '5050' in T:
        F = cargar('5050', caso='fr'); c = sorted(set(T['5050']) & set(F)); print('en la 50-50, la inglesa hace más daño que la francesa:', intervalo([T['5050'][i][0] - F[i][0] for i in c]))
