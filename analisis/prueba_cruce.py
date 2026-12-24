"""Prueba 49: ¿cruzan los trozos repetidos de un renglón a otro?

Uso:
  python3 -I analisis/prueba_cruce.py . calibrar     # solo textos de control, hechos como los de la prueba 47
  python3 -I analisis/prueba_cruce.py . comprobar

Se unen los renglones en los dos sentidos y se toman las secuencias de tres signos que quedan a caballo de la unión. Se mira cuántas aparecen también dentro de algún
renglón, y se sitúa ese número entre dos referencias: unir renglones al azar de la misma cara (0) y las secuencias de dentro de los renglones (1). Si el texto sigue sin
cuidar el final del renglón, en el sentido correcto saldrá cerca de 1; si los renglones acaban en final de palabra, bajo en los dos.
"""
import csv
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270049
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_sentido_union as sen  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from transcripcion import guardar  # noqa: E402

pr, RES, BASE, TEXTOS, VECES, CASOS = sen.pr, sen.RES, "prueba_cruce", 200, 2000, sen.CASOS
sen.SEED = SEED
MEDIDAS = ("cruce, de izquierda a derecha", "cruce, de derecha a izquierda")


def medir(caras, rng):
    """[cruce en cada sentido], [p de cada uno frente a renglones al azar]"""
    n = Counter(tuple(r[i:i + 3]) for rs in caras for r in rs for i in range(len(r) - 2) if None not in r[i:i + 3])
    dentro = sum(k for k in n.values() if k > 1) / sum(n.values())
    out, ps = [], []
    for sentido in (1, -1):
        real, nulo, cuantos = 0.0, np.zeros(VECES), 0
        for rs in caras:
            m = len(rs)

            def junta(a, b):      # sigue siempre de izquierda a derecha en la lámina
                return [tuple(a[-2:] + b[:1]), tuple(a[-1:] + b[:2])]
            M, V = np.zeros((m, m)), np.zeros((m, m))
            for i in range(m):
                for j in range(m):
                    q = [t for t in (junta(rs[i], rs[j]) if sentido == 1 else junta(rs[j], rs[i])) if len(t) == 3 and None not in t]
                    M[i, j], V[i, j] = sum(n[t] > 0 for t in q), len(q)
            i = np.arange(m - 1)
            real, cuantos = real + M[i, i + 1].sum(), cuantos + V[i, i + 1].sum()
            fuera = ~np.eye(m, dtype=bool)
            tasa = np.where(V > 0, M / np.maximum(V, 1), M[fuera].sum() / max(V[fuera].sum(), 1))
            o = np.argsort(rng.random((VECES, m)), axis=1)
            # Al azar, con el mismo número de secuencias utilizables en cada unión
            nulo += (tasa[o[:, :-1], o[:, 1:]] * V[i, i + 1]).sum(1)
        r, z = real / cuantos, nulo / cuantos
        out.append(float((r - z.mean()) / (dentro - z.mean() + 1e-9)))
        ps.append(float((1 + (z >= r - 1e-12).sum()) / (VECES + 1)))
    return out, ps


sen.medir = medir


def calibrar():
    caras_rs, L = sen.libro(), pr.libro()
    Z = np.load(pr.BANCO_NPZ)
    v = np.array(pr.medir(L, np.random.default_rng(pr.SEED)))
    o = np.argsort((np.clip((Z["X"] - v) / pr.escala(Z["X"])[1], -6, 6) ** 2).sum(1))[:pr.ELEGIDOS]
    ajustes = [list(map(float, Z["P"][q])) for q in o]
    with ProcessPoolExecutor(8) as ex:
        X = np.array(list(ex.map(sen.control, [(caras_rs, L, ajustes, c, i) for c in range(3) for i in range(TEXTOS)], chunksize=5)))
    g, voto = np.repeat(range(3), TEXTOS), np.zeros(len(X), int)
    for k in range(5):
        dentro = np.tile(np.arange(TEXTOS) // 2 % 5 != k, 3)
        voto[~dentro] = regla(X[dentro], g[dentro])(X[~dentro]).argmax(1)
    fuente = np.tile(np.arange(TEXTOS) % 2, 3)
    guardar(RES / f"{BASE}_controles.csv", ["control", *MEDIDAS], [[CASOS[j], *(round(float(q), 4) for q in x)] for j, x in zip(g, X)])
    filas = []
    for j, c in enumerate(CASOS):
        for f in ((0, 1) if j < 2 else (0,)):
            w = (g == j) & ((fuente == f) | (j == 2))
            filas.append([c, sen.FUENTES[f], int(w.sum()), *(" a ".join(f"{u:.2f}" for u in np.percentile(X[w][:, q], [5, 50, 95])) for q in range(2)), *(round(float((voto[w] == h).mean()), 2) for h in range(3))])
            print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "fuente", "textos", *MEDIDAS, *(f"asignado a: {c}" for c in CASOS)], filas)
    pred = {
        "prueba": 49, "semilla": SEED,
        "medida_principal": "secuencias a caballo de dos renglones que aparecen también dentro de alguno: 0, como al unir renglones al azar; 1, como dentro de un renglón",
        "acierto_en_controles": {f"{f[0]}, {f[1]}": f[5 + CASOS.index(f[0])] for f in filas},
        "predicciones": {
            "P1": "de derecha a izquierda, los trozos cruzan más que uniendo renglones al azar: p de 0.05 o menos",
            "P2": "de izquierda a derecha, no: p de más de 0.05",
            "P3": "cruzan más de derecha a izquierda que de izquierda a derecha",
        },
        "que_la_refutaria": "que no crucen en ningún sentido: los renglones acabarían en final de palabra",
        "limite_conocido": "hay unas 90 uniones; no se cuentan los signos en que no coinciden las dos lecturas",
        "ya_visto": "la prueba 45. Esta se selló sin conocer el resultado de la 47",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.DictReader(h))
    X, g = np.array([[float(f[m]) for m in MEDIDAS] for f in F]), np.array([CASOS.index(f["control"]) for f in F])
    x, p = medir(sen.libro(), np.random.default_rng(SEED))
    voto = regla(X, g)(x)[0]
    filas = [[m, round(x[q], 2), round(p[q], 4), *(" a ".join(f"{u:.2f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for j in range(3))] for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}.csv", ["medida", "libro", "p", *CASOS], filas)
    guardar(RES / f"{BASE}_votos.csv", ["caso", "voto"], [[c, round(float(q), 3)] for c, q in zip(CASOS, voto)])
    ver = {"P1": p[1] <= .05, "P2": p[0] > .05, "P3": x[1] > x[0]}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(dict(zip(CASOS, voto.round(3).tolist())), ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
