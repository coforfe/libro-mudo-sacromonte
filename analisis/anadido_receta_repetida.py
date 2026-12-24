"""Añadido a la prueba 29, después de verla: ¿aguanta el resultado con otros sorteos?

Uso: python3 -I analisis/anadido_receta_repetida.py .     # después de «calibrar» y «comprobar»

El resultado de la receta completa quedó muy cerca del límite. Se repite cuatro veces con textos nuevos, con ella y sin cambiar de cara a cara (en ese caso,
con los ajustes del mismo banco y el cambio puesto a cero). Lo mismo con cuatro tandas nuevas de textos reales de cada tipo.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_receta as p  # noqa: E402
from transcripcion import guardar  # noqa: E402

VECES = 4


def main():
    d, z, filas = p.libro(), np.load(p.BANCO_NPZ), []
    v = np.array(p.medir(d, np.random.default_rng(p.SEED)))
    with ProcessPoolExecutor(8) as ex:
        for j, version in enumerate(("receta completa", "sin cambiar de cara a cara")):
            r, _, _ = p.imitar(ex, d, [v] * VECES, z["P"].tolist(), z["X"], version, 700000 + 10000 * j)
            filas += [[version, i + 1, round(q, 3), len(f), "; ".join(f)] for i, (q, f) in enumerate(r)]
        for j, tipo in enumerate(p.REALES):
            Y = np.array(list(ex.map(p.real, [(d, tipo, 20000 + 1000 * j + i) for i in range(VECES * p.NUEVOS)], chunksize=10)))
            for i in range(VECES):
                q, f = p.juzgar(v, Y[i * p.NUEVOS:(i + 1) * p.NUEVOS])
                filas.append([f"textos reales: {tipo}", i + 1, round(q, 3), len(f), "; ".join(f)])
    guardar(p.RES / "prueba_receta_repetida.csv", ["textos", "vez", "p_del_conjunto", "medidas_fuera", "cuales"], filas)
    for f in filas:
        print(*f, sep=" | ")


if __name__ == "__main__":
    main()
