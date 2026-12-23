"""Añadido a la prueba 16, después de ver el resultado: ¿es una clave de verdad la única combinación que pasa el umbral?

Uso: python3 -I analisis/anadido_clave_estable.py .

Repite la búsqueda con 20 puntos de partida distintos. En un texto con clave, las búsquedas llegan siempre a la misma; si no la hay, cada una
da otra. Mide en qué parte de los signos reservados coinciden dos búsquedas, en el libro y en textos con y sin clave, y cuánto ganan.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_clave as pc  # noqa: E402
from orden import codificar  # noqa: E402
from secuencias import como_el_trazado, con_errores, markov  # noqa: E402

SEED, PARTIDAS, TEXTOS, L = 20270116, 20, 10, "árabe sin puntos"


def coincidencia(t):
    """Media de signos con la misma letra entre parejas de búsquedas, y ventaja mediana y máxima."""
    r1, r2, nom = t
    v = [pc.ajustar(r1, r2, L, 1000 + i) for i in range(PARTIDAS)]
    xb = v[0][3]
    g = [a[0][0] for a in v]
    return nom, float(np.mean([(a[1][xb] == b[1][xb]).mean() for a, b in combinations(v, 2)])), float(np.median(g)), float(max(g)), float(min(g))


def main():
    r1, r2 = (pc.renglones(c, "forma y puntos") for c in (pc.BUSCA, pc.MIDE))
    n1, n2 = sum(map(len, r1)), sum(map(len, r2))
    tareas = [(pc.reves(r1), pc.reves(r2), "libro, derecha a izquierda"), (r1, r2, "libro, izquierda a derecha")]
    for i in range(TEXTOS):
        rng = np.random.default_rng([SEED, i])
        for texto, s in pc.lenguas()[L][2].items():
            j = int(rng.integers(0, len(s) - n1 - n2))
            for modo in ("un signo por letra", "dos signos por letra"):
                x = [(c, int(rng.integers(2)) if modo.startswith("dos") else 0) for c in s[j:j + n1 + n2]]
                y = con_errores(codificar(x)[0], rng)
                tareas.append((como_el_trazado(y[:n1], r1), como_el_trazado(y[n1:], r2), f"{texto}, {modo}"))
        s = codificar([f"{c}" for c in markov(pc.reves(r1), n1 + n2, rng)])[0]
        tareas.append((como_el_trazado(s[:n1], r1), como_el_trazado(s[n1:], r2), "solo parejas de vecinos del libro"))
    with ProcessPoolExecutor(8) as ex:
        v = list(ex.map(coincidencia, tareas))
    filas = []
    for nom in dict.fromkeys(a[0] for a in v):
        q = np.array([a[1:] for a in v if a[0] == nom])
        filas.append([nom, len(q), *(round(float(x), 3) for x in (np.median(q[:, 0]), q[:, 0].min(), q[:, 0].max(), np.median(q[:, 1]), q[:, 3].min(), q[:, 2].max()))])
        print(*filas[-1], sep=" | ")
    pc.guardar(ROOT / "resultados/prueba_clave_estable.csv", ["texto", "textos", "coincidencia_mediana", "coincidencia_minima", "coincidencia_maxima", "ventaja_mediana", "ventaja_minima", "ventaja_maxima"], filas)


if __name__ == "__main__":
    main()
