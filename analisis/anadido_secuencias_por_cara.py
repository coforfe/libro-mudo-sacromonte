"""Añadido a la prueba 7, después de verla: ¿se debe el resultado a mezclar caras distintas?

Uso: python3 -I analisis/anadido_secuencias_por_cara.py .
Sin predicción sellada: es exploratorio. (1) Repite la prueba permutando solo entre ternas de la misma cara. (2) Mide la secuencia más
larga compartida por dos caras y la compara con textos simulados que solo siguen las parejas de vecinos, y con árabe y castellano.
"""
import sys
from pathlib import Path

import numpy as np

SEED = 20270007
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from orden import textos  # noqa: E402
from secuencias import cadenas, como_el_trazado, con_errores, contar, markov, repeticiones, ternas  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES = ROOT / "resultados"
rng = np.random.default_rng(SEED)
cs = cadenas(RES, ("3b", "8a", "4a", "5a"))


def por_cara(cs, veces):
    """Ternas repetidas en el conjunto, permutando el tercer signo solo entre ternas de la misma cara y mismo centro."""
    tr = [(i, *q) for i, rs in enumerate(cs.values()) for q in ternas(rs)]
    tabla = {s: i for i, s in enumerate(sorted({s for q in tr for s in q[1:]}, key=str))}
    k = len(tabla)
    a, b, c = np.array([[tabla[s] for s in q[1:]] for q in tr]).T
    g = np.array([q[0] for q in tr]) * k + b
    o = np.argsort(g, kind="stable")
    a, b, c, g = a[o], b[o], c[o], g[o]
    m = np.argsort(rng.random((veces, len(g))) + g, axis=1)
    nulo, real = repeticiones((a * k + b) * k + c[m]), int(repeticiones((a * k + b) * k + c)[0])
    return real, float(nulo.mean()), float((real - nulo.mean()) / nulo.std()), float((1 + (nulo >= real).sum()) / (veces + 1))


def mas_larga(cs):
    """Largo de la secuencia más larga que sale en dos caras distintas."""
    largo = 1
    while any(len(set(d)) > 1 for d in contar(cs, largo + 1)[1].values()):
        largo += 1
    return largo


filas = []
r, e, z, p = por_cara(cs, 5000)
filas.append(["ternas repetidas, permutando dentro de cada cara", r, round(e, 1), round(z, 2), round(p, 4)])
sin3b = {c: v for c, v in cs.items() if c != "3b"}
r, e, z, p = por_cara(sin3b, 5000)
filas.append(["lo mismo, sin la 3b", r, round(e, 1), round(z, 2), round(p, 4)])
todas = [r for v in cs.values() for r in v]
n = sum(map(len, todas))


def repartir(x):
    rs, out, i = como_el_trazado(x, todas), {}, 0
    for c, v in cs.items():
        out[c], i = rs[i:i + len(v)], i + len(v)
    return out


real = mas_larga(cs)
fuentes = {"simulado: solo el orden entre vecinos del libro": lambda: markov(todas, n, rng)}
for nom, s in textos(ROOT).items():
    def trozo(s=s):
        i = rng.integers(0, len(s) - n)
        return con_errores(s[i:i + n], rng)
    fuentes[nom] = trozo
for nom, f in fuentes.items():
    v = np.array([mas_larga(repartir(f())) for _ in range(300)])
    filas.append([f"secuencia más larga en dos caras; comparación: {nom}", real, round(float(v.mean()), 1), "", round(float((1 + (v >= real).sum()) / 301), 4)])
guardar(RES / "prueba_secuencias_por_cara.csv", ["medida", "real", "esperado", "z", "fraccion_igual_o_mayor"], filas)
for f in filas:
    print(*f, sep=" | ")
