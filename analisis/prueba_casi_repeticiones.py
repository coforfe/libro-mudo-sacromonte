"""Prueba 33: ¿son exactas las repeticiones, o llevan un signo cambiado?

Uso:
  python3 -I analisis/prueba_casi_repeticiones.py . calibrar     # solo textos de control; usa los ajustes de la prueba 29
  python3 -I analisis/prueba_casi_repeticiones.py . comprobar

Quien copia de memoria cambia cosas; quien repite una palabra de una lengua la escribe casi siempre igual, y las diferencias vienen de los errores de lectura.
Se cuentan las parejas de trozos iguales, las que solo difieren en un signo de en medio y las que tienen ahí un signo de más, con tres anchos de entorno. Una
regla aprendida con textos de control separa la copia exacta de la copia con cambios.
"""
import csv
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270033
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_receta as pr  # noqa: E402
import receta  # noqa: E402
from secuencias import CARAS, cadenas, como_el_trazado, con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, ENTORNOS, TEXTOS = ROOT / "resultados", "prueba_casi_repeticiones", ((2, 2), (2, 1), (3, 2)), 150
# Parte de las copias que llevan un cambio, y parte de los signos mal leídos
CASOS = {"copia exacta": (0.0, 0.10), "copia exacta, 5 % de errores": (0.0, 0.05), "copia exacta, 15 % de errores": (0.0, 0.15), "un cambio en el 30 % de las copias": (0.3, 0.10),
         "un cambio en el 60 % de las copias": (0.6, 0.10), "un cambio en el 90 % de las copias": (0.9, 0.10)}
REAL = "texto real, un signo por letra"
CUENTAS = tuple(f"{q}, entorno de {a} y {b}" for a, b in ENTORNOS for q in ("iguales", "un signo cambiado", "un signo de más"))


def contar(rs):
    out = []
    for a, b in ENTORNOS:
        con, sin = {}, Counter()
        for r in rs:
            for i in range(len(r) - a - b + 1):
                g = r[i:i + a + b]
                if None not in g:
                    sin[tuple(g)] += 1
                g = r[i:i + a + b + 1]
                if len(g) == a + b + 1 and None not in g:
                    con.setdefault((*g[:a], *g[a + 1:]), Counter())[g[a]] += 1
        iguales = sum(n * (n - 1) / 2 for m in con.values() for n in m.values())
        todas = sum(sum(m.values()) * (sum(m.values()) - 1) / 2 for m in con.values())
        out += [iguales, todas - iguales, sum(sin[k] * sum(m.values()) for k, m in con.items())]
    return out


def control(t):
    rs, d, par, (cambio, error), i = t
    rng = np.random.default_rng([SEED, i])
    par = [cambio if k == "cambio" else v for k, v in zip(receta.NOMBRES, par)]
    formas, p, puntos = pr.datos(d)
    e = receta.escribir(par, [sum(map(len, v)) for v in rs.values()], p, puntos, rng)
    y = con_errores([formas[f] for c in e for f, _ in c], rng, error)
    return contar(como_el_trazado(list(y), [r for v in rs.values() for r in v]))


def real(t):
    rs, i = t
    rng, T = np.random.default_rng([SEED, 9, i]), pr.pi.libros()
    l, n = sorted(T)[i % len(T)], sum(len(r) for v in rs.values() for r in v)
    s = T[l][int(rng.integers(len(T[l])))]
    j = int(rng.integers(0, len(s) - n))
    return contar(como_el_trazado(list(con_errores(list(s[j:j + n]), rng, 0.10)), [r for v in rs.values() for r in v]))


def regla(A, B):
    """Regla lineal que separa A de B: positiva, más cerca de B."""
    X = np.log(np.vstack([A, B]) + 1)
    m, s = X.mean(0), X.std(0) + 1e-9
    a, b = ((np.log(np.array(q) + 1) - m) / s for q in (A, B))
    w = np.linalg.solve((np.cov(a.T) + np.cov(b.T)) / 2 + 0.1 * np.eye(len(m)), b.mean(0) - a.mean(0))
    return lambda V: ((np.log(np.array(V) + 1) - m) / s) @ w - w @ (a.mean(0) + b.mean(0)) / 2


