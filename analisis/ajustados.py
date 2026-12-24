"""Ajustes de los tres modelos de la prueba 37, para las pruebas 50 y 51. No se ejecuta solo.

Son los mismos 400 ajustes por modelo, con los mismos sorteos. Se guardan en datos/derivados (fuera de git); si no están, se rehacen en unos 3 minutos."""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import prueba_tres_modelos as tres

pr = tres.pr
NPZ = tres.ROOT / "datos/derivados/ajustes_tres_modelos.npz"


def ajustes():
    """[modelo][texto]: lista de parámetros."""
    if not NPZ.exists():
        d, A = pr.libro(), []
        v = np.array(tres.medir(d, np.random.default_rng(pr.SEED)))
        with ProcessPoolExecutor(8) as ex:
            for m in range(3):
                rng = np.random.default_rng([tres.SEED, m])
                P = [tres.sortear(m, rng) for _ in range(tres.BANCO)]
                X = np.array(list(ex.map(tres.hacer, [(d, m, p, 1000000 * (m + 1) + i) for i, p in enumerate(P)], chunksize=20)))
                o = np.argsort((np.clip((X - v) / pr.escala(X)[1], -6, 6) ** 2).sum(1))[:pr.ELEGIDOS]
                A.append(np.array([tres.mover(m, list(P[o[int(rng.integers(pr.ELEGIDOS))]]), rng) for _ in range(tres.NUEVOS)]))
        np.savez_compressed(NPZ, **{f"m{m}": a for m, a in enumerate(A)})
    Z = np.load(NPZ)
    return [[list(map(float, p)) for p in Z[f"m{m}"]] for m in range(3)]
