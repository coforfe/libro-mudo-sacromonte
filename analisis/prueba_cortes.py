"""Prueba 13: ¿se puede cortar el texto en unidades parecidas a palabras?

Uso:
  python3 -I analisis/prueba_cortes.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_cortes.py . comprobar

Corta textos reales sin espacios, cuyos cortes se conocen, y mide cuántos acierta con el tamaño del libro y con tamaños mayores. Después
corta las seis primeras caras y mira si sus unidades de tres signos o más reaparecen en 6a y 6b más de lo que explican las parejas de vecinos.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270013
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from cortes import cortar  # noqa: E402
from orden import esqueleto  # noqa: E402
from secuencias import CARAS, cadenas, como_el_trazado, con_errores, markov  # noqa: E402
from transcripcion import formas_arabes, guardar, palabras_arabe, palabras_castellano  # noqa: E402

RES = ROOT / "resultados"
CARAS.update({"6a": "prueba_caras_6a_6b", "6b": "prueba_caras_6a_6b"})
SEIS, NUEVAS = ("3b", "8a", "4a", "5a", "4b", "5b"), ("6a", "6b")
TEXTOS = ("castellano, letras", "árabe, letras", "árabe, letras sin puntos")
TAMANOS = {1: 24, 2: 12, 5: 8}      # veces el tamaño de las seis caras: textos por lengua
SUPLENTES, VECES, PROCESOS = 200, 2000, 8


def trozos(rs):
    """Cadenas seguidas de signos, sin cortes ni saltos de renglón."""
    out = []
    for r in rs:
        c = []
        for s in [*r, None]:
            if s is not None:
                c.append(s)
            elif c:
                out.append(c)
                c = []
    return out


def acierto(t):
    """Corta un texto real y compara con sus espacios verdaderos. Devuelve precisión, cobertura, F, F al azar y largo medio."""
    rs, nom, veces, i = t
    rng, ps = np.random.default_rng([SEED, i]), palabras_castellano(ROOT) if nom.startswith("castellano") else palabras_arabe(ROOT)
    rs = rs * veces
    n = sum(map(len, rs))
    j = int(rng.integers(0, len(ps) - n))
    w = ps[j:j + n]
    ini = [q == 0 for p in w for q in range(len(p))][:n]
    s = [esqueleto(f)[0] for f in formas_arabes(w)][:n] if "sin puntos" in nom else [c for p in w for c in p][:n]
    s = con_errores(s, rng)
    tabla = {c: q for q, c in enumerate(sorted(set(s)))}
    cs = trozos(como_el_trazado([(tabla[c], b) for c, b in zip(s, ini)], rs))
    p, _ = cortar([np.array([a for a, _ in c]) for c in cs], i, 400.0, 0.4)
    dentro = np.array([q > 0 for c in cs for q in range(len(c))])
    hay, si = np.array([b for c in cs for _, b in c])[dentro], p[dentro] > 0.5
    bien, tasa = (hay & si).sum(), si.mean()
    return [bien / max(si.sum(), 1), bien / hay.sum(), 2 * bien / (si.sum() + hay.sum()), 2 * tasa * hay.mean() / (tasa + hay.mean()), len(p) / (p > 0.5).sum()]


def unidades(rs, semilla):
    """{unidad de tres signos o más: veces}, con dos veces o más, y largo medio de todas las unidades."""
    cs = trozos(rs)
    tabla = {s: q for q, s in enumerate(sorted({s for c in cs for s in c}, key=str))}
    p, _ = cortar([np.array([tabla[s] for s in c]) for c in cs], semilla, 400.0, 0.4)
    out, i, total = {}, 0, 0
    for c in cs:
        b = [q for q in range(len(c)) if q == 0 or p[i + q] > 0.5] + [len(c)]
        total += len(b) - 1
        for x, y in zip(b, b[1:]):
            if y - x >= 3:
                out[tuple(c[x:y])] = out.get(tuple(c[x:y]), 0) + 1
        i += len(c)
    return {u: v for u, v in out.items() if v >= 2}, i / total


def apariciones(us, rs):
    n = 0
    for c in trozos(rs):
        for u in us:
            n += sum(tuple(c[i:i + len(u)]) == u for i in range(len(c) - len(u) + 1))
    return n


def suplente(t):
    rs, i = t
    rng = np.random.default_rng([SEED, 9, i])
    u, largo = unidades(como_el_trazado(markov(rs, sum(map(len, rs)), rng), rs), i)
    return len(u), largo


CAB = ["texto", "veces_el_tamano", "textos", "precision", "cobertura", "F", "F_al_azar", "largo_medio", "largo_5", "largo_95"]


def calibrar():
    rs = [r for v in cadenas(RES, SEIS).values() for r in v]
    t = [(rs, nom, v, 1000 * v + 100 * q + i) for v, n in TAMANOS.items() for q, nom in enumerate(TEXTOS) for i in range(n)]
    with ProcessPoolExecutor(PROCESOS) as ex:
        A = np.array(list(ex.map(acierto, t[::-1])))[::-1]
    filas = []
    for nom in TEXTOS:
        for v in TAMANOS:
            a = A[[x[1] == nom and x[2] == v for x in t]]
            filas.append([nom, v, len(a), *(round(float(q), 3) for q in a.mean(0)), *(round(float(q), 2) for q in np.percentile(a[:, 4], [5, 95]))])
            print(*filas[-1], sep=" | ")
    guardar(RES / "prueba_cortes_calibracion.csv", CAB, filas)
    pred = {
        "prueba": 13, "semilla": SEED,
        "medida_principal": "veces que las unidades de tres signos o más, halladas en las seis primeras caras, salen en 6a y 6b, frente a textos que solo siguen las parejas de 6a y 6b",
        "visto_en_los_controles": "con este tamaño los cortes no son fiables: en textos reales se acierta alrededor de un tercio de los que se proponen",
        "predicciones": {
            "P1": "las unidades reaparecen en 6a y 6b más de lo esperado: p de 0.01 o menos",
            "P2": "en las seis caras hay más unidades repetidas que en textos que solo siguen las parejas de vecinos: p de 0.01 o menos",
            "P3": "el largo medio de las unidades del libro cae entre el 5 y el 95 % de alguno de los textos reales",
        },
        "que_la_refutaria": "que las unidades no reaparezcan en 6a y 6b",
        "ya_visto": "la prueba 9, que da lo mismo con ternas en 4b y 5b; de 6a y 6b, solo el acuerdo entre lectores",
    }
    (RES / "prueba_cortes_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    rng = np.random.default_rng(SEED)
    rs, nuevas = ([r for v in cadenas(RES, c).values() for r in v] for c in (SEIS, NUEVAS))
    u, largo = unidades(rs, SEED)
    with ProcessPoolExecutor(PROCESOS) as ex:
        S = np.array(list(ex.map(suplente, [(rs, i) for i in range(SUPLENTES)], chunksize=5)))
    n = sum(map(len, nuevas))
    real, nulo = apariciones(u, nuevas), np.array([apariciones(u, como_el_trazado(markov(nuevas, n, rng), nuevas)) for _ in range(VECES)])
    p1, p2 = float((1 + (nulo >= real).sum()) / (VECES + 1)), float((1 + (S[:, 0] >= len(u)).sum()) / (SUPLENTES + 1))
    cal = [r for r in csv.DictReader((RES / "prueba_cortes_calibracion.csv").open(encoding="utf-8")) if r["veces_el_tamano"] == "1"]
    dentro = [r["texto"] for r in cal if float(r["largo_5"]) <= largo <= float(r["largo_95"])]
    filas = [["apariciones en 6a y 6b de las unidades halladas en seis caras", real, round(float(nulo.mean()), 1), round(p1, 4)],
             ["unidades distintas de tres signos o más que se repiten en seis caras", len(u), round(float(S[:, 0].mean()), 1), round(p2, 4)],
             ["largo medio de las unidades", round(largo, 2), round(float(S[:, 1].mean()), 2), ""]]
    guardar(RES / "prueba_cortes.csv", ["medida", "libro", "solo_parejas_de_vecinos", "p"], filas)
    guardar(RES / "prueba_cortes_unidades.csv", ["unidad", "veces_en_seis_caras", "veces_en_6a_y_6b"],
            sorted(([" ".join(f"{a}.{b}" for a, b in w), v, apariciones([w], nuevas)] for w, v in u.items()), key=lambda f: (-f[1], f[0])))
    ver = {"P1": p1 <= 0.01, "P2": p2 <= 0.01, "P3": bool(dentro), "largo_como_en": dentro}
    (RES / "prueba_cortes_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