def calibrar():
    rs, d, z = cadenas(RES, tuple(CARAS)), pr.libro(), np.load(pr.BANCO_NPZ)
    v = np.array(pr.medir(d, np.random.default_rng(pr.SEED)))
    A = pr.elegir(v, z["P"].tolist(), z["X"], np.random.default_rng(SEED), "receta completa")[:TEXTOS]
    t = [(rs, d, a, c, 1000 * q + i) for q, c in enumerate(CASOS.values()) for i, a in enumerate(A)]
    with ProcessPoolExecutor(8) as ex:
        V = np.array(list(ex.map(control, t, chunksize=5)) + list(ex.map(real, [(rs, i) for i in range(TEXTOS)], chunksize=5)))
    nombres = (*CASOS, REAL)
    grupo = np.repeat(nombres, TEXTOS)
    guardar(RES / f"{BASE}_controles.csv", ["control", *CUENTAS], [[g, *map(int, x)] for g, x in zip(grupo, V)])
    # Nota de cada control con una regla aprendida sin él ni los de su mismo ajuste
    nota = np.zeros(len(V))
    for k in range(5):
        dentro = np.arange(TEXTOS) % 5 != k
        f = regla(*(V[grupo == g][dentro] for g in ("copia exacta", "un cambio en el 60 % de las copias")))
        for g in nombres:
            i = np.where(grupo == g)[0][~dentro]
            nota[i] = f(V[i])
    filas = [[g, TEXTOS, *(round(float(q), 2) for q in np.percentile(nota[grupo == g], [5, 50, 95])), round(float((nota[grupo == g] > 0).mean()), 2)] for g in nombres]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "textos", "nota_5", "nota_mediana", "nota_95", "del_lado_de_los_cambios"], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 33, "semilla": SEED,
        "medida_principal": "nota del libro en la regla que separa la copia exacta (negativa) de la copia con un cambio en el 60 % de las veces (positiva)",
        "predicciones": {
            "P1": "el libro queda del lado de los cambios: nota positiva",
            "P2": "su nota supera el 95 % de los textos con copia exacta y un 10 % de errores de lectura",
            "P3": "y también el 95 % de los que tienen un 15 % de errores",
        },
        "que_la_refutaria": "que la nota sea la de los textos con copia exacta",
        "limite_conocido": "la regla se aprende con textos de la receta de la prueba 29; una lengua con terminaciones también da casi repeticiones",
        "ya_visto": "las pruebas 7, 9, 13, 21 y 29: hay secuencias que se repiten; ningún recuento de las casi iguales. Una primera medida se descartó con los controles",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        C = {}
        for f in csv.DictReader(h):
            C.setdefault(f["control"], []).append([float(f[q]) for q in CUENTAS])
    with (RES / f"{BASE}_calibracion.csv").open(encoding="utf-8") as h:
        lim = {f["control"]: float(f["nota_95"]) for f in csv.DictReader(h)}
    x = contar([r for q in cadenas(RES, tuple(CARAS)).values() for r in q])
    nota = float(regla(C["copia exacta"], C["un cambio en el 60 % de las copias"])([x])[0])
    guardar(RES / f"{BASE}.csv", ["recuento", "libro", *(f"{g}, mediana" for g in C)], [[q, int(x[i]), *(round(float(np.median([v[i] for v in w])), 1) for w in C.values())] for i, q in enumerate(CUENTAS)])
    ver = {"nota": round(nota, 2), "P1": nota > 0, "P2": nota > lim["copia exacta"], "P3": nota > lim["copia exacta, 15 % de errores"]}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for i, q in enumerate(CUENTAS):
        print(q, int(x[i]), *(round(float(np.median([v[i] for v in w])), 1) for w in C.values()), sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
