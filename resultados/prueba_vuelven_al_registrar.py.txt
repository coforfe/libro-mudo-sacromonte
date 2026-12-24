"""Prueba 90: ¿vuelven las palabras que se dejaron de usar?

Uso:
  python3 -I analisis/prueba_vuelven.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_vuelven.py . comprobar

De una lámina a otra cambian los trozos que se repiten (prueba 82). Quien inventa copiando lo reciente olvida lo antiguo, y ya no vuelve; en un texto real, una palabra puede faltar en una lámina y volver en otra. Se cuentan
los trozos que están en dos láminas y faltan en todas las de en medio, y se comparan con los que salen en textos hechos solo con las parejas de signos de cada cara. Controles: la receta con memoria corta, que olvida; la
receta con memoria de todo el libro, y textos reales ajustados al libro.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270090
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import textos_renglones as tr  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from prueba_signos_o_palabras import LAMINAS, NOMBRES, solo_parejas  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS, VECES = ROOT / "resultados", "prueba_vuelven", 100, 60
CASOS = ("receta que olvida", "receta que no olvida", "texto real")
MEDIDAS = ("de 3 signos: vuelven tras faltar", "de 4 signos: vuelven tras faltar", "de 3 signos: siguen en la lámina siguiente", "de 4 signos: siguen en la lámina siguiente")


def contar(caras, n):
    """Por largo n: (trozos que faltan en una lámina o más y vuelven, trozos que siguen en la lámina siguiente)."""
    E = [{tuple(r[a:a + n]) for q in l for r in caras[q] for a in range(len(r) - n + 1) if None not in r[a:a + n]} for l in LAMINAS]
    vuelven = siguen = 0
    for t in set().union(*E):
        d = [i for i, e in enumerate(E) if t in e]
        s = np.diff(d)
        vuelven += int((s > 1).sum())
        siguen += int((s == 1).sum())
    return vuelven, siguen


def medir(caras, rng, veces=VECES, crudo=False):
    real = np.array([contar(caras, n) for n in (3, 4)], float)
    azar = np.array([[contar(o, n) for n in (3, 4)] for o in ([solo_parejas(rs, rng) for rs in caras] for _ in range(veces))], float)
    m = np.log((real + 2) / (azar.mean(0) + 2))
    if crudo:
        return m.T.ravel().tolist(), real.T.ravel().tolist(), azar.mean(0).T.ravel().tolist(), ((1 + (azar >= real).sum(0)) / (veces + 1)).T.ravel().tolist()
    return m.T.ravel().tolist()


def control(t):
    L, d, A, caso, i = t
    rng = np.random.default_rng([SEED, caso, i])
    if caso == 2:
        x = tr.texto((L, d, A[2][i], 1, i), SEED)
    else:
        c = dict(zip(NOMBRES, A[0][i]))
        c.update({"cambio": 0.0, "deriva": 0.0, "olvido": 0.0, "memoria": float(rng.uniform(np.log(15), np.log(150)) if caso == 0 else np.log(1e6))})
        x = tr.texto((L, d, [c[k] for k in NOMBRES], 0, i), SEED + caso)
    return medir(x, rng)


def calibrar():
    L, d, A = tr.libro(), tr.pr.libro(), tr.mod.ren.ajustados.ajustes()
    with ProcessPoolExecutor(5) as ex:
        X = np.array(list(ex.map(control, [(L, d, A, c, i) for c in range(3) for i in range(TEXTOS)], chunksize=5)))
    g, k5, voto, olvida = np.repeat(range(3), TEXTOS), np.tile(np.arange(TEXTOS) % 5, 3), np.zeros(len(X), int), np.zeros(len(X), int)
    for k in range(5):
        voto[k5 == k] = regla(X[k5 != k], g[k5 != k])(X[k5 == k]).argmax(1)
    guardar(RES / f"{BASE}_controles.csv", ["control", *MEDIDAS], [[CASOS[j], *(round(v, 4) for v in x)] for j, x in zip(g, X.tolist())])
    filas = [[c, TEXTOS, *(" a ".join(f"{u:.2f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for q in range(4)), *(round(float((voto[g == j] == h).mean()), 2) for h in range(3))] for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "textos", *MEDIDAS, *(f"asignado a: {c}" for c in CASOS)], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 90, "semilla": SEED,
        "medida_principal": "trozos que faltan en una lámina o más y vuelven, frente a los que salen solo con las parejas de cada cara (logaritmo del cociente)",
        "controles": {f[0]: f[2:] for f in filas},
        "predicciones": {
            "P1": "los trozos de cuatro signos vuelven tras faltar más de lo que explican las parejas: p de 0.05 o menos",
            "P2": "la regla no da el mayor voto a la receta que olvida",
            "P3": "el libro queda por debajo de la mitad de los textos de la receta que no olvida, en los trozos de tres signos que vuelven",
        },
        "que_la_refutaria": "que los trozos que faltan en una lámina no vuelvan más que por azar",
        "limite_conocido": "un trozo puede faltar por un error de lectura y parecer que vuelve; los controles llevan los mismos errores. Una palabra inventada también puede recordarse",
        "ya_visto": "lo que comparten las láminas dos a dos (pruebas 48 y 82), que deja entrever parte de esto; no los trozos que faltan y vuelven",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    X, g = np.array([[float(v) for v in f[1:]] for f in F]), np.array([CASOS.index(f[0]) for f in F])
    m, real, azar, p = medir(tr.libro(), np.random.default_rng(SEED), 2000, True)
    x = np.array(m)
    voto, lejos = regla(X, g)(x)[0], tr.mod.ren.lejos
    filas = [[n, int(real[q]), round(azar[q], 1), round(p[q], 4), round(m[q], 3), *(round(float((X[g == j][:, q] <= x[q]).mean()), 2) for j in range(3))] for q, n in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}.csv", ["medida", "en el libro", "solo con las parejas", "p", "logaritmo del cociente", *(f"textos con un valor igual o menor: {c}" for c in CASOS)], filas)
    votos = [[c, round(float(voto[j]), 3), round(float((lejos(X[g == j], X[g == j]) >= lejos(X[g == j], x)[0]).mean()), 3)] for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_votos.csv", ["caso", "voto", "textos tan raros como el libro"], votos)
    ver = {"P1": p[1] <= .05, "P2": int(voto.argmax()) != 0, "P3": filas[0][6] < .5}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas + votos:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
