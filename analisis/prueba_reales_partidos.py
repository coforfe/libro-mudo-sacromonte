"""Prueba 85: ¿se acercan los textos reales al libro si se parten algunas palabras al final del renglón?

Uso:
  python3 -I analisis/prueba_reales_partidos.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_reales_partidos.py . comprobar

Lo que más aleja a los textos reales del libro son los bordes del renglón (prueba 80): si no se parte ninguna palabra, los signos de los bordes salen muy distintos del resto. Aquí se escriben los mismos textos
reales partiendo una parte de las palabras que no caben: ninguna, una de cada cuatro, la mitad, tres de cada cuatro y todas. Se miden con las 22 medidas de la prueba 71 y se comparan con la receta.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270085
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_todo_junto as todo  # noqa: E402
import textos_renglones as tr  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from transcripcion import guardar  # noqa: E402

mod = tr.mod
RES, BASE, TEXTOS = ROOT / "resultados", "prueba_reales_partidos", 60
PARTES = (0, .25, .5, .75, 1)
NOMBRES = {0: "texto real, sin partir palabras", .25: "texto real, parte una de cada cuatro", .5: "texto real, parte la mitad", .75: "texto real, parte tres de cada cuatro", 1: "texto real, las parte todas"}
RECETA = tr.CASOS[0]
MEDIDAS = todo.MEDIDAS
BORDE = MEDIDAS.index("borde según los demás renglones: suma")
_reales = mod.reales


def partidas(L, parte):
    """Sustituye a prueba_modelos_renglones.reales: algunas palabras que no caben se cortan donde acaba el renglón y siguen en el siguiente."""
    def hacer(par, largos, rng):
        out = []
        for rs, ws in zip(L, _reales(par, [2 * n for n in largos], rng)):
            w, cara, sigue = iter(ws), [], None
            for r in rs:
                n = 0
                while n < len(r) - 2:
                    u, sigue = (sigue if sigue else next(w)), None
                    if n + len(u) > len(r) and rng.random() < parte:
                        u, sigue = u[:len(r) - n], u[len(r) - n:]
                    cara.append(u)
                    n += len(u)
            out.append(cara + [next(w) for _ in range(5)])
        return out
    return hacer


def control(t):
    parte, resto = t[0], t[1:]
    antes = mod.reales, tr._reales
    try:
        mod.reales = tr._reales = partidas(resto[0], parte)
        return todo.medir(tr.texto(resto, SEED), np.random.default_rng([SEED, 9, int(100 * parte), resto[4]]))
    finally:
        mod.reales, tr._reales = antes


def leer_controles():
    X, g = [], []
    for f in ("prueba_todo_junto_controles.csv", f"{BASE}_controles.csv"):
        with (RES / f).open(encoding="utf-8") as h:
            for r in list(csv.reader(h))[1:]:
                if f.startswith(BASE) or r[0] == RECETA:
                    X.append([float(v) for v in r[1:]]), g.append(r[0])
    return np.array(X), np.array(g)


def calibrar():
    T = [(p, *t) for p in PARTES for t in tr.tareas(tr.libro(), TEXTOS, (1,))]
    with ProcessPoolExecutor(5) as ex:
        X = np.array(list(ex.map(control, T, chunksize=3)))
    guardar(RES / f"{BASE}_controles.csv", ["control", *MEDIDAS], [[NOMBRES[t[0]], *(round(float(v), 4) for v in x)] for t, x in zip(T, X)])
    X, g = leer_controles()
    filas = []
    for p in PARTES:
        # ¿Se distinguen de la receta, y de los que no parten ninguna?
        a, ok = X[g == NOMBRES[p]], []
        b = X[g == RECETA]
        for k in range(5):
            i, j = np.arange(len(a)) % 5 != k, np.arange(len(b)) % 5 != k
            f = regla(np.vstack([a[i], b[j]]), np.repeat([0, 1], [i.sum(), j.sum()]))
            ok += (f(a[~i]).argmax(1) == 0).tolist()
        filas.append([NOMBRES[p], len(a), " a ".join(f"{u:.1f}" for u in np.percentile(a[:, BORDE], [5, 50, 95])), round(float(np.mean(ok)), 2)])
        print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "textos", "borde según los demás renglones: suma", "se distingue de la receta"], filas)
    pred = {
        "prueba": 85, "semilla": SEED,
        "medida_principal": "parte de palabras partidas con la que más textos reales son tan raros como el libro, y voto frente a la receta",
        "controles": {f[0]: f[2:] for f in filas},
        "predicciones": {
            "P1": "el libro cabe mejor en los textos que parten alguna palabra que en los que no parten ninguna",
            "P2": "el mejor caso es partir una parte, no todas",
            "P3": "en el mejor caso, el texto real gana a la receta: más de la mitad del voto",
        },
        "que_la_refutaria": "que partir palabras no acerque los textos reales al libro",
        "limite_conocido": "elegir la mejor de cinco partes da algo de ventaja al texto real; también se puede no partir y elegir palabras que quepan (prueba 63)",
        "ya_visto": "las 22 medidas del libro y que el borde es lo que más lo aleja de los textos reales (prueba 80)",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    X, g = leer_controles()
    x, lejos, filas = np.array(todo.medir(tr.libro(), np.random.default_rng(todo.SEED))), mod.ren.lejos, []
    b = X[g == RECETA]
    for p in PARTES:
        a = X[g == NOMBRES[p]]
        d = lejos(a, x)[0]
        v = regla(np.vstack([a, b]), np.repeat([0, 1], [len(a), len(b)]))(x)[0]
        filas.append([NOMBRES[p], round(float(d), 2), round(float((lejos(a, a) >= d).mean()), 3), round(float(v[0]), 3), " a ".join(f"{u:.1f}" for u in np.percentile(a[:, BORDE], [5, 50, 95]))])
    d = lejos(b, x)[0]
    filas.append([RECETA, round(float(d), 2), round(float((lejos(b, b) >= d).mean()), 3), "", " a ".join(f"{u:.1f}" for u in np.percentile(b[:, BORDE], [5, 50, 95]))])
    filas.append(["libro", "", "", "", round(float(x[BORDE]), 1)])
    guardar(RES / f"{BASE}.csv", ["textos", "distancia del libro a su centro", "textos tan raros como el libro", "voto frente a la receta", "borde según los demás renglones: suma"], filas)
    dist = [f[1] for f in filas[:5]]
    m = int(np.argmin(dist))
    ver = {"P1": m > 0, "P2": 0 < m < 4, "P3": filas[m][3] > .5}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
