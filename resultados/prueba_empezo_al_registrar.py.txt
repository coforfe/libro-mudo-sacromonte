"""Prueba 75: ¿por qué lámina se empezó?

Uso:
  python3 -I analisis/prueba_empezo.py . calibrar     # solo textos de la receta y reales
  python3 -I analisis/prueba_empezo.py . comprobar

Las láminas seguidas se parecen más (prueba 48), pero eso vale igual leído al revés. Quien repite palabras recientes estrena muchas al empezar, y las que inventa solo pueden aparecer después: eso podría dejar una
huella distinta hacia delante y hacia atrás. Se escriben textos de los dos modelos empezando por la lámina 3 o por la 8, y se mide, en los dos sentidos, cuánto se estrena y cuánto varía cada
lámina, y cuánto comparte la primera y la última con las demás. Una regla vota por dónde se empezó.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270075
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_agota as ago  # noqa: E402
import textos_renglones as tr  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS = ROOT / "resultados", "prueba_empezo", 200
CASOS = ("se empezó por la lámina 3", "se empezó por la lámina 8")
LAMINAS = [[i for i, c in enumerate(tr.ORDEN) if c[0] == n] for n in "345678"]
REVES = [i for l in LAMINAS[::-1] for i in l]
MEDIDAS = tuple(f"{q}, de {n} signos: diferencia entre los dos sentidos" for n in (2, 3) for q in ("nuevas en la segunda mitad", "cómo bajan las nuevas", "variedad dentro de cada lámina", "lo que comparte la primera lámina con el resto"))


def sentido(caras, n):
    """Medidas de un texto recorrido en el orden dado de caras (listas de láminas)."""
    por = [[tuple(r[i:i + n]) for rs in l for r in rs for i in range(len(r) - n + 1) if None not in r[i:i + n]] for l in caras]
    vistas, nue = set(), []
    for g in por:
        nue.append(len(set(g) - vistas) / len(set(g)))
        vistas |= set(g)
    x = np.arange(6) - 2.5
    resto = set(s for g in por[1:] for s in g)
    return [np.mean(nue[3:]), float((x * np.array(nue)).sum() / (x ** 2).sum()), float((x * np.array([len(set(g)) / len(g) ** 0.8 for g in por])).sum()), np.mean([s in resto for s in por[0]])]


def medir(caras):
    L = [[caras[i] for i in l] for l in LAMINAS]
    out = []
    for n in (2, 3):
        out += [float(a - b) for a, b in zip(sentido(L, n), sentido(L[::-1], n))]
    return out


def control(t):
    caras_rs, d, par, modelo, i, reves = t
    orden = REVES if reves else list(range(11))
    x = tr.texto(([caras_rs[q] for q in orden], d, par, modelo, i), SEED)
    caras = [None] * 11
    for q, c in zip(orden, x):
        caras[q] = c
    return medir(caras)


def calibrar():
    T = [(*t[:5], r) for r in (False, True) for t in tr.tareas(tr.libro(), TEXTOS)]
    with ProcessPoolExecutor(6) as ex:
        X = np.array(list(ex.map(control, T, chunksize=10)))
    g, modelo, k5 = np.array([int(t[5]) for t in T]), np.array([t[3] for t in T]), np.array([t[4] % 5 for t in T])
    guardar(RES / f"{BASE}_controles.csv", ["modelo", "control", *MEDIDAS], [[tr.CASOS[m], CASOS[j], *(round(float(v), 5) for v in x)] for m, j, x in zip(modelo, g, X)])
    filas = []
    for m, n in enumerate(tr.CASOS):
        ok = []
        for k in range(5):
            a, b = (modelo == m) & (k5 != k), (modelo == m) & (k5 == k)
            ok += (regla(X[a], g[a])(X[b]).argmax(1) == g[b]).tolist()
        filas.append([n, 2 * TEXTOS, round(float(np.mean(ok)), 3)])
        print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}_calibracion.csv", ["modelo", "textos", "acierta por dónde se empezó"], filas)
    pred = {
        "prueba": 75, "semilla": SEED,
        "medida_principal": "voto de una regla por la lámina en que se empezó, con ocho diferencias entre recorrer el texto en un sentido y en el otro",
        "acierto_en_controles": {f[0]: f[2] for f in filas},
        "predicciones": {
            "P1": "con la receta, la regla no llega al 80 % del voto para ninguna de las dos láminas",
            "P2": "con los textos reales tampoco",
            "P3": "las dos reglas votan más por la misma lámina",
        },
        "que_la_refutaria": "que las dos reglas voten con claridad por la misma lámina",
        "limite_conocido": "si la regla acierta los controles poco más de la mitad de las veces, la huella no se ve con este tamaño y el voto no vale; supone que se grabaron una tras otra",
        "ya_visto": "las pruebas 48, 56 y 68: el parecido entre láminas y cuánto estrena cada cara en los dos sentidos",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    x, V, filas = np.array(medir(tr.libro())), [], []
    for n in tr.CASOS:
        X, g = np.array([[float(v) for v in f[2:]] for f in F if f[0] == n]), np.array([CASOS.index(f[1]) for f in F if f[0] == n])
        V.append(regla(X, g)(x)[0])
        filas.append([n, *(round(float(v), 3) for v in V[-1])])
        print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}.csv", ["modelo", *CASOS], filas)
    guardar(RES / f"{BASE}_medidas.csv", ["medida", "libro"], [[m, round(float(v), 4)] for m, v in zip(MEDIDAS, x)])
    ver = {"P1": bool(V[0].max() < .8), "P2": bool(V[1].max() < .8), "P3": int(V[0].argmax()) == int(V[1].argmax())}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
