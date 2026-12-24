"""Prueba 56: ¿en qué orden van las dos caras de cada lámina?

Uso:
  python3 -I analisis/prueba_dos_caras.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_dos_caras.py . comprobar

Si el texto cambia poco a poco, las caras grabadas seguidas compartirán más secuencias. Con las láminas en el orden conocido, hay 32 maneras de poner las dos caras de las cinco
láminas que las tienen. Los editores ponen primero la cara a; la numeración por folios, leída al revés para que coincidan las láminas, pone primero la b en cuatro de las cinco.
Se mira cuál de las dos ordena mejor el texto, y si alguna mejora a casi todas las demás.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path

import numpy as np

SEED = 20270056
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_laminas as lam  # noqa: E402
from secuencias import CARAS, cadenas, como_el_trazado, con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

voc, pr, receta, RES, BASE, TEXTOS = lam.voc, lam.pr, lam.receta, lam.RES, "prueba_dos_caras", 200
ORDENES = {"el de los editores": ("3b", "4a", "4b", "5a", "5b", "6a", "6b", "7a", "7b", "8a", "8b"),
           "el de los folios": ("7b", "7a", "8a", "8b", "6a", "6b", "5a", "5b", "4a", "4b", "3b")}
CASOS = (*ORDENES, "caras de cada lámina al azar")


def maneras(o):
    """Las 32 maneras de poner las dos caras de cada lámina, sin mover las láminas."""
    grupos = [[c for c in o if c[0] == l] for l in dict.fromkeys(c[0] for c in o)]
    return [tuple(c for g in q for c in g) for q in product(*[(g, g[::-1]) if len(g) > 1 else (g,) for g in grupos])]


MANERAS = {n: maneras(o) for n, o in ORDENES.items()}


def medir(d):
    """Por orden: (correlación entre parecido y distancia, parte de las 32 maneras que ordenan igual o mejor)."""
    L = sorted(d)
    T, n = [voc.ternas(d[c]) for c in L], len(L)
    S, P = np.zeros((n, n)), np.zeros((n, n))
    for i in range(n):
        for j in range(i):
            S[i, j], P[i, j] = voc.comparten(T[i], T[j])
    S, P, a = S + S.T, P + P.T, np.ones(n)
    for _ in range(300):
        a = np.sqrt(a * (S.sum(1) + 1) / (P * a).sum(1))
    E = P * np.outer(a, a)
    i, j = np.triu_indices(n, 1)
    m, w = np.log((S + 1) / (E + 1))[i, j], (E + 1)[i, j]
    w = w / w.sum()
    m = m - (w * m).sum()
    out, todas = [], {}
    for o, M in MANERAS.items():
        r = []
        for q in M:
            pos = np.array([q.index(c) for c in L])
            x = np.log(np.abs(pos[i] - pos[j]))      # lo que más cuenta son las caras vecinas
            x = x - (w * x).sum()
            r.append(float((w * x * m).sum() / np.sqrt((w * x * x).sum() * (w * m * m).sum() + 1e-12)))
        r = np.array(r)
        out += [float(r[0]), float((r <= r[0] + 1e-12).mean())]
        todas[o] = r
    return out, todas


def control(t):
    L, caras_rs, ajustes, caso, i = t
    rng = np.random.default_rng([SEED, caso, i])
    orden = list(ORDENES.values())[caso] if caso < 2 else MANERAS[list(ORDENES)[i % 2]][int(rng.integers(32))]
    largos = [sum(map(len, caras_rs[c])) for c in orden]
    formas, p, puntos = pr.datos(L)
    fijo = {"cambio": 0.0, "olvido": 0.0, "deriva": 0.0, "memoria": float(rng.uniform(np.log(15), np.log(150)))}
    par = [fijo.get(k, v) for k, v in zip(receta.NOMBRES, ajustes[int(rng.integers(len(ajustes)))])]
    caras = [[formas[f] for f, _ in c] for c in receta.escribir(par, largos, p, puntos, rng)]
    y, k, out = con_errores([x for c in caras for x in c], rng, 0.10), 0, {}
    for c, n in zip(orden, largos):
        out[c] = como_el_trazado(list(y[k:k + n]), caras_rs[c])
        k += n
    return medir(out)[0]


def calibrar():
    L, caras_rs = pr.libro(), cadenas(RES, tuple(CARAS))
    Z = np.load(pr.BANCO_NPZ)
    v = np.array(pr.medir(L, np.random.default_rng(pr.SEED)))
    o = np.argsort((np.clip((Z["X"] - v) / pr.escala(Z["X"])[1], -6, 6) ** 2).sum(1))[:pr.ELEGIDOS]
    ajustes = [list(map(float, Z["P"][q])) for q in o]
    with ProcessPoolExecutor(8) as ex:
        X = np.array(list(ex.map(control, [(L, caras_rs, ajustes, c, i) for c in range(3) for i in range(TEXTOS)], chunksize=10))).reshape(3, TEXTOS, 4)
    filas = [[c, TEXTOS, *(round(float((X[j, :, q] <= .0625 + 1e-9).mean()), 2) for q in (1, 3)), round(float((X[j, :, 0] < X[j, :, 2]).mean()), 2)] for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_controles.csv", ["control", "correlacion_editores", "p_editores", "correlacion_folios", "p_folios"], [[CASOS[j], *(round(float(q), 4) for q in x)] for j in range(3) for x in X[j]])
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "textos", *(f"{o}, entre los dos mejores de 32" for o in ORDENES), "prefiere el de los editores"], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 56, "semilla": SEED,
        "medida_principal": "correlación entre lo que comparten dos caras y lo lejos que están, en cada orden, frente a las 32 maneras de poner las dos caras de cada lámina",
        "controles": {f[0]: f[2:] for f in filas},
        "predicciones": {
            "P1": "alguno de los dos órdenes está entre los dos mejores de sus 32 maneras",
            "P2": "el de los folios ordena mejor que el de los editores",
            "P3": "el orden preferido no cambia al quitar 3b",
        },
        "que_la_refutaria": "que ninguno de los dos mejore a la mayoría de las otras maneras de poner las caras",
        "limite_conocido": "8b tiene solo cuatro renglones; y no se sabe si se empezó por un extremo o por el otro",
        "ya_visto": "las pruebas 44 y 48: parecido entre láminas y entre las dos caras de cada una; no el de cada cara con las de la lámina vecina",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    d = cadenas(RES, tuple(CARAS))
    con, todas = medir(d)
    for o in ORDENES:
        MANERAS[o] = maneras([c for c in ORDENES[o] if c != "3b"])
    sin, _ = medir({c: r for c, r in d.items() if c != "3b"})
    filas = [[n, o, round(v[2 * q], 3), round(v[2 * q + 1], 4)] for n, v in (("once caras", con), ("sin 3b", sin)) for q, o in enumerate(ORDENES)]
    guardar(RES / f"{BASE}.csv", ["caras", "orden", "correlacion", "parte de las 32 maneras igual o mejor"], filas)
    M = {n: maneras(o) for n, o in ORDENES.items()}
    guardar(RES / f"{BASE}_maneras.csv", ["orden de las láminas", "caras", "correlacion"], [[o, " ".join(M[o][q]), round(float(todas[o][q]), 3)] for o in ORDENES for q in np.argsort(todas[o], kind="stable")])
    ver = {"P1": min(con[1], con[3]) <= .0625, "P2": con[2] < con[0], "P3": (con[2] < con[0]) == (sin[2] < sin[0])}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
