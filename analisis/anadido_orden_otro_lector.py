"""Añadido a la prueba 4, después de ver la 2: ¿aparece el orden también en la lectura del otro modelo?

Uso: python3 -I analisis/anadido_orden_otro_lector.py .
Sin predicción sellada: es exploratorio. Repite la medida principal de la prueba 4 con la lectura de Sonnet sola y con los signos en
que coinciden los dos lectores de Opus y el de Sonnet.
"""
import sys
from pathlib import Path

import numpy as np

SEED = 20270004
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from orden import Trazado, codificar, consenso, medir  # noqa: E402
from transcripcion import FORMA, MEDIDAS, guardar, leer, pares_por_renglon  # noqa: E402

RES = ROOT / "resultados"
f = MEDIDAS[FORMA]
rng = np.random.default_rng(SEED)
solo, tres = [], []
for c in ("3b", "8a"):
    o1, o2 = (leer(RES / f"prueba_acuerdo_transcripcion_{c}_pasada{p}.csv", c) for p in (1, 2))
    s = leer(RES / f"prueba_otros_lectores_{c}_sonnet1.csv", c)
    solo += consenso(s, s, FORMA)
    bien = {(r, x["x"]) for r, ps in pares_por_renglon(o1, o2).items() for x, y in ps if x and y and f(x) == f(y)}
    tres += [[f(x) if x and y and f(x) == f(y) and (r, x["x"]) in bien else None for x, y in ps] for r, ps in pares_por_renglon(o1, s).items()]
filas = []
for nombre, rs in (("Sonnet solo", solo), ("coinciden Opus 1, Opus 2 y Sonnet", tres)):
    x, k = codificar([q for r in rs for q in r if q is not None])
    t = Trazado(rs)
    v = medir(x, k, t, rng, 5000)
    filas.append([nombre, len(x), k, len(t.a), round(v[0], 4), round(v[1], 4), round(v[2], 2), round(v[3], 4)])
    print(*filas[-1], sep=" | ")
guardar(RES / "prueba_orden_signos_otro_lector.csv", ["lectura", "signos", "tipos", "parejas", "real", "barajado", "z", "p"], filas)
