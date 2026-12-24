"""Añadido de la prueba 44, hecho después de ver el resultado: ¿es casual que las dos caras de una lámina compartan más?

Uso: python3 -I analisis/prueba_vocabulario_parejas.py .
Mira lo que comparte cada pareja de caras, descontando lo que comparte cada cara con todas las demás, y lo compara con las 945 maneras de emparejar las diez caras.
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from prueba_vocabulario import BASE, RES, comparten, ternas  # noqa: E402
from secuencias import CARAS, cadenas  # noqa: E402
from transcripcion import guardar  # noqa: E402

d = {c: ternas(r) for c, r in sorted(cadenas(RES, tuple(CARAS)).items()) if c != "3b"}      # de la lámina 3 solo hay una cara con texto
C = list(d)
n = len(C)
S, T = np.zeros((n, n)), np.zeros((n, n))
for i in range(n):
    for j in range(n):
        if i != j:
            S[i, j], T[i, j] = comparten(d[C[i]], d[C[j]])
# Esperado: producto de lo que comparte cada cara (ajuste por filas y columnas)
a = np.ones(n)
for _ in range(500):
    a = np.sqrt(a * S.sum(1) / (T * a).sum(1))
E = T * np.outer(a, a)


def emparejar(q):
    if not q:
        yield []
        return
    for j in q[1:]:
        for r in emparejar([k for k in q[1:] if k != j]):
            yield [(q[0], j), *r]


def valor(p):
    return sum(S[i, j] for i, j in p) / sum(E[i, j] for i, j in p)


todas = np.array([valor(p) for p in emparejar(list(range(n)))])
real = valor([(i, i + 1) for i in range(0, n, 2)])
filas = [[f"{C[i]} y {C[i + 1]}", int(S[i, i + 1]), round(float(E[i, i + 1]), 1), round(float(S[i, i + 1] / E[i, i + 1]), 2), ""] for i in range(0, n, 2)]
filas.append(["las cinco láminas", int(sum(S[i, i + 1] for i in range(0, n, 2))), round(float(sum(E[i, i + 1] for i in range(0, n, 2))), 1), round(float(real), 2), round(float((todas >= real - 1e-12).mean()), 4)])
guardar(RES / f"{BASE}_parejas.csv", ["caras", "secuencias_en_comun", "esperadas", "veces", "p"], filas)
for f in filas:
    print(*f, sep=" | ")
print(len(todas), "emparejamientos")
