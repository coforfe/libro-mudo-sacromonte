"""Prueba 55: ¿se separan mejor las palabras sabiendo que los renglones acaban con ellas y que lo cercano se parece?

Uso:
  python3 -I analisis/prueba_piezas_cerca.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_piezas_cerca.py . comprobar

Mismo método que la prueba 45, con dos cambios: cada final de renglón es un corte seguro, y las piezas de la misma cara cuentan más que las lejanas. Se aprende en dos de cada tres
renglones y se mira cuánto ayudan las piezas a predecir el tercero, frente a conocer solo las parejas de signos. Controles: textos reales y palabras inventadas con
renglones enteros, y un texto sin palabras en el que cada cara sigue sus propias parejas de signos.
"""
import csv
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270055
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_palabras as pal  # noqa: E402
import ajustados  # noqa: E402
import receta_enteras  # noqa: E402
from secuencias import CARAS, cadenas, con_errores, markov  # noqa: E402
from transcripcion import guardar  # noqa: E402

pr, RES, BASE, TEXTOS, PESO = pal.pr, pal.RES, "prueba_piezas_cerca", 48, 9
CASOS = ("texto real, renglones enteros", "palabras inventadas, renglones enteros", "sin palabras, cada cara con sus parejas")
MEDIDAS = ("ayuda de las piezas de todo el libro", "ayuda dando más peso a la misma cara", "largo medio de las piezas")


def tramos_de(caras, tabla):
    """[(cara, renglón, posición del primer signo, signos)], cortando en los huecos y al acabar el renglón."""
    out = []
    for c, rs in enumerate(caras):
        for q, r in enumerate(rs):
            i = 0
            while i < len(r):
                j = i
                while j < len(r) and r[j] is not None:
                    j += 1
                if j - i > 1:
                    out.append((c, q, i, [tabla[s] for s in r[i:j]]))
                i = j + 1
    return out


def piezas(t, c):
    i = np.flatnonzero(np.asarray(c) > 0.5)
    i = sorted({0, len(t), *i.tolist()})
    return [tuple(t[a:b]) for a, b in zip(i, i[1:])]


def medir(caras, rng, verdad=None):
    tabla = {s: i for i, s in enumerate(sorted({s for rs in caras for r in rs for s in r if s is not None}, key=str))}
    T, k = tramos_de(caras, tabla), len(tabla)
    lineas = sorted({(c, q) for c, q, _, _ in T})
    parte = dict(zip(lineas, rng.permutation(len(lineas)) % 3))
    g, peso = [], []
    for f in range(3):
        a, b = [t for t in T if parte[t[:2]] != f], [t for t in T if parte[t[:2]] == f]
        base = pal.Base([t[3] for t in a], k)
        cortes, n, total = pal.muestrear([t[3] for t in a], base, rng)
        cerca = {}
        for t, c in zip(a, cortes):
            cerca.setdefault(t[0], Counter()).update(piezas(t[3], c))
        for c in sorted({t[0] for t in b}):
            v = [t[3] for t in b if t[0] == c]
            m = Counter(n)
            for w, x in cerca.get(c, {}).items():
                m[w] += PESO * x
            g.append([pal.ayuda(v, n, total, base), pal.ayuda(v, m, total + PESO * sum(cerca.get(c, {}).values()), base)])
            peso.append(sum(map(len, v)))
    c, n, total = pal.muestrear([t[3] for t in T], pal.Base([t[3] for t in T], k), rng)
    out = [*np.average(g, axis=0, weights=peso).tolist(), sum(len(t[3]) for t in T) / total]
    if verdad is None:
        return [*out, 0.0]
    x = np.concatenate([v[1:-1] for v in c])
    y = np.concatenate([np.array(verdad[t[0]][t[1]][t[2] + 1:t[2] + len(t[3])], float) for t in T])
    return [*out, float(np.corrcoef(x, y)[0, 1])]


