"""Añadido de la prueba 42, hecho después de ver el resultado: en el borde del renglón, ¿falta el pie de LA o falta LA entero?

Uso: python3 -I analisis/prueba_enlace_borde.py .
Para los cuerpos más frecuentes, cuántas veces son el primer o el último signo de un renglón, frente a barajar los signos dentro de cada renglón.
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from prueba_enlace import BASE, RES, SEED, renglones  # noqa: E402
from transcripcion import guardar  # noqa: E402

rs, rng, VECES = [r for r in renglones() if sum(s is not None for s in r) >= 5], np.random.default_rng([SEED, 77]), 5000
n, filas = Counter(s[0] for r in rs for s in r if s), []
for lado, k in (("derecha", -1), ("izquierda", 0)):
    w = [r for r in rs if r[k]]
    con = [c for c, v in n.most_common(12)]
    azar = np.array([[r[j][0] for j in [i for i, s in enumerate(r) if s]] [int(q * sum(s is not None for s in r))] for r in w for q in rng.random(VECES)], dtype=object).reshape(len(w), VECES)
    for c in con:
        hay, nulo = sum(r[k][0] == c for r in w), (azar == c).sum(0)
        filas.append([lado, c, len(w), hay, sum(r[k] == (c, "P") for r in w), round(float(nulo.mean()), 1), round(float((1 + (nulo <= hay).sum()) / (VECES + 1)), 4), round(float((1 + (nulo >= hay).sum()) / (VECES + 1)), 4)])
        print(*filas[-1], sep=" | ")
guardar(RES / f"{BASE}_borde.csv", ["lado", "cuerpo", "renglones", "veces_en_el_borde", "de_ellas_con_cola_P", "esperadas", "p_de_que_falte", "p_de_que_sobre"], filas)
