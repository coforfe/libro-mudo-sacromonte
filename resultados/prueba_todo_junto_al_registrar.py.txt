"""Prueba 71: ¿qué dice todo junto, receta o texto real?

Uso:
  python3 -I analisis/prueba_todo_junto.py . calibrar     # solo textos de los dos modelos
  python3 -I analisis/prueba_todo_junto.py . comprobar

Por separado, ninguna prueba decide. Aquí se miden en los mismos textos las repeticiones más allá de las parejas (prueba 59), los bordes y las uniones de los renglones (60), el vocabulario que se estrena
(68) y el orden entre signos lejanos (69), y una regla vota con todo. Se repite quitando cada grupo de medidas, para ver de cuál depende. Los dos modelos están ajustados al
libro y escritos en renglones que no parten palabras, con un borde peor leído.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270071
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_agota as ago  # noqa: E402
import prueba_otra_palabra as otra  # noqa: E402
import textos_renglones as tr  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS = ROOT / "resultados", "prueba_todo_junto", 150
CASOS = tr.CASOS
GRUPOS = {"repeticiones": ("ternas: veces más", "ternas: z", "cuaternas: veces más", "cuaternas: z"), "renglones": tr.mod.MEDIDAS, "vocabulario": ago.MEDIDAS, "orden lejano": tuple(f"orden lejano: {m}" for m in otra.MEDIDAS)}
MEDIDAS = tuple(m for g in GRUPOS.values() for m in g)
DE = np.array([g for g, v in GRUPOS.items() for _ in v])


def medir(caras, rng):
    a, b = tr.mas.medir(caras, rng, 150)
    return [a[2], a[3], b[2], b[3], *tr.todas(caras, rng), *ago.medir(caras), *(v[0] for v in otra.medir(caras, rng, 200))]


def control(t):
    return medir(tr.texto(t, SEED), np.random.default_rng([SEED, 9, t[3], t[4]]))


def variantes():
    return {"todas las medidas": np.ones(len(DE), bool), **{f"sin {g}": DE != g for g in GRUPOS}, **{f"solo {g}": DE == g for g in GRUPOS}}


def calibrar():
    with ProcessPoolExecutor(10) as ex:
        X = np.array(list(ex.map(control, tr.tareas(tr.libro(), TEXTOS), chunksize=3)))
    g, filas = np.repeat(range(2), TEXTOS), []
    guardar(RES / f"{BASE}_controles.csv", ["modelo", *MEDIDAS], [[CASOS[j], *(round(float(v), 4) for v in x)] for j, x in zip(g, X)])
    for n, col in variantes().items():
        voto = np.zeros(len(X), int)
        for k in range(5):
            dentro = np.tile(np.arange(TEXTOS) % 5 != k, 2)
            voto[~dentro] = regla(X[dentro][:, col], g[dentro])(X[~dentro][:, col]).argmax(1)
        filas.append([n, int(col.sum()), *(round(float((voto[g == j] == j).mean()), 2) for j in range(2))])
        print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}_calibracion.csv", ["medidas usadas", "cuantas", *(f"acierta: {c}" for c in CASOS)], filas)
    pred = {
        "prueba": 71, "semilla": SEED,
        "medida_principal": "voto de una regla entre los dos modelos con las 22 medidas a la vez",
        "acierto_en_controles": {f[0]: f[2:] for f in filas},
        "predicciones": {
            "P1": "con todas las medidas, la regla da más del 80 % del voto a la receta",
            "P2": "al quitar cualquiera de los cuatro grupos, la receta sigue ganando",
            "P3": "el libro cabe en la receta (al menos el 5 % de sus textos está tan lejos de su centro) y no en los textos reales (menos del 5 %)",
        },
        "que_la_refutaria": "que la regla no acierte los controles, que ganen los textos reales o que el libro no quepa en ninguno",
        "limite_conocido": "compara dos modelos concretos: que gane la receta no demuestra que el libro sea inventado, sino que se parece más a ella que a estos ocho libros con frases añadidas; todas las medidas del libro se conocían por separado",
        "ya_visto": "las pruebas 59, 60, 68 y 69: por separado se inclinan por la receta o no deciden",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    X, g = np.array([[float(v) for v in f[1:]] for f in F]), np.array([CASOS.index(f[0]) for f in F])
    x, lejos = np.array(medir(tr.libro(), np.random.default_rng(SEED))), tr.mod.ren.lejos
    guardar(RES / f"{BASE}.csv", ["medida", "libro", *CASOS], [[m, round(float(x[q]), 2), *(" a ".join(f"{u:.2f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for j in range(2))] for q, m in enumerate(MEDIDAS)])
    votos = []
    for n, col in variantes().items():
        v = regla(X[:, col], g)(x[col])[0]
        votos.append([n, *(round(float(u), 3) for u in v), *(round(float((lejos(X[g == j][:, col], X[g == j][:, col]) >= lejos(X[g == j][:, col], x[col])[0]).mean()), 3) for j in range(2))])
        print(*votos[-1], sep=" | ")
    guardar(RES / f"{BASE}_votos.csv", ["medidas usadas", *(f"voto: {c}" for c in CASOS), *(f"textos tan raros como el libro: {c}" for c in CASOS)], votos)
    ver = {"P1": votos[0][1] > .8, "P2": all(f[1] > f[2] for f in votos[1:5]), "P3": votos[0][3] >= .05 > votos[0][4]}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
