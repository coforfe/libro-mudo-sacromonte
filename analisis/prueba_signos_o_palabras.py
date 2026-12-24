"""Prueba 82: ¿qué cambia de una lámina a otra, los signos o las palabras?

Uso:
  python3 -I analisis/prueba_signos_o_palabras.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_signos_o_palabras.py . comprobar

Las láminas seguidas comparten más secuencias (prueba 48), pero eso pasa también si solo cambian poco a poco los signos y sus parejas (prueba 81). Aquí se descuenta: lo que comparten dos láminas se divide por lo que
comparten textos hechos solo con las parejas de cada cara. Si cambian las palabras, lo que sobra bajará con la distancia. Controles: la receta con memoria corta, en la que cambian las palabras; textos con las
parejas cambiantes de aquella, a los que se añaden palabras que son siempre las mismas; y la receta con memoria de todo el libro, en la que no cambia nada.
"""
import csv
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270082
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import textos_renglones as tr  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from secuencias import markov  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS, VECES = ROOT / "resultados", "prueba_signos_o_palabras", 100, 40
CASOS = ("cambian las palabras", "cambian los signos y las palabras son fijas", "no cambia nada")
NOMBRES = tr.mod.ren.receta_enteras.receta.NOMBRES
LAMINAS = [[i for i, c in enumerate(tr.ORDEN) if c[0] == n] for n in "345678"]
I, J = np.triu_indices(6, 1)
LEJOS = (J - I).astype(float)
MEDIDAS = ("reparto de signos: cuánto baja con la distancia", "de 3 signos, sobre las parejas: cuánto baja con la distancia", "de 4 signos, sobre las parejas: cuánto baja con la distancia", "de 3 signos, sobre las parejas: cuánto se comparte de más", "de 4 signos, sobre las parejas: cuánto se comparte de más")


def solo_parejas(rs, rng):
    x, k, out = markov(rs, sum(map(len, rs)), rng), 0, []
    for r in rs:
        out.append([None if s is None else x[k + a] for a, s in enumerate(r)])
        k += len(r)
    return out


def compartidas(caras, n):
    C = [Counter(tuple(r[a:a + n]) for q in l for r in caras[q] for a in range(len(r) - n + 1) if None not in r[a:a + n]) for l in LAMINAS]
    return np.array([sum(v * C[b][k] for k, v in C[a].items()) for a, b in zip(I, J)], float)


def baja(m, w):
    A = np.column_stack([np.ones(15), LEJOS])
    return float(np.linalg.lstsq(A * w[:, None], m * w, rcond=None)[0][1])


def medir(caras, rng, veces=VECES):
    F = [Counter(s for q in l for r in caras[q] for s in r if s is not None) for l in LAMINAS]
    f = np.array([[q[s] for s in sorted(set().union(*F), key=str)] for q in F], float)
    f = np.sqrt(f / f.sum(1, keepdims=True))
    otros = [[solo_parejas(rs, rng) for rs in caras] for _ in range(veces)]
    a, b = [baja(10 * np.log((f @ f.T)[I, J]), np.ones(15))], []
    for n in (3, 4):
        real, azar = compartidas(caras, n), np.mean([compartidas(o, n) for o in otros], 0)
        m = np.log((real + 2) / (azar + 2))
        a.append(baja(m, np.sqrt(azar + 2)))
        b.append(float(np.average(m, weights=azar + 2)))
    return a + b


