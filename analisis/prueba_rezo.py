"""Prueba 80: ¿encaja mejor un texto real que se repite mucho y cerca, como un rezo?

Uso:
  python3 -I analisis/prueba_rezo.py . calibrar     # solo textos de control, ajustados al libro como en la prueba 37
  python3 -I analisis/prueba_rezo.py . comprobar

El libro queda entre la receta y los textos reales (prueba 71). Los textos reales de aquella prueba repiten pocas frases, siempre las mismas en cada trozo. Aquí se añade otro modelo: un texto real en el que, cada
poco, se vuelve a decir algo dicho hace poco, de una a varias palabras seguidas, como en un rezo. Se ajusta al libro igual que los otros: 1.600 sorteos, los 40 más parecidos y textos nuevos cerca de
ellos, con las medidas de la prueba 37. Después se mide con las 22 de la prueba 71, que no han servido para el ajuste.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270080
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_todo_junto as todo  # noqa: E402
import textos_renglones as tr  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from transcripcion import guardar  # noqa: E402

mod, tres = tr.mod, tr.mod.ren.ajustados.tres
pra, pr = tres.pra, tres.pr
RES, BASE, TEXTOS, BANCO = ROOT / "resultados", "prueba_rezo", 150, 1600
CASOS = (*tr.CASOS, "texto real que repite lo reciente, como un rezo")
MEDIDAS = todo.MEDIDAS
# Los cuatro primeros, como en la prueba 32; después, cuánto repite, hasta dónde se acuerda y cuántas palabras seguidas repite
AJUSTES = ("libro", "lugar", "fijeza", "salto", "repite", "memoria", "palabras seguidas")


def rezo(par, largos, rng):
    """Palabras de cada cara."""
    w, _ = mod.libros()[int(par[0] * len(pra.libros()))]
    fin, memoria, dichas, caras = len(w) - 6 * sum(largos) // 3, int(np.exp(np.log(5) + par[5] * np.log(60))), [], []
    j = int(par[1] * fin)
    for largo in largos:
        if rng.random() < par[3]:
            j = int(rng.integers(0, fin))
        cara = []
        while sum(map(len, cara)) < largo + 60:
            if dichas and rng.random() < 0.9 * par[4]:
                a = int(rng.integers(max(0, len(dichas) - memoria), len(dichas)))
                t = dichas[a:a + 1 + int(rng.poisson(4 * par[6]))]
            else:
                k = 1 + int(rng.poisson(4 * par[6]))
                t, j = w[j:j + k], j + k
            dichas += t
            cara += t
        caras.append(cara)
    return caras


def letras(par, largos, rng):
    return [[c for w in cara for c in w][:n] for cara, n in zip(rezo(par, largos, rng), largos)]


def hacer(t):
    """Texto seguido, medido como en la prueba 37."""
    antes = pra.letras
    try:
        pra.letras = letras
        return pra.texto(t)
    finally:
        pra.letras = antes


def control(t):
    """Texto en renglones, medido como en la prueba 71."""
    antes = mod.reales, tr._reales
    try:
        mod.reales = tr._reales = rezo
        return todo.medir(tr.texto(t, SEED), np.random.default_rng([SEED, 9, 2, t[4]]))
    finally:
        mod.reales, tr._reales = antes


def calibrar():
    d, L, rng = pr.libro(), tr.libro(), np.random.default_rng(SEED)
    v = np.array(pr.medir(d, np.random.default_rng(pr.SEED)))
    P = [[float(q) for q in rng.random(len(AJUSTES))] for _ in range(BANCO)]
    with ProcessPoolExecutor(10) as ex:
        X = np.array(list(ex.map(hacer, [(d, p, 9000000 + i) for i, p in enumerate(P)], chunksize=20)))
        o = np.argsort((np.clip((X - v) / pr.escala(X)[1], -6, 6) ** 2).sum(1))[:pr.ELEGIDOS]
        A = [pra.mover(P[o[int(rng.integers(pr.ELEGIDOS))]], rng, pra.VERSIONES[1]) for _ in range(TEXTOS)]
        Y = np.array(list(ex.map(control, [(L, d, p, 1, i) for i, p in enumerate(A)], chunksize=3)))
    guardar(RES / f"{BASE}_ajustes.csv", ["ajuste", "del 5 al 95 % de los elegidos"], [[a, " a ".join(f"{u:.2f}" for u in np.percentile(np.array(A)[:, q], [5, 50, 95]))] for q, a in enumerate(AJUSTES)])
    guardar(RES / f"{BASE}_controles.csv", ["modelo", *MEDIDAS], [[CASOS[2], *(round(float(u), 4) for u in y)] for y in Y])
    X, g = leer_controles()
    voto = np.zeros(len(X), int)
    for k in range(5):
        dentro = np.tile(np.arange(TEXTOS) % 5 != k, 3)
        voto[~dentro] = regla(X[dentro], g[dentro])(X[~dentro]).argmax(1)
    filas = [[c, TEXTOS, *(round(float((voto[g == j] == h).mean()), 2) for h in range(3))] for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["texto de", "textos", *(f"asignado a: {c}" for c in CASOS)], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 80, "semilla": SEED,
        "medida_principal": "voto de una regla entre los tres modelos, con las 22 medidas de la prueba 71",
        "acierto_en_controles": {c: filas[j][2 + j] for j, c in enumerate(CASOS)},
        "predicciones": {
            "P1": "el modelo más votado es el texto real que repite lo reciente",
            "P2": "el libro cabe en él: al menos el 10 % de sus textos son tan raros como el libro",
            "P3": "cabe en él mejor que en los otros dos",
        },
        "que_la_refutaria": "que el libro quede tan lejos de este modelo como de los otros",
        "limite_conocido": "es un texto real corriente al que se añaden repeticiones, no un rezo de verdad; que encaje no dice en qué lengua estaría ni que se pueda leer",
        "ya_visto": "las 22 medidas del libro y el voto de las pruebas 71 y 72; nada con este modelo",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def leer_controles():
    X, g = [], []
    for f in ("prueba_todo_junto_controles.csv", f"{BASE}_controles.csv"):
        with (RES / f).open(encoding="utf-8") as h:
            for r in list(csv.reader(h))[1:]:
                X.append([float(v) for v in r[1:]]), g.append(CASOS.index(r[0]))
    return np.array(X), np.array(g)


def comprobar():
    X, g = leer_controles()
    x, lejos = np.array(todo.medir(tr.libro(), np.random.default_rng(todo.SEED))), mod.ren.lejos
    voto = regla(X, g)(x)[0]
    cabe = [float((lejos(X[g == j], X[g == j]) >= lejos(X[g == j], x)[0]).mean()) for j in range(3)]
    votos = [[c, round(float(v), 3), round(k, 3)] for c, v, k in zip(CASOS, voto, cabe)]
    sin = [n for n in todo.variantes() if n.startswith("sin")]
    for n in sin:
        col = todo.variantes()[n]
        for f, u in zip(votos, regla(X[:, col], g)(x[col])[0]):
            f.append(round(float(u), 3))
    guardar(RES / f"{BASE}_votos.csv", ["modelo", "voto", "textos tan raros como el libro", *(f"voto {n}" for n in sin)], votos)
    filas = [[m, round(float(x[q]), 2), *(" a ".join(f"{u:.2f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for j in range(3))] for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}.csv", ["medida", "libro", *CASOS], filas)
    ver = {"P1": int(voto.argmax()) == 2, "P2": cabe[2] >= .1, "P3": cabe[2] > max(cabe[:2])}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in votos:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
