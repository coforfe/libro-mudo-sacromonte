"""La receta de la prueba 29, sin cambiar lo que copia, escrita en renglones. Para las pruebas 54 y 55. No se ejecuta solo.

Es la misma que receta.escribir con «cambio» 0, pero guarda dónde empieza cada palabra."""
import numpy as np

import receta


def palabras(par, largos, p, rng):
    """Por cara, la lista de palabras (índices de forma) hasta pasar de los signos pedidos."""
    c, k = dict(zip(receta.NOMBRES, par)), len(p)
    M = c["costumbre"] * rng.normal(size=(k, k))
    M[np.diag_indices(k)] -= c["evita_repetir"]
    memoria, dichas, caras = int(np.exp(c["memoria"])), [], []
    for n in largos:
        pc = p * np.exp(c["deriva"] * rng.normal(size=k))
        pc /= pc.sum()
        A = np.cumsum(pc * np.exp(M), axis=1)
        dichas, cara = [w for w in dichas if rng.random() > c["olvido"]], []
        while sum(map(len, cara)) < n:
            if not dichas or rng.random() < c["nueva"]:
                w = [int(rng.choice(k, p=pc))]
                while len(w) < min(8, 1 + rng.poisson(3.4)):
                    w.append(int(np.searchsorted(A[w[-1]], rng.random() * A[w[-1], -1])))
            else:
                w = dichas[int(rng.integers(max(0, len(dichas) - memoria), len(dichas)))]
            dichas.append(w)
            cara.append(w)
        caras.append(cara)
    return caras


def renglones(par, caras_rs, formas, p, rng, enteras=True):
    """(renglones, principios de palabra) por cara, con los largos del libro. Con «enteras», ningún renglón parte una palabra."""
    out = []
    for rs, ws in zip(caras_rs, palabras(par, [sum(map(len, rs)) + 60 for rs in caras_rs], p, rng)):
        filas, marcas = [], []
        if enteras:
            w = iter(ws)
            for r in rs:
                f, v = [], []
                while len(f) < len(r) - 2:
                    u = next(w)
                    f += u
                    v += [True] + [False] * (len(u) - 1)
                filas.append([formas[q] for q in f]), marcas.append(v)
        else:
            x = [(formas[q], i == 0) for u in ws for i, q in enumerate(u)]
            k = 0
            for r in rs:
                filas.append([a for a, _ in x[k:k + len(r)]]), marcas.append([b for _, b in x[k:k + len(r)]])
                k += len(r)
        out.append((filas, marcas))
    return out
