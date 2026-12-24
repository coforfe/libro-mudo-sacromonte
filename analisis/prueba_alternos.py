"""Prueba 35: ¿se parecen más los renglones alternos?

Uso:
  python3 -I analisis/prueba_alternos.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_alternos.py . comprobar

La prueba 28 encontró, sin buscarlo, que los renglones separados por uno se parecen. Si hay alternancia, también se parecerán los que están a cuatro y a seis
renglones, y menos los que están a tres y a cinco: esas distancias no se han mirado. Además, si el sentido de la escritura cambiara de un renglón a otro, las
secuencias de los renglones impares saldrían al revés en los pares.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270035
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_caras_iguales as pi  # noqa: E402
from secuencias import CARAS, cadenas, con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, VECES, TEXTOS, LEJOS = ROOT / "resultados", "prueba_alternos", 500, 60, 8
CASOS = ("un solo texto seguido", "dos lenguas en renglones alternos", "dos libros en renglones alternos", "sentido que cambia en cada renglón")
MEDIDAS = ("signos, a 4 y 6 frente a 3 y 5", "secuencias, a 4 y 6 frente a 3 y 5", "secuencias al revés entre pares e impares")


def comunes(rs, al_reves):
    """Secuencias de tres signos en común entre cada dos renglones; con al_reves, las de uno se leen al revés."""
    n, donde = len(rs), {}
    T = [[tuple(r[j:j + 3]) for j in range(len(r) - 2) if None not in r[j:j + 3]] for r in rs]
    for i, t in enumerate(T):
        for g in t:
            donde.setdefault(g, np.zeros(n))[i] += 1
    M = np.zeros((n, n))
    for i, t in enumerate(T):
        for g in t:
            g = g[::-1] if al_reves else g
            if g in donde and not (al_reves and g == g[::-1]):
                M[i] += donde[g]
    k = np.array([max(1, len(t)) for t in T])
    np.fill_diagonal(M, 0)
    return M / np.sqrt(np.outer(k, k))


def parecido(rs, cara):
    """Parecido en los signos, descontados el largo del renglón y lo que tiene de propio cada cara."""
    tabla = {s: i for i, s in enumerate(sorted({s for r in rs for s in r if s is not None}, key=str))}
    F, S = np.zeros((len(rs), len(tabla))), np.zeros((len(rs), len(rs)))
    for i, r in enumerate(rs):
        for s in r:
            if s is not None:
                F[i, tabla[s]] += 1
    for c in range(cara.max() + 1):
        m = cara == c
        p = F[m].sum(0) / F[m].sum()
        z = F[m].sum(1, keepdims=True)
        r = (F[m][:, p > 0] - z * p[p > 0]) / np.sqrt(p[p > 0] * np.maximum(z, 1))
        S[np.ix_(m, m)] = r @ r.T
    return S


def medir(d, rng):
    rs, cara = [r for v in d.values() for r in v], np.array([i for i, v in enumerate(d.values()) for _ in v])
    n, puesto = len(rs), np.concatenate([np.arange(len(v)) for v in d.values()])
    S, T, R = parecido(rs, cara), comunes(rs, False), comunes(rs, True)
    misma = cara[:, None] == cara[None]
    dist = np.where(misma, np.abs(puesto[:, None] - puesto[None]), 0)

    def por(M, o):
        return np.array([M[np.ix_(o, o)][dist == k].mean() for k in range(1, LEJOS + 1)])

    def notas(o):
        a, b = por(S, o), por(T, o)
        r = R[np.ix_(o, o)]
        x, y = (misma & (dist % 2 == 1)), (misma & (dist % 2 == 0) & (dist > 0))
        return np.array([a[[3, 5]].mean() - a[[2, 4]].mean(), b[[3, 5]].mean() - b[[2, 4]].mean(), r[x].mean() - r[y].mean()]), a, b
    real, a, b = notas(np.arange(n))
    sim = [notas(np.lexsort((rng.random(n), cara))) for _ in range(VECES)]
    N, A, B = (np.array([s[q] for s in sim]) for q in (0, 1, 2))
    z = (real - N.mean(0)) / (N.std(0) + 1e-12)
    p = (1 + (N >= real - 1e-12).sum(0)) / (len(N) + 1)
    return z, p, (a - A.mean(0)) / (A.std(0) + 1e-12), (b - B.mean(0)) / (B.std(0) + 1e-12)


def control(t):
    d, caso, i = t
    rng, T = np.random.default_rng([SEED, i]), pi.libros()
    n = sum(len(r) for v in d.values() for r in v)

    def desde(s):
        j = int(rng.integers(0, len(s) - n))
        return list(s[j:j + n])
    if caso in (CASOS[0], CASOS[3]):
        l = sorted(T)[i % len(T)]
        x = desde(T[l][int(rng.integers(len(T[l])))])
        F = [x, x]
    elif caso == CASOS[1]:
        a, b = (("castellano", "latín"), ("italiano", "catalán"), ("castellano", "catalán"))[i % 3]
        F = [desde(T[a][0]), desde(T[b][0])]
    else:
        l = ("árabe", "italiano", "catalán")[i % 3]
        F = [desde(T[l][0]), desde(T[l][1])]
    out, k = {}, 0
    for c, rs in d.items():
        out[c] = []
        for q, r in enumerate(rs):
            w = F[q % 2][k:k + len(r)]
            out[c].append(w[::-1] if caso == CASOS[3] and q % 2 else w)
            k += len(r)
    y, k = con_errores([str(s) for v in out.values() for r in v for s in r], rng, 0.10), 0
    for c, rs in d.items():
        for q, r in enumerate(rs):
            out[c][q] = [None if s is None else y[k + j] for j, s in enumerate(r)]
            k += len(r)
    z, p, *_ = medir(out, rng)
    return [*z, *p]


def calibrar():
    d = cadenas(RES, tuple(CARAS))
    with ProcessPoolExecutor(8) as ex:
        V = np.array(list(ex.map(control, [(d, c, 1000 * q + i) for q, c in enumerate(CASOS) for i in range(TEXTOS)], chunksize=3)))
    filas = []
    for q, c in enumerate(CASOS):
        w = V[q * TEXTOS:(q + 1) * TEXTOS]
        filas += [[c, m, TEXTOS, *(round(float(a), 2) for a in np.percentile(w[:, k], [5, 50, 95])), round(float((w[:, 3 + k] <= .05).mean()), 2)] for k, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "medida", "textos", "z_5", "z_mediana", "z_95", "detectado"], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 35, "semilla": SEED,
        "medida_principal": "parecido entre renglones a cuatro y a seis de distancia, menos el de los que están a tres y a cinco, frente a desordenar los renglones de cada cara",
        "predicciones": {
            "P1": "no hay alternancia en los signos: p por encima de 0.05",
            "P2": "ni en las secuencias: p por encima de 0.05",
            "P3": "el sentido no cambia de un renglón a otro: p por encima de 0.05",
        },
        "que_la_refutaria": "que los renglones a cuatro y a seis se parezcan claramente más que los que están a tres y a cinco",
        "limite_conocido": "cada cara tiene entre 7 y 10 renglones: hay pocas parejas a seis de distancia",
        "ya_visto": "la prueba 28: el parecido a uno y a dos renglones; no el de tres en adelante",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    z, p, a, b = medir(cadenas(RES, tuple(CARAS)), np.random.default_rng(SEED))
    guardar(RES / f"{BASE}.csv", ["medida", "z", "p"], [[m, round(float(x), 2), round(float(y), 4)] for m, x, y in zip(MEDIDAS, z, p)])
    guardar(RES / f"{BASE}_distancias.csv", ["distancia", "z_signos", "z_secuencias"], [[k + 1, round(float(x), 2), round(float(y), 2)] for k, (x, y) in enumerate(zip(a, b))])
    ver = {f"P{k + 1}": bool(q > .05) for k, q in enumerate(p)}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(z.round(2), p.round(4), a.round(1), b.round(1), ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
