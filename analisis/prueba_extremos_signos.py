"""Añadido de la prueba 50, hecho después de ver el resultado: ¿depende de un solo signo lo que pasa en el borde derecho?

Uso: python3 -I analisis/prueba_extremos_signos.py .
Repite la medida del borde derecho tapando cada uno de los signos más frecuentes, y con cada mitad de las caras por separado.
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_extremos as p  # noqa: E402

rs, filas = p.renglones(), []
n = Counter(s for r in rs for s in r if s)
casos = {"todo": rs, "renglones pares": rs[::2], "renglones impares": rs[1::2]}
for s, _ in n.most_common(12):
    casos[f"sin {s}"] = [[None if q == s else q for q in r] for r in rs]
casos["sin ninguna forma de LA"] = [[None if q and q.split(".")[0] == "LA" else q for q in r] for r in rs]
for c, x in casos.items():
    v = p.medir(x, np.random.default_rng([p.SEED, 5]))
    filas.append([c, round(v[2][0], 2), round(v[2][1], 4), round(v[0][0], 2), round(v[0][1], 4)])
    print(*filas[-1], sep=" | ")
p.guardar(p.RES / f"{p.BASE}_signos.csv", ["caso", "z_derecha", "p_derecha", "z_izquierda", "p_izquierda"], filas)
