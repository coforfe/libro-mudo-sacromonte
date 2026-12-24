"""Añadido a la prueba 28, después de ver el resultado: ¿copia, o varios textos distintos juntos?

Uso: python3 -I analisis/anadido_copia_o_varios_textos.py .

1. Añade textos reales con un libro o una lengua distinta en cada cara, y con un trozo distinto cada tres renglones.
2. Repite la comparación sin las dos medidas que dependen de las diferencias entre caras.
"""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_copia as p  # noqa: E402
from secuencias import cadenas, con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

SEED, TEXTOS = 20270128, 48
TIPOS = ("un libro distinto en cada cara", "una lengua distinta en cada cara", "un trozo distinto cada tres renglones")


def control(t):
    caras_rs, tipo, i = t
    rng, T = np.random.default_rng([SEED, i]), p.pi.libros()

    def trozo(s, k):
        j = int(rng.integers(0, len(s) - k))
        return list(s[j:j + k])
    l, out = ("árabe", "italiano", "catalán")[i % 3], {}
    orden = [str(x) for x in rng.permutation(sorted(T))]
    for q, (c, rs) in enumerate(caras_rs.items()):
        n = [len(r) for r in rs]
        if tipo == TIPOS[0]:
            x = trozo(T[l][q % 2], sum(n))
        elif tipo == TIPOS[1]:
            x = trozo(T[orden[q % len(orden)]][0], sum(n))
        else:
            x = [a for g in range(0, len(n), 3) for a in trozo(T[l][int(rng.integers(2))], sum(n[g:g + 3]))]
        y, k, out[c] = con_errores([str(a) for a in x], rng, 0.10), 0, []
        for r in rs:
            out[c].append([None if s is None else y[k + j] for j, s in enumerate(r)])
            k += len(r)
    return p.medir(out, rng)


def main():
    libro = cadenas(p.RES, tuple(p.pi.CARAS))
    t = [(libro, a, 1000 * q + i) for q, a in enumerate(TIPOS) for i in range(TEXTOS)]
    with ProcessPoolExecutor(8) as ex:
        N = np.array(list(ex.map(control, t, chunksize=4)))
    with (p.RES / "prueba_copia_perfiles.csv").open(encoding="utf-8") as h:
        P = list(csv.DictReader(h))
    X = np.vstack([np.array([[float(f[m]) for m in p.MEDIDAS] for f in P]), N])
    y = np.array([f["grupo"] for f in P] + ["varios textos reales"] * len(N))
    v, filas = np.array(p.medir(libro, np.random.default_rng(p.SEED))), []
    for nom, cols in (("las ocho medidas", range(8)), ("solo dentro de cada cara", range(6))):
        cols = list(cols)
        s, grupos = X[:, cols].std(0), sorted(set(y))
        peso = {g: 1 / (y == g).sum() for g in grupos}

        def voto(u, fuera=None):
            d = (((X[:, cols] - u) / s) ** 2).sum(1)
            if fuera is not None:
                d[fuera] = np.inf
            w = y[np.argsort(d)[:15]]
            return {g: sum(peso[a] for a in w if a == g) / sum(peso[a] for a in w) for g in grupos}
        bien = {g: np.mean([max(q := voto(X[i, cols], i), key=q.get) == g for i in np.where(y == g)[0]]) for g in grupos}
        w = voto(v[cols])
        filas += [[nom, g, round(float(w[g]), 3), round(float(bien[g]), 3)] for g in grupos]
    guardar(p.RES / "prueba_copia_o_varios_textos.csv", ["medidas", "grupo", "voto_del_libro", "acierto_en_controles"], filas)
    f2 = [[a, m, *(round(float(q), 2) for q in np.percentile(N[TEXTOS * i:TEXTOS * (i + 1), j], [5, 50, 95])), round(float(v[j]), 2)] for i, a in enumerate(TIPOS) for j, m in enumerate(p.MEDIDAS)]
    guardar(p.RES / "prueba_copia_varios_textos.csv", ["control", "medida", "5 %", "mediana", "95 %", "libro"], f2)
    for f in filas + f2:
        print(*f, sep=" | ")


if __name__ == "__main__":
    main()
