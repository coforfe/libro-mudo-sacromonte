"""Prueba 77: ¿cambia el texto de golpe hacia la mitad del libro, o poco a poco?

Uso:
  python3 -I analisis/prueba_corte.py . calibrar     # solo textos de los dos modelos
  python3 -I analisis/prueba_corte.py . comprobar

El sitio que se da a los signos cambia entre las láminas 5 y 6 (prueba 76). Si allí se interrumpió el trabajo, o siguió otra persona, el texto también podría cambiar de golpe. Se mide cuánto se parecen las láminas
dos a dos, en secuencias de tres signos y en la parte que toca a cada signo, y si se parecen menos las que quedan a los dos lados de cada uno de los cinco cortes posibles, descontando lo lejos que están.
Controles, con la receta y con textos reales: un texto seguido; el mismo saltándose entre las láminas 5 y 6 tanto texto como tiene el libro; y dos textos distintos, uno en cada mitad.
"""
import csv
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270077
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_laminas as lam  # noqa: E402
import textos_renglones as tr  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS = ROOT / "resultados", "prueba_corte", 200
CASOS = ("texto seguido", "un salto entre las láminas 5 y 6", "un texto distinto en cada mitad")
CORTES = ("3 y 4", "4 y 5", "5 y 6", "6 y 7", "7 y 8")
MEDIDAS = tuple(f"{q}: {m}" for q in ("secuencias de tres", "reparto de signos") for m in ("cuánto baja con la distancia", *(f"corte entre {c}" for c in CORTES)))
I, J = np.triu_indices(6, 1)
LEJOS = (J - I).astype(float)


def medir(caras):
    d = dict(zip(tr.ORDEN, caras))
    _, M, W = lam.laminas(d)
    F = [Counter(s for c in tr.ORDEN if c[0] == l for r in d[c] for s in r if s is not None) for l in "345678"]
    f = np.array([[q[s] for s in sorted(set().union(*F), key=str)] for q in F], float)
    f = np.sqrt(f / f.sum(1, keepdims=True))
    out = []
    for m, w in ((M[I, J], np.sqrt(W[I, J])), (np.log((f @ f.T)[I, J]) * 10, np.ones(15))):
        A = np.stack([np.ones(15), LEJOS], 1)
        out.append(np.linalg.lstsq(A * w[:, None], m * w, rcond=None)[0][1])
        for k in range(1, 6):
            B = np.column_stack([A, (I < k) & (J >= k)])
            out.append(np.linalg.lstsq(B * w[:, None], m * w, rcond=None)[0][2])
    return [float(v) for v in out]


def control(t):
    L, d, par, modelo, i, caso = t
    if caso == 0:
        x = tr.texto((L, d, par, modelo, i), SEED)
    elif caso == 1:
        x = tr.texto((L[:5] + L + L[5:], d, par, modelo, i), SEED)
        x = x[:5] + x[-6:]
    else:
        x = tr.texto((L, d, par, modelo, i), SEED)[:5] + tr.texto((L, d, par, modelo, 100000 + i), SEED)[5:]
    return medir(x)


def calibrar():
    T = [(*t, c) for c in range(3) for t in tr.tareas(tr.libro(), TEXTOS)]
    with ProcessPoolExecutor(6) as ex:
        X = np.array(list(ex.map(control, T, chunksize=10)))
    g, modelo, k5 = np.array([t[5] for t in T]), np.array([t[3] for t in T]), np.array([t[4] % 5 for t in T])
    guardar(RES / f"{BASE}_controles.csv", ["modelo", "control", *MEDIDAS], [[tr.CASOS[m], CASOS[j], *(round(float(v), 5) for v in x)] for m, j, x in zip(modelo, g, X)])
    filas = []
    for m, n in enumerate(tr.CASOS):
        voto = np.zeros(len(X), int)
        for k in range(5):
            a, b = (modelo == m) & (k5 != k), (modelo == m) & (k5 == k)
            voto[b] = regla(X[a], g[a])(X[b]).argmax(1)
        for j, c in enumerate(CASOS):
            q = (modelo == m) & (g == j)
            filas.append([n, c, TEXTOS, *(round(float((voto[q] == h).mean()), 2) for h in range(3)), round(float((X[q][:, 1:6].argmin(1) == 2).mean()), 2), round(float((X[q][:, 7:].argmin(1) == 2).mean()), 2)])
            print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}_calibracion.csv", ["modelo", "control", "textos", *(f"asignado a: {c}" for c in CASOS), "el corte mayor cae entre 5 y 6: secuencias", "el corte mayor cae entre 5 y 6: reparto de signos"], filas)
    pred = {
        "prueba": 77, "semilla": SEED,
        "medida_principal": "voto de una regla entre un texto seguido, uno con un salto y dos textos distintos, con cada modelo",
        "acierto_en_controles": {f"{f[0]}: {f[1]}": f[3 + j % 3] for j, f in enumerate(filas)},
        "predicciones": {
            "P1": "en las secuencias de tres signos, el corte entre las láminas 5 y 6 es el que más separa de los cinco",
            "P2": "también en el reparto de signos",
            "P3": "con los dos modelos la regla da menos de la mitad del voto a que haya un texto distinto en cada mitad",
        },
        "que_la_refutaria": "que otro corte separe más, o que la regla no distinga los controles",
        "limite_conocido": "un salto en el texto no dice por qué lo hay: puede faltar una lámina, haber pasado tiempo o cambiar de mano; y puede no notarse si el vocabulario cambia despacio",
        "ya_visto": "las pruebas 48 y 76: las láminas seguidas se parecen más, y LA sale el doble en las láminas 3 a 5; no estos cortes en el texto",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    L = tr.libro()
    x, V, votos = np.array(medir(L)), [], []
    # Lo mismo sin el signo LA, que es el que más cambia de sitio en la prueba 76 (se deja como hueco)
    y = np.array(medir([[[None if s and s[0] == "LA" else s for s in r] for r in c] for c in L]))
    for n in tr.CASOS:
        X, g = np.array([[float(v) for v in f[2:]] for f in F if f[0] == n]), np.array([CASOS.index(f[1]) for f in F if f[0] == n])
        V.append(regla(X, g)(x)[0])
        cabe = [round(float((tr.mod.ren.lejos(X[g == j], X[g == j]) >= tr.mod.ren.lejos(X[g == j], x)[0]).mean()), 3) for j in range(3)]
        votos += [[n, c, round(float(v), 3), k] for c, v, k in zip(CASOS, V[-1], cabe)]
    seg = {n: np.array([[float(v) for v in f[2:]] for f in F if f[0] == n and f[1] == CASOS[0]]) for n in tr.CASOS}
    filas = [[m, round(float(x[q]), 3), round(float(y[q]), 3), *(round(float((seg[n][:, q] <= x[q]).mean()), 3) for n in tr.CASOS)] for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}.csv", ["medida", "libro", "libro sin LA", *(f"textos seguidos con un valor igual o menor: {n}" for n in tr.CASOS)], filas)
    guardar(RES / f"{BASE}_votos.csv", ["modelo", "control", "voto", "textos tan raros como el libro"], votos)
    ver = {"P1": int(x[1:6].argmin()) == 2, "P2": int(x[7:].argmin()) == 2, "P3": bool(max(v[2] for v in V) < .5)}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas + votos:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
