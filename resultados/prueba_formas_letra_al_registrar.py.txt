"""Prueba 87: ¿son algunos signos formas de una misma letra según su lugar en la palabra, como en árabe?

Uso:
  python3 -I analisis/prueba_formas_letra.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_formas_letra.py . comprobar

En árabe, una letra cambia de forma según se una o no a la anterior y a la siguiente. Eso obliga a los vecinos: tras una forma que se une viene siempre otra unida por ese lado. No hace falta saber dónde empiezan las
palabras: basta buscar si los signos se reparten en dos clases por la derecha y dos por la izquierda que casen entre sí. Las clases se aprenden en la mitad de los renglones y se miden en la otra mitad, y al revés.
La medida es la información, en bits, entre la clase de un signo y la del siguiente.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270087
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import textos_renglones as tr  # noqa: E402
from orden import textos  # noqa: E402
from secuencias import con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS, SALIDAS = ROOT / "resultados", "prueba_formas_letra", 100, 12
CASOS = ("árabe, formas según la posición", "árabe, solo la mitad de las letras cambian de forma", "árabe, letras", "castellano, letras", "receta", "texto real con los signos del libro")
MEDIDAS = ("información entre las clases, en bits", "uniones que casan")
_T = {}


def fuentes():
    if not _T:
        t = textos(ROOT)
        f = t["árabe, formas según posición, sin puntos"]
        cu, n = np.unique([s[0] for s in f], return_counts=True)
        cambian = set(cu[np.argsort(-n, kind="stable")][::2].tolist())       # una letra sí y otra no, de más a menos usada
        _T.update({CASOS[0]: f, CASOS[1]: [s if s[0] in cambian else s[0] for s in f], CASOS[2]: t["árabe, letras sin puntos"], CASOS[3]: t["castellano, letras"]})
    return _T


def parejas(rs, tabla):
    k = len(tabla)
    N = np.zeros((k, k))
    for r in rs:
        for a, b in zip(r, r[1:]):
            if a is not None and b is not None:
                N[tabla[a], tabla[b]] += 1
    return N


def bits(T):
    p = T / T.sum()
    e = p.sum(1, keepdims=True) @ p.sum(0, keepdims=True)
    q = p > 0
    return float((p[q] * np.log2(p[q] / e[q])).sum())


def clases(N, rng):
    """Dos clases de signos por su derecha y dos por su izquierda, las que más información dan entre vecinos."""
    k, mejor = len(N), (-1.0, None, None)
    for _ in range(SALIDAS):
        D, I = rng.integers(0, 2, k), rng.integers(0, 2, k)
        for _ in range(40):
            antes = (D.copy(), I.copy())
            for lado in (0, 1):
                M, otro = (N, I) if lado == 0 else (N.T, D)
                yo = D if lado == 0 else I
                V = np.stack([M[:, otro == c].sum(1) for c in (0, 1)], 1)                     # veces de cada signo con cada clase del otro lado
                G = np.stack([V[yo == c].sum(0) for c in (0, 1)]) + 0.5
                L = np.log(G / G.sum(1, keepdims=True))
                nuevo = (V @ L.T).argmax(1)
                if lado == 0:
                    D = nuevo
                else:
                    I = nuevo
            if (antes[0] == D).all() and (antes[1] == I).all():
                break
        v = bits(tabla22(N, D, I) + 1e-9)
        if v > mejor[0]:
            mejor = (v, D, I)
    return mejor[1:]


def tabla22(N, D, I):
    return np.array([[N[np.ix_(D == a, I == b)].sum() for b in (0, 1)] for a in (0, 1)])


def medir(caras, rng):
    rs = [r for c in caras for r in c]
    tabla = {s: i for i, s in enumerate(sorted({s for r in rs for s in r if s is not None}, key=str))}
    N, T = [parejas(rs[q::2], tabla) for q in (0, 1)], np.zeros((2, 2))
    for q in (0, 1):
        t = tabla22(N[1 - q], *clases(N[q], rng))
        T += t if t.trace() >= t.sum() / 2 else t[:, ::-1]
    return [bits(T + 1e-9), float(T.trace() / T.sum())]


def control(t):
    L, d, A, caso, i = t
    rng = np.random.default_rng([SEED, caso, i])
    if caso >= 4:
        x = tr.texto((L, d, A[caso - 4][i], caso - 4, i), SEED)
    else:
        s, n, x, k = fuentes()[CASOS[caso]], sum(len(r) for c in L for r in c), [], 0
        j = int(rng.integers(0, len(s) - n))
        y = con_errores(s[j:j + n], rng, 0.10)
        for c in L:
            x.append([])
            for r in c:
                x[-1].append([None if q is None else y[k + a] for a, q in enumerate(r)])
                k += len(r)
    return medir(x, rng)


def calibrar():
    L, d, A = tr.libro(), tr.pr.libro(), tr.mod.ren.ajustados.ajustes()
    A = (A[0], A[2])
    with ProcessPoolExecutor(5) as ex:
        X = np.array(list(ex.map(control, [(L, d, A, c, i) for c in range(len(CASOS)) for i in range(TEXTOS)], chunksize=5))).reshape(len(CASOS), TEXTOS, 2)
    filas = [[c, TEXTOS, *(" a ".join(f"{u:.3f}" for u in np.percentile(x[:, q], [5, 50, 95])) for q in (0, 1))] for c, x in zip(CASOS, X)]
    guardar(RES / f"{BASE}_calibracion.csv", ["texto", "textos", *MEDIDAS], filas)
    guardar(RES / f"{BASE}_controles.csv", ["texto", *MEDIDAS], [[c, *(round(v, 5) for v in f)] for c, x in zip(CASOS, X) for f in x.tolist()])
    for f in filas:
        print(*f, sep=" | ")


def predecir():
    import csv
    with (RES / f"{BASE}_calibracion.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    pred = {
        "prueba": 87, "semilla": SEED,
        "medida_principal": "información, en bits, entre la clase de un signo por su derecha y la del siguiente por su izquierda, medida en renglones no usados para aprender las clases",
        "controles": {f[0]: f[2:] for f in F},
        "predicciones": {
            "P1": "el libro queda por debajo del 5 % de los textos árabes con formas según la posición",
            "P2": "queda también por debajo del 5 % de los que cambian de forma solo la mitad de las letras",
            "P3": "no supera al 95 % de los textos de la receta: no hay dos clases que casen más de lo que da un invento",
        },
        "que_la_refutaria": "que el libro quede entre los textos árabes con formas, y por encima de la receta",
        "limite_conocido": "solo ve formas que dependan de unirse por los dos lados, como en árabe; unas pocas letras con forma final propia, como en hebreo, pasarían sin verse",
        "ya_visto": "el orden entre vecinos (pruebas 4 y 6) y que la cola informa sobre ellos (79); no estas clases",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    import csv
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    X = {c: np.array([[float(v) for v in f[1:]] for f in F if f[0] == c]) for c in CASOS}
    L, casos = tr.libro(), []
    for n, x in (("todo", L), *((f"sin {c}", L[:i] + L[i + 1:]) for i, c in enumerate(tr.ORDEN))):
        # Varias salidas de la búsqueda, para que no dependa de una
        v = np.median([medir(x, np.random.default_rng([SEED, 9, q])) for q in range(9)], 0)
        casos.append([n, round(float(v[0]), 4), round(float(v[1]), 3), *(round(float((X[c][:, 0] <= v[0]).mean()), 2) for c in CASOS)])
    guardar(RES / f"{BASE}.csv", ["libro", *MEDIDAS, *(f"textos con menos información: {c}" for c in CASOS)], casos)
    # Qué signos caen en cada clase, con todo el libro: ¿son los que llevan cola?
    rs = [r for c in L for r in c]
    sig = sorted({s for r in rs for s in r if s is not None}, key=str)
    N = parejas(rs, {s: i for i, s in enumerate(sig)})
    D, I = clases(N, np.random.default_rng(SEED))
    guardar(RES / f"{BASE}_clases.csv", ["cuerpo", "cola", "veces", "clase por la derecha", "clase por la izquierda"], [[*s, int(max(N[i].sum(), N[:, i].sum())), int(D[i]), int(I[i])] for i, s in enumerate(sig)])
    c = casos[0]
    ver = {"P1": c[3] <= .05, "P2": c[4] <= .05, "P3": c[7] <= .95}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in casos:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": lambda: (calibrar(), predecir()), "comprobar": comprobar}[sys.argv[2]]()
