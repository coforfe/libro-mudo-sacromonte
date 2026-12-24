"""Una receta para inventar un texto como el del Libro Mudo, para la prueba 29. No se ejecuta solo.

Quien escribe tiene unos signos preferidos, unas costumbres sobre qué signo sigue a cuál y una memoria corta. Hace «palabras»: casi siempre retoma una de las
últimas, a veces con un cambio, y otras veces inventa una nueva. Los puntos se ponen según la forma y se copian con la palabra. Al cambiar de cara
cambian un poco los signos preferidos y se olvida parte de lo escrito."""
import numpy as np

LIMITES = {"costumbre": (0.2, 1.8), "evita_repetir": (0.0, 2.5), "nueva": (0.05, 0.95), "cambio": (0.05, 0.9), "memoria": (np.log(5), np.log(300)),
           "deriva": (0.0, 1.2), "olvido": (0.0, 1.0), "puntos_nuevos": (0.0, 1.0)}
NOMBRES = tuple(LIMITES)
FIJOS = {"receta completa": {}, "sin copiar palabras": {"nueva": 1.0}, "sin cambiar de cara a cara": {"deriva": 0.0, "olvido": 0.0}, "puntos sin copiar": {"puntos_nuevos": 1.0}}


def sortear(rng, version="receta completa"):
    q = {k: float(rng.uniform(*LIMITES[k])) for k in NOMBRES}
    return [FIJOS[version].get(k, q[k]) for k in NOMBRES]


def mover(par, rng, version="receta completa", paso=0.08):
    out = []
    for k, v in zip(NOMBRES, par):
        a, b = LIMITES[k]
        out.append(FIJOS[version].get(k, float(np.clip(v + paso * (b - a) * rng.normal(), a, b))))
    return out


def escribir(par, largos, p, puntos, rng):
    """largos: signos de cada cara. p: frecuencia de cada forma. puntos[f]: (maneras, frecuencias) de esa forma. Devuelve [(forma, puntos)] por cara."""
    c, k = dict(zip(NOMBRES, par)), len(p)
    M = c["costumbre"] * rng.normal(size=(k, k))
    M[np.diag_indices(k)] -= c["evita_repetir"]
    memoria, dichas, caras = int(np.exp(c["memoria"])), [], []

    def poner(f):
        m, q = puntos[f]
        return m[int(rng.choice(len(m), p=q))]
    for n in largos:
        pc = p * np.exp(c["deriva"] * rng.normal(size=k))
        pc /= pc.sum()
        A = np.cumsum(pc * np.exp(M), axis=1)

        def sigue(f):
            return int(np.searchsorted(A[f], rng.random() * A[f, -1]))

        def nueva():
            w = [int(rng.choice(k, p=pc))]
            while len(w) < min(8, 1 + rng.poisson(3.4)):
                w.append(sigue(w[-1]))
            return [(f, poner(f)) for f in w]
        dichas = [w for w in dichas if rng.random() > c["olvido"]]
        cara = []
        while len(cara) < n:
            if not dichas or rng.random() < c["nueva"]:
                w = nueva()
            else:
                w = [(f, poner(f) if rng.random() < c["puntos_nuevos"] else d) for f, d in dichas[int(rng.integers(max(0, len(dichas) - memoria), len(dichas)))]]
                if rng.random() < c["cambio"]:
                    i, que = int(rng.integers(len(w))), rng.random()
                    f = sigue(w[i - 1][0]) if i else int(rng.choice(k, p=pc))
                    if que < 0.5:
                        w[i] = (f, poner(f))
                    elif que < 0.75 and len(w) > 2:
                        del w[i]
                    else:
                        w.insert(i, (f, poner(f)))
            dichas.append(w)
            cara += w
        caras.append(cara[:n])
    return caras
