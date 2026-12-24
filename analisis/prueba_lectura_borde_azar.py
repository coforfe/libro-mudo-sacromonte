"""Añadido de la prueba 58, hecho después de ver el resultado: ¿deja de verse marcado el borde derecho solo por tener menos signos?

Uso: python3 -I analisis/prueba_lectura_borde_azar.py .
En vez de los signos dudosos, quita otros tantos al azar: los mismos en el último sitio de los renglones y los mismos en el resto. Y mira en qué signos del borde duda más.
"""
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_lectura_borde as p  # noqa: E402

VECES = 400
MAL = (*p.NUEVOS, "XX", "OT")


def datos():
    """Por renglón, [(forma o None, si alguna lectura duda)]."""
    return [[(p.forma(x) if x and y and p.forma(x) == p.forma(y) and x["cuerpo"] not in MAL else None, bool(x and y and (x["duda"] or y["duda"]))) for x, y in ps] for c in p.CARAS for ps in p.lecturas(c).values()]


def uno(i):
    rng, D = np.random.default_rng([p.SEED, 3, i]), datos()
    rs = [[s for s, _ in r] for r in D]
    for borde in (True, False):
        sitios = [(a, b) for a, r in enumerate(D) for b, (s, _) in enumerate(r) if s and (b == len(r) - 1) == borde]
        n = sum(D[a][b][1] for a, b in sitios)
        for q in rng.permutation(len(sitios))[:n]:
            a, b = sitios[q]
            rs[a][b] = None
    return p.ext.medir(rs, rng)[2]


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        V = np.array(list(ex.map(uno, range(VECES), chunksize=10)))
    D = datos()
    ult = [r[-1] for r in D if r[-1][0]]
    filas = [["signos leídos en el último sitio", len(ult)], ["de ellos, con alguna duda", sum(d for _, d in ult)],
             ["z del borde derecho al quitar otros tantos al azar (5 %, mediana, 95 %)", " a ".join(f"{u:.2f}" for u in np.percentile(V[:, 0], [5, 50, 95]))],
             ["parte de las veces con z de 0.55 o menos, como sin los dudosos", round(float((V[:, 0] <= .55).mean()), 3)],
             ["parte de las veces con p de 0.05 o menos", round(float((V[:, 1] <= .05).mean()), 3)]]
    c, d = Counter(s for s, _ in ult), Counter(s for s, q in ult if q)
    filas += [[f"último sitio: {'.'.join(s)}", f"{n} veces, {d[s]} con duda"] for s, n in c.most_common(10)]
    p.guardar(p.RES / f"{p.BASE}_azar.csv", ["medida", "valor"], filas)
    for f in filas:
        print(*f, sep=" | ")
