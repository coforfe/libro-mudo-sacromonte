"""Añadido de la prueba 57, hecho después de ver el resultado: ¿de qué depende el cambio de la prueba 45?

Uso: python3 -I analisis/prueba_antiguas_45.py .
El método de la 45 sortea los cortes. Aquí se repite 40 veces con otros sorteos, con los signos ilegibles y sin ellos, y se mira cuántas veces se cumple cada predicción.
"""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_palabras as p  # noqa: E402

VECES = 40


def uno(t):
    sin, i = t
    rs = p.renglones()
    if sin:
        rs = [[None if s and s[0] in ("XX", "OT") else s for s in r] for r in rs]
    return p.medir(rs, np.random.default_rng([20270057, 45, i]))[0]


if __name__ == "__main__":
    with (p.RES / "prueba_palabras_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.DictReader(h))
    X = {c: np.array([[float(f[m]) for m in p.MEDIDAS] for f in F if f["control"] == c]) for c in p.CASOS}
    sinp, (lo, hi) = np.percentile(X[p.CASOS[3]][:, 0], 95), np.percentile(X[p.CASOS[2]][:, 0], [5, 95])
    corte = max(np.percentile(X[p.CASOS[0]][:, 1], 5), np.percentile(X[p.CASOS[1]][:, 1], 95))
    filas = []
    with ProcessPoolExecutor(8) as ex:
        for sin in (False, True):
            V = np.array(list(ex.map(uno, [(sin, i) for i in range(VECES)])))
            filas.append(["sin ilegibles" if sin else "con ilegibles", VECES, *(" a ".join(f"{u:.3f}" for u in np.percentile(V[:, q], [5, 50, 95])) for q in (0, 1)),
                          *(round(float(x.mean()), 2) for x in (V[:, 0] > sinp, (V[:, 0] >= lo) & (V[:, 0] <= hi), V[:, 1] < corte)),
                          *(round(float((V[:, 1] > np.percentile(X[c][:, 1], 95)).mean()), 2) for c in p.CASOS[1:])])
            print(*filas[-1], sep=" | ")
    p.guardar(p.RES / "prueba_antiguas_45.csv", ["signos", "sorteos", "ayuda de las piezas", "cortes en los finales de renglón", "se cumple P1", "se cumple P2", "se cumple P3", *(f"cortes por encima del 95 %: {c}" for c in p.CASOS[1:])], filas)
