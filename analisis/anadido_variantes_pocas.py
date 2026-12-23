"""Añadido a la prueba 14, después de ver el resultado: ¿se detectarían los signos equivalentes si solo hubiera nueve parejas, como en el libro?

Uso: python3 -I analisis/anadido_variantes_pocas.py .

El libro solo tiene nueve parejas de igual cuerpo entre sus signos frecuentes; los controles de la prueba tenían unas quince. Aquí solo nueve
letras, elegidas al azar entre las frecuentes, se escriben con dos signos.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_variantes as pv  # noqa: E402
from orden import textos  # noqa: E402
from secuencias import cadenas, como_el_trazado, con_errores  # noqa: E402

SEED, TEXTOS, PAREJAS = 20270114, 40, 9
NOMBRES = ("castellano, letras", "árabe, letras", "árabe, letras sin puntos")


def uno(t):
    rs, nom, i = t
    rng, s, n = np.random.default_rng([SEED, i]), textos(ROOT)[nom], sum(map(len, rs))
    j = int(rng.integers(0, len(s) - n))
    s = s[j:j + n]
    hay = [c for c in sorted(set(s)) if s.count(c) >= 45]
    dobles = {hay[q] for q in rng.permutation(len(hay))[:PAREJAS]}
    s = [(c, int(rng.integers(2)) if c in dobles else 0) for c in s]
    tabla = {c: q for q, c in enumerate(sorted(set(s)))}
    inv = {q: c for c, q in tabla.items()}
    signos, m = pv.parejas(como_el_trazado(con_errores([tabla[c] for c in s], rng), rs))
    c = [inv[q][0] for q in signos]
    a, p = pv.contraste(m, c, rng)
    return len(c) - len(set(c)), a, p


def main():
    rs = [r for v in cadenas(pv.RES, pv.SEIS + pv.NUEVAS).values() for r in v]
    t = [(rs, nom, 100 * q + i) for q, nom in enumerate(NOMBRES) for i in range(TEXTOS)]
    with ProcessPoolExecutor(8) as ex:
        v = np.array(list(ex.map(uno, t, chunksize=5)))
    filas = []
    for q, nom in enumerate(NOMBRES):
        a = v[q * TEXTOS:(q + 1) * TEXTOS]
        filas.append([nom, TEXTOS, round(float(a[:, 0].mean()), 1), round(float(np.median(a[:, 1])), 3), round(float(np.percentile(a[:, 1], 5)), 3), round(float((a[:, 2] <= 0.01).mean()), 3)])
        print(*filas[-1], sep=" | ")
    pv.guardar(pv.RES / "prueba_variantes_pocas.csv", ["texto", "textos", "parejas_medias", "area_mediana", "area_5", "parte_con_p_menor_0.01"], filas)


if __name__ == "__main__":
    main()