def control(t):
    L, d, par, caso, i = t
    rng, c = np.random.default_rng([SEED, caso, i]), dict(zip(NOMBRES, par))
    c.update({"cambio": 0.0, "deriva": 0.0, "olvido": 0.0, "memoria": float(rng.uniform(np.log(15), np.log(150)) if caso < 2 else np.log(1e6))})
    x = tr.texto((L, d, [c[k] for k in NOMBRES], 0, i), SEED + caso)
    if caso == 1:
        # Palabras fijas: trozos de tres a cinco signos de cualquier cara, repartidos por igual en todo el libro
        plano = [r for rs in x for r in rs if len(r) > 8]
        V = []
        while len(V) < 60:
            r, n = plano[int(rng.integers(len(plano)))], int(rng.integers(3, 6))
            a = int(rng.integers(0, len(r) - n))
            if None not in r[a:a + n]:
                V.append(r[a:a + n])
        y = []
        for rs in x:
            rs = solo_parejas(rs, rng)
            for r in rs:
                a = int(rng.integers(0, 6))
                while a < len(r) - 5:
                    v = V[int(rng.integers(60))]
                    r[a:a + len(v)] = [None if q is None else s for q, s in zip(r[a:a + len(v)], v)]
                    a += len(v) + int(rng.integers(2, 9))
            y.append(rs)
        x = y
    return medir(x, rng)


def calibrar():
    L, d, A = tr.libro(), tr.pr.libro(), tr.mod.ren.ajustados.ajustes()[0]
    T = [(L, d, A[i], c, i) for c in range(3) for i in range(TEXTOS)]
    with ProcessPoolExecutor(4) as ex:
        X = np.array(list(ex.map(control, T, chunksize=5)))
    g, k5, voto = np.repeat(range(3), TEXTOS), np.tile(np.arange(TEXTOS) % 5, 3), np.zeros(len(X), int)
    for k in range(5):
        voto[k5 == k] = regla(X[k5 != k], g[k5 != k])(X[k5 == k]).argmax(1)
    guardar(RES / f"{BASE}_controles.csv", ["control", *MEDIDAS], [[CASOS[j], *(round(v, 4) for v in x)] for j, x in zip(g, X.tolist())])
    filas = [[c, TEXTOS, *(" a ".join(f"{u:.2f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for q in range(5)), *(round(float((voto[g == j] == h).mean()), 2) for h in range(3))] for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "textos", *MEDIDAS, *(f"asignado a: {c}" for c in CASOS)], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 82, "semilla": SEED,
        "medida_principal": "voto de una regla entre los tres casos, con cinco medidas de lo que comparten las láminas",
        "acierto_en_controles": {c: filas[j][7 + j] for j, c in enumerate(CASOS)},
        "predicciones": {
            "P1": "la regla da más voto a que cambien las palabras",
            "P2": "lo que comparten dos láminas en secuencias de tres signos, descontadas las parejas de cada cara, baja con la distancia más que en el 90 % de los textos con palabras fijas",
            "P3": "el libro cabe en el caso más votado: al menos el 5 % de sus textos son tan raros como él",
        },
        "que_la_refutaria": "que, descontadas las parejas, las láminas lejanas compartan tanto como las seguidas",
        "limite_conocido": "las palabras, si existen, pueden ser inventadas; descontar las parejas de cada cara quita también parte de lo que deben a las palabras",
        "ya_visto": "las pruebas 44, 48, 77 y 81; no esta medida",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    X, g, L = np.array([[float(v) for v in f[1:]] for f in F]), np.array([CASOS.index(f[0]) for f in F]), tr.libro()
    x = np.array(medir(L, np.random.default_rng(SEED), 300))
    voto, lejos = regla(X, g)(x)[0], tr.mod.ren.lejos
    cabe = [round(float((lejos(X[g == j], X[g == j]) >= lejos(X[g == j], x)[0]).mean()), 3) for j in range(3)]
    filas = [[m, round(float(x[q]), 3), *(round(float((X[g == j][:, q] <= x[q]).mean()), 2) for j in range(3))] for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}.csv", ["medida", "libro", *(f"textos con un valor igual o menor: {c}" for c in CASOS)], filas)
    votos = [[c, round(float(v), 3), k] for c, v, k in zip(CASOS, voto, cabe)]
    guardar(RES / f"{BASE}_votos.csv", ["caso", "voto", "textos tan raros como el libro"], votos)
    ver = {"P1": int(voto.argmax()) == 0, "P2": filas[1][3] <= .1, "P3": cabe[int(voto.argmax())] >= .05}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas + votos:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
