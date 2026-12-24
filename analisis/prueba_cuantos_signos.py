"""Prueba 83: ¿cuántos signos distintos hay de verdad?

Uso:
  python3 -I analisis/prueba_cuantos_signos.py . calibrar     # solo textos con un número conocido de signos
  python3 -I analisis/prueba_cuantos_signos.py . comprobar

Los editores ven demasiados signos para un alfabeto. Contar formas engaña por dos lados: un error de lectura puede crear formas que no existen, y una cola que no distinga nada cuenta de más. Aquí una forma cuenta como
signo propio si sale más veces de las que explicarían las confusiones de los lectores con un 10 % de errores (prueba 73), y la cola cuenta solo en los cuerpos donde los vecinos cambian con ella (prueba 79). Se
comprueba el recuento en textos con 20 a 40 signos verdaderos y los mismos errores. No se cuentan los puntos.
"""
import json
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.stats import poisson

SEED = 20270083
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_mas_errores as mas_err  # noqa: E402
import prueba_que_lleva_cola as que  # noqa: E402
import textos_renglones as tr  # noqa: E402
from prueba_cola import mi_condicional  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS, ERROR = ROOT / "resultados", "prueba_cuantos_signos", 40, 0.10
CUANTOS = (20, 25, 30, 35, 40)
ADORNO = "30 signos con la cola puesta al azar"
MEDIDAS = ("formas vistas", "formas propias", "signos que se distinguen")


def distingue(caras, cuerpo, a, b, rng, veces=300):
    """p de que el cuerpo con la cola a y con la cola b tengan los mismos vecinos, contando cada trozo una vez."""
    S = defaultdict(set)
    for rs in caras:
        for r in rs:
            for i, s in enumerate(r):
                if s and s[0] == cuerpo and s[1] in (a, b):
                    v = [r[i + q][0] if 0 <= i + q < len(r) and r[i + q] else None for q in (-1, 1, -2, 2)]
                    if v[0] and v[1]:
                        S["a"].add((s[1], v[2] or "", v[0], v[1])), S["d"].add((s[1], v[3] or "", v[1], v[0]))
    suma = np.zeros(veces + 1)
    for n in ("a", "d"):
        F = sorted(S[n])
        if len(F) < 12 or len({f[0] for f in F}) < 2:
            return 1.0
        co = np.unique([f[0] for f in F], return_inverse=True)[1]
        C = np.stack([co, *(rng.permutation(co) for _ in range(veces))])
        for q in (1, 2):
            m = mi_condicional(C, np.unique([f[q] for f in F], return_inverse=True)[1], np.zeros(len(F), int))
            suma += (m - m.mean()) / (m.std() + 1e-9)
    return float((suma >= suma[0] - 1e-12).mean())


def contar(caras, conf, rng):
    """(formas vistas, formas propias, signos que se distinguen) y la lista de formas propias con su p."""
    n = Counter(s for rs in caras for r in rs for s in r if s)
    falsas = Counter()
    for f, v in n.items():
        if f in conf:
            k, p = conf[f]
            for g, q in zip(k, p):
                falsas[g] += v * ERROR * float(q)
    propias = [f for f in sorted(n) if n[f] >= 3 and n[f] > poisson.ppf(0.95, falsas[f])]
    lista, signos = [], 0
    for c in sorted({f[0] for f in propias}):
        cs = sorted((f for f in propias if f[0] == c), key=lambda f: (-n[f], f))
        aparte = [cs[0]]
        lista.append([*cs[0], n[cs[0]], round(falsas[cs[0]], 1), ""])
        for f in cs[1:]:
            p = max(distingue(caras, c, f[1], g[1], rng) for g in aparte)
            lista.append([*f, n[f], round(falsas[f], 1), round(p, 3)])
            if p <= .05:
                aparte.append(f)
        signos += len(aparte)
    return [len(n), len(propias), signos], lista


