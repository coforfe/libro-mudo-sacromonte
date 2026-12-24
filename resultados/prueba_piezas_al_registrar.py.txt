"""Prueba 39: ¿se comportan los trozos repetidos como palabras o como frases copiadas?

Uso:
  python3 -I analisis/prueba_piezas.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_piezas.py . comprobar

Una palabra es corta y sale entre vecinos distintos; una frase copiada sigue igual muchos signos y sale casi siempre entre los mismos vecinos. Se cuentan las
parejas de trozos iguales de 2 a 8 signos, y entre los que salen tres veces o más, cuántos signos distintos llevan a cada lado. La regla aprende con textos
de palabras (reales e inventadas) y textos con frases copiadas, y solo mira cómo caen los recuentos al alargar el trozo, no cuántas repeticiones hay.
"""
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270039
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_receta as pr  # noqa: E402
import receta  # noqa: E402
from secuencias import CARAS, cadenas, como_el_trazado, con_errores, markov  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS, LARGOS = ROOT / "resultados", "prueba_piezas", 200, range(2, 9)
CASOS = ("palabras de textos reales", "palabras inventadas", "frases copiadas sobre texto sin palabras", "frases copiadas sobre texto real")
MEDIDAS = (*(f"parejas de {n} por cada una de {n - 1}" for n in list(LARGOS)[1:]), "vecinos distintos a la izquierda", "vecinos distintos a la derecha")


def medir(rs):
    N, v = [], []
    for n in LARGOS:
        c = Counter(tuple(r[i:i + n]) for r in rs for i in range(len(r) - n + 1) if None not in r[i:i + n])
        N.append(sum(k * (k - 1) / 2 for k in c.values()))
    v = [float(np.log((b + 0.5) / (a + 0.5))) for a, b in zip(N, N[1:])]
    for lado in (-1, 3):
        d = {}
        for r in rs:
            for i in range(len(r) - 2):
                j = i + lado
                if None not in r[i:i + 3] and 0 <= j < len(r) and r[j] is not None:
                    d.setdefault(tuple(r[i:i + 3]), []).append(r[j])
        w = [q for q in d.values() if len(q) >= 3]
        # Probabilidad de que dos apariciones lleven a ese lado signos distintos
        v.append(float(np.mean([1 - sum(k * (k - 1) for k in Counter(q).values()) / len(q) / (len(q) - 1) for q in w])) if w else 1.0)
    return v, N


def control(t):
    rs, d, ajustes, caso, i = t
    rng, T, n = np.random.default_rng([SEED, CASOS.index(caso), i]), pr.pi.libros(), sum(map(len, rs))
    l = sorted(T)[i % len(T)]
    s = T[l][int(rng.integers(len(T[l])))]
    j = int(rng.integers(0, len(s) - 6 * n))
    if caso == CASOS[0]:
        x = list(s[j:j + n])
    elif caso == CASOS[1]:
        par = [0.0 if k == "cambio" else v for k, v in zip(receta.NOMBRES, ajustes[int(rng.integers(len(ajustes)))])]
        formas, p, puntos = pr.datos(d)
        x = [formas[f] for c in receta.escribir(par, [n], p, puntos, rng) for f, _ in c]
    else:
        base = markov(rs, 3 * n, rng) if caso == CASOS[2] else list(s[j:j + 3 * n])
        K, parte = int(rng.integers(3, 30)), rng.uniform(0.15, 0.6)
        F = []
        for _ in range(K):
            a = int(rng.integers(2 * n, 3 * n - 30))
            F.append(base[a:a + int(rng.integers(10, 26))])
        x, k = [], 0
        while len(x) < n:
            if rng.random() < parte:
                x += F[int(rng.integers(K))]
            else:
                q = int(rng.integers(10, 26))
                x += base[k:k + q]
                k += q
        x = x[:n]
    y = np.empty(n, dtype=object)
    y[:] = x
    return medir(como_el_trazado(list(con_errores(y, rng, 0.10)), rs))[0]


