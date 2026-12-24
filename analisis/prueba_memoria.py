"""Prueba 41: ¿hasta dónde llega la memoria de quien escribe?

Uso:
  python3 -I analisis/prueba_memoria.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_memoria.py . comprobar

Se mira a cuántos signos de distancia vuelve cada secuencia de tres dentro de su cara, y se compara con lo que se repite entre caras distintas. La distancia corta
se compara además con cambiar de orden los renglones de cada cara. Controles: la receta de la prueba 29, sin cambios al copiar, con memorias de 8, 25, 80 y 300
palabras, y textos reales. El orden de las caras no se usa, porque no está comprobado.
"""
import csv
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270041
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_receta as pr  # noqa: E402
import receta  # noqa: E402
from secuencias import CARAS, cadenas, como_el_trazado, con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS, VECES = ROOT / "resultados", "prueba_memoria", 150, 1000
CORTES = (3, 25, 50, 100, 200, 1000)      # signos; un renglón tiene unos 30
TRAMOS = [f"de {a} a {b - 1} signos" for a, b in zip(CORTES, CORTES[1:-1])] + [f"{CORTES[-2]} signos o más"]
MEMORIAS = (8, 25, 80, 300)
CASOS = (*(f"receta, memoria de {m} palabras" for m in MEMORIAS), "texto real")


def preparar(d):
    """Código y posición de cada secuencia de tres signos, por cara."""
    tabla, out = {}, []
    for rs in d:
        p, lug, k = [], [], 0
        for r in rs:
            for i in range(len(r) - 2):
                if None not in r[i:i + 3]:
                    p.append(tabla.setdefault(tuple(r[i:i + 3]), len(tabla)))
                    lug.append(k + i)
            k += len(r)
        out.append((np.array(p), np.array(lug)))
    return out


def curva(d):
    """Por tramo de distancia: parte de las parejas de secuencias que son iguales, entre la parte que lo es entre caras distintas (en logaritmos)."""
    T = preparar(d)
    igual, todas = np.zeros(len(TRAMOS)), np.zeros(len(TRAMOS))
    for p, lug in T:
        i, j = np.triu_indices(len(p), 1)
        t = np.digitize(np.abs(lug[j] - lug[i]), CORTES) - 1
        ok = (t >= 0) & (t < len(TRAMOS))
        todas += np.bincount(t[ok], minlength=len(TRAMOS))
        igual += np.bincount(t[ok], weights=p[i[ok]] == p[j[ok]], minlength=len(TRAMOS))
    junto, sumas = Counter(), 0
    for p, _ in T:
        junto.update(p.tolist())
    n = [len(p) for p, _ in T]
    fuera = sum(v * v for v in junto.values()) - sum(sum(v * v for v in Counter(p.tolist()).values()) for p, _ in T)
    pares = sum(n) ** 2 - sum(q * q for q in n)
    base = (fuera + 1) / pares
    return np.log((igual + 0.5) / (todas * base + 0.5)), igual, todas * base


def control(t):
    d, caras_rs, ajustes, caso, i = t
    rng, largos = np.random.default_rng([SEED, caso, i]), [sum(map(len, rs)) for rs in caras_rs]
    if caso < len(MEMORIAS):
        fijo = {"cambio": 0.0, "memoria": float(np.log(MEMORIAS[caso]))}
        par = [fijo.get(k, v) for k, v in zip(receta.NOMBRES, ajustes[int(rng.integers(len(ajustes)))])]
        formas, p, puntos = pr.datos(d)
        caras = [[formas[f] for f, _ in c] for c in receta.escribir(par, largos, p, puntos, rng)]
    else:
        T = pr.pi.libros()
        l = sorted(T)[i % len(T)]
        s = T[l][int(rng.integers(len(T[l])))]
        j, caras = int(rng.integers(0, len(s) - sum(largos))), []
        for n in largos:
            caras.append(list(s[j:j + n]))
            j += n
    y = con_errores([x for c in caras for x in c], rng, 0.10)
    out, k = [], 0
    for n, rs in zip(largos, caras_rs):
        out.append(como_el_trazado(list(y[k:k + n]), rs))
        k += n
    return curva(out)[0]


def regla(X, g):
    """Probabilidad de cada caso, con una regla lineal."""
    m, s, k = X.mean(0), X.std(0) + 1e-9, sorted(set(g))
    W = [(X[g == q] - m) / s for q in k]
    inv = np.linalg.inv(np.mean([np.cov(w.T) for w in W], axis=0) + 0.05 * np.eye(X.shape[1]))
    c = np.array([w.mean(0) for w in W])

    def f(V):
        z = (np.atleast_2d(V) - m) / s
        q = z @ inv @ c.T - np.einsum("ij,jk,ik->i", c, inv, c) / 2
        q = np.exp(q - q.max(1, keepdims=True))
        return q / q.sum(1, keepdims=True)
    return f