def control(t):
    L, d, par, conf, k, i = t
    rng = np.random.default_rng([SEED, abs(k), int(k < 0), i])
    formas, p, _ = tr.pr.datos(d)
    # Los k signos más usados del libro, con sus frecuencias algo movidas
    p = np.array(p, float)
    o = np.sort(np.argsort(-p)[:abs(k)])
    q = p[o] * np.exp(0.3 * rng.normal(size=len(o)))
    caras = [f for f, _ in tr.mod.ren.receta_enteras.renglones(par, L, [tuple(str(formas[j]).split(".")) for j in o], q / q.sum(), rng)]
    hueco = np.mean([s is None for rs in L for r in rs for s in r])
    caras = [[[None if rng.random() < hueco else s for s in r] for r in rs] for rs in caras]
    verdad = abs(k)
    if k < 0:
        caras = que.poner(caras, 3, L, rng)
        verdad = len({formas[j].split(".")[0] for j in o})
    return [verdad, *contar(mas_err.ensuciar(caras, conf, ERROR, ERROR, rng), conf, rng)[0]]


def calibrar():
    L, d, A, conf = tr.libro(), tr.pr.libro(), tr.mod.ren.ajustados.ajustes()[0], mas_err.confusiones()
    T = [(L, d, A[i], conf, k, i) for k in (*CUANTOS, -30) for i in range(TEXTOS)]
    with ProcessPoolExecutor(4) as ex:
        X = np.array(list(ex.map(control, T, chunksize=4))).reshape(len(CUANTOS) + 1, TEXTOS, 4)
    filas = [[f"{k} signos" if k > 0 else ADORNO, int(x[0, 0]), *(" a ".join(f"{u:.0f}" for u in np.percentile(x[:, q], [5, 50, 95])) for q in (1, 2, 3))] for k, x in zip((*CUANTOS, -30), X)]
    guardar(RES / f"{BASE}_calibracion.csv", ["texto", "signos verdaderos", *MEDIDAS], filas)
    guardar(RES / f"{BASE}_controles.csv", ["texto", "signos verdaderos", *MEDIDAS], [[f[0], *map(int, v)] for f, x in zip(filas, X) for v in x])
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 83, "semilla": SEED,
        "medida_principal": "formas propias y signos que se distinguen, comparados con textos de 20 a 40 signos",
        "controles": {f[0]: f[1:] for f in filas},
        "predicciones": {
            "P1": "al descontar los errores quedan menos de 40 formas propias",
            "P2": "son más de 28, las letras del alfabeto árabe",
            "P3": "los signos que se distinguen con seguridad son entre 20 y 32",
        },
        "que_la_refutaria": "que el recuento no acierte en los controles, o que el libro quede por encima de 49, las formas del árabe según la posición (prueba 3)",
        "limite_conocido": "no cuenta los puntos, que en árabe distinguen letras; un signo raro de verdad puede tomarse por un error",
        "ya_visto": "las formas de la prueba 3 y cuántas veces sale cada cuerpo con cada cola (prueba 79); no este recuento",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    import csv
    v, lista = contar(tr.libro(), mas_err.confusiones(), np.random.default_rng(SEED))
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = [f for f in list(csv.reader(h))[1:] if f[0] != ADORNO]
    filas = []
    for q, m in enumerate(MEDIDAS):
        # Número verdadero que mejor casa: recta entre lo contado y lo verdadero en los controles
        x, y = np.array([float(f[2 + q]) for f in F]), np.array([float(f[1]) for f in F])
        b, a = np.polyfit(x, y, 1)
        e = y - a - b * x
        filas.append([m, v[q], round(float(a + b * v[q]), 1), " a ".join(f"{a + b * v[q] + u:.0f}" for u in np.percentile(e, [5, 95]))])
    guardar(RES / f"{BASE}.csv", ["recuento", "libro", "signos verdaderos según los controles", "del 5 al 95 %"], filas)
    guardar(RES / f"{BASE}_formas.csv", ["cuerpo", "cola", "veces", "que saldrían por error", "p de tener los mismos vecinos que las otras colas"], lista)
    ver = {"P1": v[1] < 40, "P2": v[1] > 28, "P3": 20 <= v[2] <= 32}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas + lista:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