def control(t):
    caras_rs, L, ajustes, caso, i = t
    rng = np.random.default_rng([SEED, caso, i])
    if caso == 2:
        filas = []
        for rs in caras_rs:
            x, k = markov(rs, sum(map(len, rs)), rng), 0
            for r in rs:
                filas.append(x[k:k + len(r)])
                k += len(r)
        # Este texto sale de las parejas del libro, que ya llevan sus errores
        verdad, fallos = None, 0.0
    elif caso == 1:
        formas, p, _ = pr.datos(L)
        R = receta_enteras.renglones(ajustes[i], caras_rs, formas, p, rng)
        filas, verdad, fallos = [f for c, _ in R for f in c], [v for _, v in R], 0.10
    else:
        if not pal._T:
            pal._T.update({"árabe": pal._arabe(ROOT, "openiti_ar_ibnbattuta_rihla.txt"), "castellano": pal.palabras_castellano(ROOT), "latín": pal._latin(ROOT, "pg218_latin_caesar.txt")})
        P = pal._T[sorted(pal._T)[i % 3]]
        j = int(rng.integers(0, len(P) - 4000))
        w = iter(P[j:j + 4000])
        filas, verdad, fallos = [], [], 0.10
        for rs in caras_rs:
            verdad.append([])
            for r in rs:
                f, v = [], []
                while len(f) < len(r) - 2:
                    u = next(w)
                    f += u
                    v += [True] + [False] * (len(u) - 1)
                filas.append(f), verdad[-1].append(v)
    plano = np.empty(sum(map(len, filas)), dtype=object)
    plano[:] = [s for f in filas for s in f]
    y, k, hueco, planas = con_errores(plano, rng, fallos), 0, np.mean([s is None for rs in caras_rs for r in rs for s in r]), []
    for f in filas:
        planas.append([None if rng.random() < hueco else y[k + a] for a in range(len(f))])
        k += len(f)
    caras, k = [], 0
    for rs in caras_rs:
        caras.append(planas[k:k + len(rs)])
        k += len(rs)
    return medir(caras, rng, verdad)


def libro():
    return list(cadenas(RES, tuple(CARAS)).values())


def calibrar():
    caras_rs, L = libro(), pr.libro()
    ajustes = ajustados.ajustes()[0]
    with ProcessPoolExecutor(8) as ex:
        X = np.array(list(ex.map(control, [(caras_rs, L, ajustes, c, i) for c in range(3) for i in range(TEXTOS)], chunksize=2))).reshape(3, TEXTOS, 4)
    guardar(RES / f"{BASE}_controles.csv", ["control", *MEDIDAS, "acierto_de_los_cortes"], [[CASOS[c], *(round(float(q), 4) for q in x)] for c in range(3) for x in X[c]])
    filas = [[c, m, *(round(float(u), 3) for u in np.percentile(X[j, :, q], [5, 50, 95]))] for j, c in enumerate(CASOS) for q, m in enumerate((*MEDIDAS, "acierto de los cortes (correlación)")) if q < 3 or j < 2]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "medida", "5 %", "mediana", "95 %"], filas)
    for f in filas:
        print(*f, sep=" | ")
    umbral = np.percentile(X[2, :, :2], 95, axis=0)
    detecta = {c: [round(float((X[j, :, q] > umbral[q]).mean()), 2) for q in (0, 1)] for j, c in enumerate(CASOS)}
    print("por encima del 95 % de los textos sin palabras:", detecta)
    pred = {
        "prueba": 55, "semilla": SEED,
        "medida_principal": "bits por signo que ganan en renglones apartados las piezas aprendidas en los demás, dando más peso a las de la misma cara",
        "superan_a_los_textos_sin_palabras": detecta,
        "predicciones": {
            "P1": "las piezas ayudan más dando más peso a la misma cara que con todo el libro por igual",
            "P2": "con ese peso ayudan más que en el 95 % de los textos sin palabras",
            "P3": "y tanto como en las palabras inventadas: dentro de su 90 % central",
        },
        "que_la_refutaria": "que las piezas sigan sin ayudar en renglones de la misma cara",
        "limite_conocido": "el texto sin palabras copia las parejas de cada cara, así que ya repite trozos cortos; las piezas no son lecturas",
        "ya_visto": "la prueba 45, con el mismo método sin estos dos cambios; ninguna de estas medidas en el libro",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        X = {c: [] for c in CASOS}
        for f in csv.DictReader(h):
            X[f["control"]].append([float(f[m]) for m in MEDIDAS])
    X = {c: np.array(x) for c, x in X.items()}
    v = medir(libro(), np.random.default_rng(SEED))
    filas = [[m, round(v[q], 3), *(" a ".join(str(round(float(u), 3)) for u in np.percentile(X[c][:, q], [5, 95])) for c in CASOS)] for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}.csv", ["medida", "libro", *CASOS], filas)
    lo, hi = np.percentile(X[CASOS[1]][:, 1], [5, 95])
    ver = {"P1": v[1] > v[0], "P2": bool(v[1] > np.percentile(X[CASOS[2]][:, 1], 95)), "P3": bool(lo <= v[1] <= hi)}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print("parte de los textos por debajo del libro:", {c: round(float((X[c][:, 1] < v[1]).mean()), 2) for c in CASOS}, ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
