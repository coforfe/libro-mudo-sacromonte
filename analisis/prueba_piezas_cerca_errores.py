"""Añadido de la prueba 55, hecho después de ver el resultado: ¿dejan de ayudar las piezas si se lee peor o si hay más signos por letra?

Uso: python3 -I analisis/prueba_piezas_cerca_errores.py .
Los textos reales de la prueba 55 iban en letras, unas 25, y el libro tiene unas 60 formas. Aquí se escriben con los signos del libro, varios por letra. Y tanto a ellos como a
las palabras inventadas se les cambia el 10, el 20 o el 30 % de los signos por otros.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_piezas_cerca as p  # noqa: E402
import prueba_bordes as bor  # noqa: E402

TEXTOS, ERRORES = 48, (0.10, 0.20, 0.30)
CASOS = ("texto real, con los signos del libro", "palabras inventadas")
bor.medir = lambda rs, rng: [[s and s[0] for s in r] for r in rs]
bor.SEED = p.SEED


def uno(t):
    caras_rs, ajuste, caso, error, i = t
    rng = np.random.default_rng([p.SEED, 7, caso, i])
    if caso == 0:
        bor.con_errores = lambda x, r, tasa: p.con_errores(x, r, error)
        rs = bor.control((bor.renglones(), bor.CASOS[0], 2 * i))
    else:
        formas, q, _ = p.pr.datos(p.pr.libro())
        filas = [f for c, _ in p.receta_enteras.renglones(ajuste, caras_rs, formas, q, rng) for f in c]
        y, k, hueco, rs = p.con_errores([s for f in filas for s in f], rng, error), 0, np.mean([s is None for c in caras_rs for r in c for s in r]), []
        for f in filas:
            rs.append([None if rng.random() < hueco else y[k + a] for a in range(len(f))])
            k += len(f)
    caras, k = [], 0
    for c in caras_rs:
        caras.append(rs[k:k + len(c)])
        k += len(c)
    return p.medir(caras, rng)[:3]


if __name__ == "__main__":
    caras_rs, A = p.libro(), p.ajustados.ajustes()[0]
    v = p.medir(caras_rs, np.random.default_rng(p.SEED))
    filas = []
    with ProcessPoolExecutor(8) as ex:
        for caso, c in enumerate(CASOS):
            for e in ERRORES:
                X = np.array(list(ex.map(uno, [(caras_rs, A[i], caso, e, i) for i in range(TEXTOS)], chunksize=2)))
                filas.append([c, round(100 * e), TEXTOS, *(" a ".join(f"{u:.3f}" for u in np.percentile(X[:, q], [5, 50, 95])) for q in (0, 1)), *(round(float((X[:, q] <= v[q]).mean()), 2) for q in (0, 1))])
                print(*filas[-1], sep=" | ")
    p.guardar(p.RES / f"{p.BASE}_errores.csv", ["control", "signos cambiados (%)", "textos", *p.MEDIDAS[:2], "por debajo del libro, todo el libro", "por debajo del libro, misma cara"], filas)
