"""¿Basta el texto del Libro Mudo para distinguir una lengua de una sucesión de signos al azar?

Uso: python3 -I analisis/potencia.py .
Toma trozos de textos reales del tamaño estimado, les añade errores de transcripción y mide la
información mutua entre signos vecinos frente a 200 barajados. Tres casos: sustitución simple,
sustitución con tres homófonos por letra, y control negativo (el mismo trozo ya barajado).
Detecta ORDEN entre signos, no demuestra que haya un mensaje: un texto inventado a mano también
puede tener orden.
"""
import csv, re, sys, unicodedata
from pathlib import Path
import numpy as np

raiz = Path(sys.argv[1])
SEED = 20261223
rng = np.random.default_rng(SEED)
N_BAR, N_REP, ALFA = 200, 40, 0.01


def arabe():
    t = (raiz / "datos/referencia/openiti_ar_ibnbattuta_rihla.txt").read_text(encoding="utf-8")
    t = t.split("#META#Header#End#")[-1]
    return [c for c in t if "\u0621" <= c <= "\u064a" and c != "\u0640"]


def espanol():
    t = (raiz / "datos/referencia/pg2000_es_quijote.txt").read_text(encoding="utf-8")
    t = t[t.index("En un lugar de la Mancha"):t.rindex("*** END")]
    t = unicodedata.normalize("NFD", t.lower())
    return [c for c in t if "a" <= c <= "z"]


def codificar(s):
    tabla = {c: i for i, c in enumerate(sorted(set(s)))}
    return np.array([tabla[c] for c in s]), len(tabla)


def im(x, k):
    m = np.bincount(x[:-1] * k + x[1:], minlength=k * k).reshape(k, k) / (len(x) - 1)
    p, q = m.sum(1, keepdims=True), m.sum(0, keepdims=True)
    n = m > 0
    return float((m[n] * np.log2(m[n] / (p @ q)[n])).sum())


filas = []
for nombre, lector in [("arabe_ibn_battuta", arabe), ("espanol_quijote", espanol)]:
    base, k0 = codificar(lector())
    for caso in ["simple", "homofonos3", "azar"]:
        for n in [500, 1000, 2000, 2800]:
            for error in [0.0, 0.1, 0.2, 0.3]:
                detecta, zs = 0, []
                for _ in range(N_REP):
                    i = rng.integers(0, len(base) - n)
                    x, k = base[i:i + n].copy(), k0
                    if caso == "homofonos3":
                        x, k = x * 3 + rng.integers(0, 3, n), k0 * 3
                    if caso == "azar":
                        x = rng.permutation(x)
                    mal = rng.random(n) < error
                    x[mal] = rng.choice(x, mal.sum())
                    real = im(x, k)
                    nulo = np.array([im(rng.permutation(x), k) for _ in range(N_BAR)])
                    detecta += (1 + (nulo >= real).sum()) / (N_BAR + 1) <= ALFA
                    zs.append((real - nulo.mean()) / nulo.std())
                filas.append([nombre, caso, n, error, N_REP, round(detecta / N_REP, 3), round(float(np.median(zs)), 1)])
with (raiz / "resultados/potencia.csv").open("w", newline="") as h:
    w = csv.writer(h)
    w.writerow(["texto", "caso", "signos", "error_transcripcion", "repeticiones", "fraccion_detectada_p01", "z_mediana"])
    w.writerows(filas)
for f in filas:
    if f[2] in (1000, 2800):
        print(*f)
