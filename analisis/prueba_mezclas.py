"""Prueba 72: ¿qué acerca el libro a la receta, sus palabras o su manera de repetirlas?

Uso:
  python3 -I analisis/prueba_mezclas.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_mezclas.py . comprobar

En la prueba 71 el libro queda entre la receta y los textos reales. Aquí se cruzan sus dos ingredientes. Palabras: inventadas o de un texto real. Manera de repetir: la de la receta, que vuelve a poner palabras
recientes, o la de un texto real, con su orden y con frases que se repiten. Las dos mezclas nuevas se miden con las 22 medidas de la prueba 71 y se comparan con los textos de aquella.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270072
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_todo_junto as todo  # noqa: E402
import textos_renglones as tr  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from transcripcion import guardar  # noqa: E402

mod, enteras = tr.mod, tr.mod.ren.receta_enteras
RES, BASE, TEXTOS = ROOT / "resultados", "prueba_mezclas", 150
CASOS = ("palabras inventadas, repetidas como en la receta", "palabras reales, repetidas como en la receta", "palabras inventadas, en el orden de un texto real", "palabras reales, en su orden")
MEDIDAS = todo.MEDIDAS
_palabras, _reales = enteras.palabras, mod.reales


def reales_repetidas(par_receta):
    """Sustituye a prueba_modelos_renglones.reales: las palabras nuevas salen seguidas de un libro; las demás se repiten como en la receta."""
    c = dict(zip(enteras.receta.NOMBRES, par_receta))
    memoria = int(np.exp(c["memoria"]))

    def hacer(par, largos, rng):
        L = mod.pra.libros()
        w, _ = mod.libros()[int(par[0] * len(L))]
        j, dichas, caras = int(rng.integers(0, len(w) - 4000)), [], []
        for n in largos:
            dichas, cara = [x for x in dichas if rng.random() > c["olvido"]], []
            while sum(map(len, cara)) < n + 60:
                if not dichas or rng.random() < c["nueva"]:
                    x, j = w[j], j + 1
                else:
                    x = dichas[int(rng.integers(max(0, len(dichas) - memoria), len(dichas)))]
                dichas.append(x), cara.append(x)
            caras.append(cara)
        return caras
    return hacer


def inventadas_en_orden(par_real):
    """Sustituye a receta_enteras.palabras: cada palabra distinta de un texto real se cambia siempre por la misma palabra inventada."""
    def hacer(par, largos, p, rng):
        c, k, fijo, caras = dict(zip(enteras.receta.NOMBRES, par)), len(p), {}, []
        M = c["costumbre"] * rng.normal(size=(k, k))
        M[np.diag_indices(k)] -= c["evita_repetir"]
        # Las inventadas pueden ser más cortas que las reales: se piden textos más largos y se corta
        for n, ws in zip(largos, _reales(par_real, [2 * n for n in largos], rng)):
            pc = p * np.exp(c["deriva"] * rng.normal(size=k))
            pc /= pc.sum()
            A, cara = np.cumsum(pc * np.exp(M), axis=1), []
            for w in ws:
                g = tuple(w)
                if g not in fijo:
                    x = [int(rng.choice(k, p=pc))]
                    while len(x) < min(8, 1 + rng.poisson(3.4)):
                        x.append(int(np.searchsorted(A[x[-1]], rng.random() * A[x[-1], -1])))
                    fijo[g] = x
                cara.append(fijo[g])
                if sum(map(len, cara)) > n:
                    break
            caras.append(cara)
        return caras
    return hacer


def control(t):
    caras_rs, d, receta, real, caso, i = t
    try:
        if caso == 1:
            mod.reales = tr._reales = reales_repetidas(receta)
            caras = tr.texto((caras_rs, d, real, 1, i), SEED)
        else:
            enteras.palabras = inventadas_en_orden(real)
            caras = tr.texto((caras_rs, d, receta, 0, i), SEED)
    finally:
        mod.reales, tr._reales, enteras.palabras = _reales, _reales, _palabras
    return todo.medir(caras, np.random.default_rng([SEED, 9, caso, i]))


def leer_controles():
    X, g = [], []
    for f, casos in (("prueba_todo_junto_controles.csv", {todo.CASOS[0]: 0, todo.CASOS[1]: 3}), (f"{BASE}_controles.csv", {CASOS[1]: 1, CASOS[2]: 2})):
        with (RES / f).open(encoding="utf-8") as h:
            for r in list(csv.reader(h))[1:]:
                X.append([float(v) for v in r[1:]]), g.append(casos[r[0]])
    o = np.argsort(g, kind="stable")
    return np.array(X)[o], np.array(g)[o]


def calibrar():
    d, A, L = tr.pr.libro(), mod.ren.ajustados.ajustes(), tr.libro()
    with ProcessPoolExecutor(8) as ex:
        Y = np.array(list(ex.map(control, [(L, d, A[0][i], A[2][i], c, i) for c in (1, 2) for i in range(TEXTOS)], chunksize=3)))
    guardar(RES / f"{BASE}_controles.csv", ["control", *MEDIDAS], [[CASOS[1 + q // TEXTOS], *(round(float(v), 4) for v in y)] for q, y in enumerate(Y)])
    X, g = leer_controles()
    voto = np.zeros(len(X), int)
    for k in range(5):
        dentro = np.tile(np.arange(TEXTOS) % 5 != k, 4)
        voto[~dentro] = regla(X[dentro], g[dentro])(X[~dentro]).argmax(1)
    filas = [[c, TEXTOS, *(round(float((voto[g == j] == h).mean()), 2) for h in range(4))] for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "textos", *(f"asignado a: {c}" for c in CASOS)], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 72, "semilla": SEED,
        "medida_principal": "voto de una regla entre las cuatro mezclas, con las 22 medidas de la prueba 71",
        "acierto_en_controles": {c: filas[j][2 + j] for j, c in enumerate(CASOS)},
        "predicciones": {
            "P1": "la mezcla más votada es una de las dos que repiten como la receta",
            "P2": "el libro cabe en la mezcla de palabras reales repetidas como en la receta: al menos el 5 % de sus textos está tan lejos de su centro como él",
            "P3": "esa mezcla recibe más voto que cualquiera de los dos modelos de la prueba 71",
        },
        "que_la_refutaria": "que gane un texto en su orden real, o que el libro no quepa en ninguna mezcla",
        "limite_conocido": "las dos mezclas nuevas usan los ajustes de sus modelos de origen y no se han ajustado al libro, así que parten con desventaja; que encaje una mezcla con palabras reales no dice de qué lengua serían ni que se puedan leer",
        "ya_visto": "las 22 medidas del libro y el voto de la prueba 71; nada con estas mezclas",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    X, g = leer_controles()
    x, lejos = np.array(todo.medir(tr.libro(), np.random.default_rng(todo.SEED))), mod.ren.lejos
    voto = regla(X, g)(x)[0]
    cabe = [float((lejos(X[g == j], X[g == j]) >= lejos(X[g == j], x)[0]).mean()) for j in range(4)]
    guardar(RES / f"{BASE}.csv", ["medida", "libro", *CASOS], [[m, round(float(x[q]), 2), *(" a ".join(f"{u:.2f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for j in range(4))] for q, m in enumerate(MEDIDAS)])
    votos = [[c, round(float(v), 3), round(k, 3)] for c, v, k in zip(CASOS, voto, cabe)]
    for n, col in todo.variantes().items():
        if n.startswith("sin"):
            v = regla(X[:, col], g)(x[col])[0]
            for f, u in zip(votos, v):
                f.append(round(float(u), 3))
    guardar(RES / f"{BASE}_votos.csv", ["mezcla", "voto", "textos tan raros como el libro", *(f"voto {n}" for n in todo.variantes() if n.startswith("sin"))], votos)
    ver = {"P1": int(voto.argmax()) in (0, 1), "P2": cabe[1] >= .05, "P3": bool(voto[1] > max(voto[0], voto[3]))}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in votos:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