def calibrar():
    d, caras_rs = pr.libro(), list(cadenas(RES, tuple(CARAS)).values())
    Z = np.load(pr.BANCO_NPZ)
    v = np.array(pr.medir(d, np.random.default_rng(pr.SEED)))
    o = np.argsort((np.clip((Z["X"] - v) / pr.escala(Z["X"])[1], -6, 6) ** 2).sum(1))[:pr.ELEGIDOS]
    ajustes = [list(map(float, Z["P"][q])) for q in o]
    with ProcessPoolExecutor(8) as ex:
        X = np.array(list(ex.map(control, [(d, caras_rs, ajustes, c, i) for c in range(len(CASOS)) for i in range(TEXTOS)], chunksize=10)))
    g, voto = np.repeat(range(len(CASOS)), TEXTOS), np.zeros(len(X), int)
    for k in range(5):
        dentro = np.tile(np.arange(TEXTOS) % 5 != k, len(CASOS))
        voto[~dentro] = regla(X[dentro], g[dentro])(X[~dentro]).argmax(1)
    guardar(RES / f"{BASE}_controles.csv", ["control", *TRAMOS], [[CASOS[j], *(round(float(q), 4) for q in x)] for j, x in zip(g, X)])
    filas = [[c, TEXTOS, *(round(float(np.exp(np.median(X[g == j][:, q]))), 2) for q in range(len(TRAMOS))), *(round(float((voto[g == j] == h).mean()), 2) for h in range(len(CASOS)))]
             for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "textos", *(f"veces más que entre caras, {t}" for t in TRAMOS), *(f"asignado a: {c}" for c in CASOS)], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 41, "semilla": SEED,
        "medida_principal": "veces que una secuencia de tres signos vuelve a cada distancia, frente a lo que se repite entre caras distintas",
        "acierto_en_controles": {c: f[2 + len(TRAMOS) + j] for j, (c, f) in enumerate(zip(CASOS, filas))},
        "predicciones": {
            "P1": f"las secuencias vuelven {TRAMOS[0]} más de lo que dan los textos reales (por encima de su 95 %)",
            "P2": "la regla asigna el libro a una memoria de 8 o de 25 palabras",
            "P3": f"desde {CORTES[3]} signos ya no vuelven más que entre caras distintas: menos de 1.3 veces",
        },
        "que_la_refutaria": "que volver sea igual de probable cerca que lejos",
        "limite_conocido": "un texto real que cambia de asunto también repite más cerca; la memoria se mide con las palabras de la receta",
        "ya_visto": "las pruebas 28 y 35: se comparten secuencias a uno y dos renglones; no la distancia en signos",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.DictReader(h))
    X, g = np.array([[float(f[t]) for t in TRAMOS] for f in F]), np.array([CASOS.index(f["control"]) for f in F])
    d = list(cadenas(RES, tuple(CARAS)).values())
    x, igual, esperadas = curva(d)
    rng = np.random.default_rng(SEED)
    nulo = np.array([curva([[rs[k] for k in rng.permutation(len(rs))] for rs in d])[0] for _ in range(VECES)])
    p = (1 + (nulo >= x).sum(0)) / (VECES + 1)
    voto = regla(X, g)(x)[0]
    real = X[g == len(CASOS) - 1]
    filas = [[t, int(igual[q]), round(float(esperadas[q]), 1), round(float(np.exp(x[q])), 2), round(float(p[q]), 4), *(round(float(np.exp(np.percentile(real[:, q], u))), 2) for u in (50, 95))]
             for q, t in enumerate(TRAMOS)]
    guardar(RES / f"{BASE}.csv", ["distancia", "parejas_iguales", "esperadas_como_entre_caras", "veces", "p_al_cambiar_el_orden_de_los_renglones", "texto_real_mediana", "texto_real_95"], filas)
    guardar(RES / f"{BASE}_votos.csv", ["caso", "voto"], [[c, round(float(q), 3)] for c, q in zip(CASOS, voto)])
    ver = {"P1": bool(x[0] > np.percentile(real[:, 0], 95)), "P2": int(voto.argmax()) in (0, 1), "P3": bool(np.exp(x[3:]).max() < 1.3)}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(dict(zip(CASOS, voto.round(3).tolist())), ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
