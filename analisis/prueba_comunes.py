"""Prueba 51: ¿hay trozos comunes a todas las caras y otros propios de unas pocas, como en una lengua?

Uso:
  python3 -I analisis/prueba_comunes.py . calibrar     # solo textos de los modelos ajustados en la prueba 37
  python3 -I analisis/prueba_comunes.py . comprobar

En una lengua, unas palabras («y», «de») salen por todas partes y otras se juntan donde se habla de algo. En la receta, todas se copian de lo reciente y todas se
juntan. Para los trozos de dos y tres signos más frecuentes se mide cuánto se juntan en unas caras, frente a repartirlos al azar según lo larga que es cada una, y cómo se
reparte eso: cuántos van sueltos, cuántos muy juntos, y si los más frecuentes son los más repartidos. Se compara con la receta y con textos reales con fórmulas, ajustados igual al libro.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270051
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import ajustados  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from transcripcion import guardar  # noqa: E402

tres, pr = ajustados.tres, ajustados.pr
RES, BASE, TEXTOS, CUANTOS = tres.RES, "prueba_comunes", 400, {1: 25, 2: 60, 3: 40}
USAR = (0, 2)
MODELOS = [tres.MODELOS[m] for m in USAR]
MEDIDAS = tuple(f"{q}, trozos de {n}" for n in CUANTOS for q in ("los más repartidos", "la mitad", "los más juntos", "frecuentes y repartidos"))


def nuevas(d):
    F, out = [[[s and s[0] for s in r] for r in rs] for rs in d.values()], []
    for n, cuantos in CUANTOS.items():
        N = {}
        for c, rs in enumerate(F):
            for r in rs:
                for i in range(len(r) - n + 1):
                    if None not in r[i:i + n]:
                        N.setdefault(tuple(r[i:i + n]), np.zeros(len(F)))[c] += 1
        largo = sum(N.values())
        w = sorted(N.items(), key=lambda q: (-q[1].sum(), str(q[0])))[:cuantos]
        X = np.array([x for _, x in w])
        t = X.sum(1)
        E = t[:, None] * largo / largo.sum()
        # Dispersión: 1 si se reparte al azar, más si se junta en unas caras
        j = ((X - E) ** 2 / E).sum(1) / (len(F) - 1)
        a, b = np.log(t) + 1e-6 * np.arange(len(t)), np.log(j + 0.1)
        out += [*(float(np.log(q + 0.1)) for q in np.percentile(j, [15, 50, 90])), float(np.corrcoef(a, b)[0, 1])]
    return out


pr.medir = lambda d, rng: nuevas(d)


def calibrar():
    d, A = pr.libro(), ajustados.ajustes()
    with ProcessPoolExecutor(8) as ex:
        X = np.array([list(ex.map(tres.hacer, [(d, m, p, 60000000 + 1000000 * m + i) for i, p in enumerate(A[m][:TEXTOS])], chunksize=5)) for m in USAR])
    S, g, voto = X.reshape(2 * TEXTOS, -1), np.repeat(range(2), TEXTOS), np.zeros(2 * TEXTOS, int)
    for k in range(5):
        dentro = np.tile(np.arange(TEXTOS) % 5 != k, 2)
        voto[~dentro] = regla(S[dentro], g[dentro])(S[~dentro]).argmax(1)
    guardar(RES / f"{BASE}_controles.csv", ["modelo", *MEDIDAS], [[MODELOS[j], *(round(float(q), 4) for q in x)] for j in range(2) for x in X[j]])
    filas = [[m, *(" a ".join(f"{u:.2f}" for u in np.percentile(X[j][:, q], [5, 50, 95])) for j in range(2))] for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["medida", *MODELOS], filas)
    for f in filas:
        print(*f, sep=" | ")
    acierto = [round(float((voto[g == j] == j).mean()), 2) for j in range(2)]
    print("acierto", acierto)
    pred = {
        "prueba": 51, "semilla": SEED,
        "medida_principal": "voto de una regla entre receta y texto real con fórmulas, según cómo se reparten por las caras los trozos más frecuentes",
        "acierto_en_controles": dict(zip(MODELOS, acierto)),
        "predicciones": {
            "P1": "la regla asigna el libro a la receta",
            "P2": "los trozos de tres signos más repartidos lo están menos que en los textos reales: por encima de su mediana",
            "P3": "los más juntos lo están más que en el 95 % de los textos reales",
        },
        "que_la_refutaria": "que haya un grupo claro de trozos repartidos por todas las caras, como en los textos reales",
        "limite_conocido": "los textos reales se escribieron con varios signos por letra, y eso separa las palabras comunes en varias formas",
        "ya_visto": "las pruebas 26, 38, 41, 44 y 48: el texto cambia de cara a cara; no el reparto de cada trozo",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.DictReader(h))
    X, g = np.array([[float(f[m]) for m in MEDIDAS] for f in F]), np.array([MODELOS.index(f["modelo"]) for f in F])
    d = pr.libro()
    x, sin = np.array(nuevas(d)), np.array(nuevas({c: r for c, r in d.items() if c != "3b"}))
    voto = regla(X, g)(np.array([x, sin]))
    filas = [[m, round(float(x[q]), 2), round(float(sin[q]), 2), *(" a ".join(f"{u:.2f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for j in range(2))] for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}.csv", ["medida", "libro", "libro_sin_3b", *MODELOS], filas)
    guardar(RES / f"{BASE}_votos.csv", ["modelo", "once_caras", "sin_3b"], [[a, round(float(p), 3), round(float(q), 3)] for a, p, q in zip(MODELOS, *voto)])
    ver = {"P1": int(voto[0].argmax()) == 0, "P2": bool(x[8] > np.median(X[g == 1][:, 8])), "P3": bool(x[10] > np.percentile(X[g == 1][:, 10], 95))}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(MODELOS, voto.round(3).tolist(), ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