def regla(A, B):
    """Regla lineal: negativa, palabras; positiva, frases."""
    X = np.vstack([A, B])
    m, s = X.mean(0), X.std(0) + 1e-9
    a, b = (A - m) / s, (B - m) / s
    w = np.linalg.solve((np.cov(a.T) + np.cov(b.T)) / 2 + 0.1 * np.eye(len(m)), b.mean(0) - a.mean(0))
    return lambda V: ((np.atleast_2d(V) - m) / s) @ w - w @ (a.mean(0) + b.mean(0)) / 2


def renglones():
    return [r for q in cadenas(RES, tuple(CARAS)).values() for r in q]


def calibrar():
    rs, d = renglones(), pr.libro()
    Z = np.load(pr.BANCO_NPZ)
    v = np.array(pr.medir(d, np.random.default_rng(pr.SEED)))
    o = np.argsort((np.clip((Z["X"] - v) / pr.escala(Z["X"])[1], -6, 6) ** 2).sum(1))[:pr.ELEGIDOS]
    ajustes = [list(map(float, Z["P"][q])) for q in o]
    with ProcessPoolExecutor(8) as ex:
        V = np.array(list(ex.map(control, [(rs, d, ajustes, c, i) for c in CASOS for i in range(TEXTOS)], chunksize=10)))
    g, nota = np.repeat(range(4), TEXTOS), np.zeros(4 * TEXTOS)
    for k in range(5):
        dentro = np.tile(np.arange(TEXTOS) % 5 != k, 4)
        nota[~dentro] = regla(V[dentro & (g < 2)], V[dentro & (g >= 2)])(V[~dentro])
    filas = [[c, TEXTOS, *(round(float(q), 2) for q in np.percentile(nota[g == j], [5, 50, 95])), round(float((nota[g == j] > 0).mean()), 2)] for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "textos", "nota_5", "nota_mediana", "nota_95", "del_lado_de_las_frases"], filas)
    guardar(RES / f"{BASE}_controles.csv", ["control", *MEDIDAS], [[CASOS[j], *(round(float(q), 4) for q in x)] for j, x in zip(g, V)])
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 39, "semilla": SEED,
        "medida_principal": "nota del libro en la regla que separa textos de palabras (negativa) de textos con frases copiadas (positiva)",
        "predicciones": {
            "P1": "el libro queda del lado de las palabras: nota negativa",
            "P2": "su nota queda por debajo del 5 % más bajo de los textos con frases copiadas, en las dos clases",
            "P3": "a la derecha y a la izquierda de los trozos repetidos hay signos tan variados como en las palabras: dentro de su 90 % central",
        },
        "que_la_refutaria": "que los trozos repetidos salgan casi siempre con los mismos vecinos",
        "limite_conocido": "no separa palabras reales de inventadas: las dos son palabras",
        "ya_visto": "las pruebas 7, 9, 13, 21, 32 y 33; ninguna de estas medidas en el libro",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    import csv
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        C = {c: [] for c in CASOS}
        for f in csv.DictReader(h):
            C[f["control"]].append([float(f[m]) for m in MEDIDAS])
    C = {c: np.array(x) for c, x in C.items()}
    with (RES / f"{BASE}_calibracion.csv").open(encoding="utf-8") as h:
        bajo = {f["control"]: float(f["nota_5"]) for f in csv.DictReader(h)}
    v, N = medir(renglones())
    nota = float(regla(np.vstack([C[c] for c in CASOS[:2]]), np.vstack([C[c] for c in CASOS[2:]]))(v)[0])
    filas = [[m, round(v[i], 3), *(round(float(np.median(C[c][:, i])), 3) for c in CASOS)] for i, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}.csv", ["medida", "libro", *CASOS], filas)
    guardar(RES / f"{BASE}_largos.csv", ["signos_seguidos", "parejas_de_trozos_iguales"], [[n, int(x)] for n, x in zip(LARGOS, N)])
    pal = np.vstack([C[c] for c in CASOS[:2]])[:, -2:]
    lo, hi = np.percentile(pal, [5, 95], axis=0)
    ver = {"nota": round(nota, 2), "P1": nota < 0, "P2": nota < min(bajo[c] for c in CASOS[2:]), "P3": bool(((lo <= v[-2:]) & (v[-2:] <= hi)).all())}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(N, ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
