"""Prueba 68: ¿se agota el vocabulario?

Uso:
  python3 -I analisis/prueba_agota.py . calibrar     # solo textos de los dos modelos
  python3 -I analisis/prueba_agota.py . comprobar

Quien inventa podría acabar dando vueltas a las mismas palabras, o seguir inventando sin parar. Se recorren las caras en el orden de las láminas y se cuenta qué parte de
las secuencias de tres y de cuatro signos de cada una no había salido antes en ninguna, y cuántas distintas hay al final. Como al avanzar siempre queda menos por estrenar, se compara
con textos de los dos modelos, ajustados al libro y con los mismos renglones. Se mide también de la última lámina a la primera, por si se grabaron al revés.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270068
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import textos_renglones as tr  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS = ROOT / "resultados", "prueba_agota", 300
CASOS = tr.CASOS
MEDIDAS = tuple(f"{q}, de {n} signos" for n in (3, 4) for q in ("secuencias distintas, por cada cien", "nuevas en las tres últimas caras, por cada cien", "nuevas en las tres primeras, yendo al revés, por cada cien"))


def nuevas(caras, n):
    """(secuencias, nuevas) de cada cara, en el orden dado."""
    vistas, out = set(), []
    for rs in caras:
        g = [tuple(r[i:i + n]) for r in rs for i in range(len(r) - n + 1) if None not in r[i:i + n]]
        out.append((len(g), len(set(g) - vistas)))
        vistas |= set(g)
    return np.array(out, float)


def medir(caras):
    out = []
    for n in (3, 4):
        a, b = nuevas(caras, n), nuevas(caras[::-1], n)
        out += [100 * a[:, 1].sum() / a[:, 0].sum(), *(100 * x[-3:, 1].sum() / x[-3:, 0].sum() for x in (a, b))]
    return [float(v) for v in out]


def control(t):
    return medir(tr.texto(t, SEED))


def calibrar():
    with ProcessPoolExecutor(6) as ex:
        X = np.array(list(ex.map(control, tr.tareas(tr.libro(), TEXTOS), chunksize=5)))
    g, voto = np.repeat(range(2), TEXTOS), np.zeros(len(X), int)
    for k in range(5):
        dentro = np.tile(np.arange(TEXTOS) % 5 != k, 2)
        voto[~dentro] = regla(X[dentro], g[dentro])(X[~dentro]).argmax(1)
    guardar(RES / f"{BASE}_controles.csv", ["modelo", *MEDIDAS], [[CASOS[j], *(round(float(v), 3) for v in x)] for j, x in zip(g, X)])
    filas = [[c, TEXTOS, *(" a ".join(f"{u:.1f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for q in range(6)), round(float((voto[g == j] == j).mean()), 2)] for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["modelo", "textos", *MEDIDAS, "la regla acierta"], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 68, "semilla": SEED,
        "medida_principal": "voto de una regla entre los dos modelos con las secuencias distintas y las que se estrenan en las últimas caras",
        "acierto_en_controles": {f[0]: f[-1] for f in filas},
        "predicciones": {
            "P1": "el libro cabe entre los textos de la receta: al menos el 5 % están tan lejos de su centro como él",
            "P2": "la regla no decide: ningún modelo pasa del 80 % del voto",
            "P3": "en las tres últimas caras estrena menos secuencias de tres signos que la mitad de los textos reales",
        },
        "que_la_refutaria": "que el libro no quepa en la receta, o que la regla decida con claridad",
        "limite_conocido": "los dos modelos se ajustaron a medidas de repetición del libro, así que las secuencias distintas no son del todo nuevas; lo nuevo es cómo se reparten por las caras",
        "ya_visto": "las pruebas 26, 37, 44 y 51: el vocabulario cambia de una cara a otra; no cuántas secuencias estrena cada una. En los controles, la receta estrena más que los textos reales, al revés de lo que se suponía al preparar la prueba",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    X, g = np.array([[float(v) for v in f[1:]] for f in F]), np.array([CASOS.index(f[0]) for f in F])
    L = tr.libro()
    x = np.array(medir(L))
    voto, lejos = regla(X, g)(x)[0], tr.mod.ren.lejos
    cabe = [float((lejos(X[g == j], X[g == j]) >= lejos(X[g == j], x)[0]).mean()) for j in range(2)]
    filas = [[m, round(float(x[q]), 1), *(" a ".join(f"{u:.1f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for j in range(2))] for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}.csv", ["medida", "libro", *CASOS], filas)
    guardar(RES / f"{BASE}_votos.csv", ["modelo", "voto", "textos tan raros como el libro"], [[c, round(float(v), 3), round(k, 3)] for c, v, k in zip(CASOS, voto, cabe)])
    guardar(RES / f"{BASE}_caras.csv", ["cara", "secuencias de tres signos", "nuevas", "por cada cien"], [[c, int(a), int(b), round(100 * b / a, 1)] for c, (a, b) in zip(tr.ORDEN, nuevas(L, 3))])
    ver = {"P1": cabe[0] >= .05, "P2": bool(voto.max() <= .8), "P3": bool(x[1] < np.median(X[g == 1][:, 1]))}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print("voto", voto.round(3).tolist(), "cabe", cabe, ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
