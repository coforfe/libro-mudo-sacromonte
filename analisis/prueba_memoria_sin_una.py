"""Añadido de la prueba 41, hecho después de ver el resultado: ¿viene de una sola cara que las secuencias vuelvan más dentro de su cara?

Uso: python3 -I analisis/prueba_memoria_sin_una.py .
Repite la curva de distancias quitando una cara cada vez, y con las tres más distintas de la prueba 26 fuera.
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from prueba_memoria import BASE, RES, TRAMOS, curva  # noqa: E402
from secuencias import CARAS, cadenas  # noqa: E402
from transcripcion import guardar  # noqa: E402

d = cadenas(RES, tuple(CARAS))
filas = []
for fuera in [(), *((c,) for c in d), ("3b", "6a", "8a")]:
    x = curva([rs for c, rs in d.items() if c not in fuera])[0]
    filas.append([" ".join(fuera) or "ninguna", *(round(float(np.exp(q)), 2) for q in x)])
    print(*filas[-1], sep=" | ")
guardar(RES / f"{BASE}_sin_una.csv", ["cara_quitada", *TRAMOS], filas)
