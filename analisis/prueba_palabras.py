"""Prueba 45: ¿se pueden separar las palabras?

Uso:
  python3 -I analisis/prueba_palabras.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_palabras.py . comprobar

Un método conocido (reparto en palabras de Goldwater, con muestreo de Gibbs) corta el texto en las piezas que mejor explican lo que se repite. Los renglones se ponen
seguidos, sin decirle dónde acaban. Se mira: cuánto ayudan las piezas aprendidas en dos tercios de los renglones a predecir el resto, frente a conocer solo las parejas
de signos; y si los finales de renglón caen donde el método pondría un corte. En los controles con espacios conocidos se mide además cuántos cortes acierta.
"""
import csv
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270045
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_receta as pr  # noqa: E402
import receta  # noqa: E402
from claves import _arabe, _latin  # noqa: E402
from secuencias import CARAS, cadenas, con_errores, markov  # noqa: E402
from transcripcion import guardar, palabras_castellano  # noqa: E402

RES, BASE, TEXTOS = ROOT / "resultados", "prueba_palabras", 48
ALFA, CORTE, VUELTAS, LARGO = 100.0, 0.25, 60, 10      # peso de las palabras nuevas, frecuencia de corte de partida, vueltas del muestreo, palabra más larga
CASOS = ("texto real, renglones que no parten palabras", "texto real, renglones cortados en cualquier sitio", "palabras inventadas", "sin palabras")
MEDIDAS = ("ayuda de las piezas", "cortes en los finales de renglón", "largo medio de las piezas")
_T = {}


class Base:
    """Probabilidad de una palabra nueva: sus signos, uno tras otro según las parejas de signos."""

    def __init__(self, tramos, k):
        self.p = np.full((k + 1, k), 0.0)
        u = np.ones(k)
        for t in tramos:
            for a, b in zip([k, *t], t):
                self.p[a, b] += 1
                u[b] += 1
        u /= u.sum()
        self.p[k] = u * (self.p[k].sum() + 1)
        n = self.p.sum(1, keepdims=True)
        self.p = (self.p + 5 * u) / (n + 5)
        self.u = u

    def __call__(self, w):
        v = self.u[w[0]] * CORTE
        for a, b in zip(w, w[1:]):
            v *= self.p[a, b] * (1 - CORTE)
        return v


def muestrear(tramos, base, rng):
    """Cortes de cada tramo y recuento de palabras. Devuelve la parte de las últimas vueltas en que hay corte en cada sitio."""
    C = [np.r_[True, rng.random(len(t) - 1) < CORTE, True] for t in tramos]
    n = Counter()
    for t, c in zip(tramos, C):
        i = np.flatnonzero(c)
        n.update(tuple(t[a:b]) for a, b in zip(i, i[1:]))
    total, suma, memo = sum(n.values()), [np.zeros(len(t) + 1) for t in tramos], {}

    def P0(w):
        if w not in memo:
            memo[w] = ALFA * base(w)
        return memo[w]
    for v in range(VUELTAS):
        temple = max(1.0, 3.0 - 4.0 * v / VUELTAS)
        for t, c in zip(tramos, C):
            azar = rng.random(len(t) + 1)
            for i in range(1, len(t)):
                a, b = i - 1, i + 1
                while not c[a]:
                    a -= 1
                while not c[b]:
                    b += 1
                x, y, xy = tuple(t[a:i]), tuple(t[i:b]), tuple(t[a:b])
                if c[i]:
                    n[x] -= 1
                    n[y] -= 1
                    total -= 2
                else:
                    n[xy] -= 1
                    total -= 1
                junto = (n[xy] + P0(xy)) / (total + ALFA) if b - a <= LARGO else 0.0
                p2 = (n[x] + P0(x)) / (total + ALFA) * (n[y] + (x == y) + P0(y)) / (total + 1 + ALFA)
                p2, junto = p2 ** (1 / temple), junto ** (1 / temple)
                c[i] = azar[i] * (p2 + junto) < p2
                if c[i]:
                    n[x] += 1
                    n[y] += 1
                    total += 2
                else:
                    n[xy] += 1
                    total += 1
        if v >= VUELTAS * 2 // 3:
            for s, c in zip(suma, C):
                s += c
    return [s / (VUELTAS - VUELTAS * 2 // 3) for s in suma], n, total


def ayuda(tramos, n, total, base):
    """Bits por signo que se ganan en tramos no vistos con las piezas aprendidas, frente a una sucesión sin piezas."""
    g, k = 0.0, 0
    for t in tramos:
        con, sin = np.zeros(len(t) + 1), np.zeros(len(t) + 1)
        con[0] = sin[0] = 1
        for i in range(1, len(t) + 1):
            for a in range(max(0, i - LARGO), i):
                w = tuple(t[a:i])
                b = base(w)
                con[i] += con[a] * (n[w] + ALFA * b) / (total + ALFA)
                sin[i] += sin[a] * b
        g += np.log2(con[-1] / sin[-1])
        k += len(t)
    return g / k


def medir(rs, rng, verdad=None):
    """rs: renglones con None donde se corta. verdad: por renglón, si hay corte real antes de cada signo."""
    tabla = {s: i for i, s in enumerate(sorted({s for r in rs for s in r if s is not None}, key=str))}
    # Tramos seguidos: se pasa de un renglón al siguiente sin avisar
    tramos, marcas, reales, act, mar, rea = [], [], [], [], [], []
    for q, r in enumerate(rs):
        for i, s in enumerate(r):
            if s is None:
                if len(act) > 1:
                    tramos.append(act), marcas.append(mar), reales.append(rea)
                act, mar, rea = [], [], []
            else:
                mar.append(i == 0 and len(act) > 0)
                rea.append(verdad[q][i] if verdad else False)
                act.append(tabla[s])
    if len(act) > 1:
        tramos.append(act), marcas.append(mar), reales.append(rea)
    k, g = len(tabla), []
    parte = rng.permutation(len(tramos)) % 3
    for f in range(3):
        a, b = [t for t, p in zip(tramos, parte) if p != f], [t for t, p in zip(tramos, parte) if p == f]
        base = Base(a, k)
        _, n, total = muestrear(a, base, rng)
        g.append(ayuda(b, n, total, base))
    c, n, total = muestrear(tramos, Base(tramos, k), rng)
    dentro = np.concatenate([x[1:-1] for x in c])
    m, v = (np.concatenate([np.array(x[1:], bool) for x in y]) for y in (marcas, reales))
    extra = float(np.corrcoef(dentro, v)[0, 1]) if verdad else 0.0
    return [float(np.mean(g)), float((dentro[m].mean() - dentro[~m].mean()) / dentro.std()), sum(map(len, tramos)) / total], extra, (c, tramos, n)


def control(t):
    rs, L, ajustes, caso, i = t
    rng, largos = np.random.default_rng([SEED, caso, i]), [len(r) for r in rs]
    if not _T:
        _T.update({"árabe": _arabe(ROOT, "openiti_ar_ibnbattuta_rihla.txt"), "castellano": palabras_castellano(ROOT), "latín": _latin(ROOT, "pg218_latin_caesar.txt")})
    filas, verdad = [], []
    if caso < 2:
        P = _T[sorted(_T)[i % 3]]
        j = int(rng.integers(0, len(P) - 4000))
        w = iter(P[j:j + 4000])
        if caso == 0:
            for largo in largos:
                f, v = [], []
                while len(f) < largo - 2:
                    p = next(w)
                    f += p
                    v += [True] + [False] * (len(p) - 1)
                filas.append(f), verdad.append(v)
        else:
            x = [(c, q == 0) for p in w for q, c in enumerate(p)]
            k = 0
            for largo in largos:
                filas.append([a for a, _ in x[k:k + largo]]), verdad.append([b for _, b in x[k:k + largo]])
                k += largo
    else:
        if caso == 2:
            par = [{"cambio": 0.0}.get(k, v) for k, v in zip(receta.NOMBRES, ajustes[int(rng.integers(len(ajustes)))])]
            formas, p, puntos = pr.datos(L)
            x = [formas[f] for c in receta.escribir(par, [sum(largos)], p, puntos, rng) for f, _ in c]
        else:
            x = markov(rs, sum(largos), rng)
        k = 0
        for largo in largos:
            filas.append(x[k:k + largo])
            k += largo
    plano = np.empty(sum(map(len, filas)), dtype=object)
    plano[:] = [s for f in filas for s in f]
    y, k, out, hueco = con_errores(plano, rng, 0.10), 0, [], np.mean([s is None for r in rs for s in r])
    for f in filas:
        out.append([None if rng.random() < hueco else y[k + a] for a in range(len(f))])
        k += len(f)
    v, extra, _ = medir(out, rng, verdad or None)
    return [*v, extra]


def renglones():
    return [r for q in cadenas(RES, tuple(CARAS)).values() for r in q]


def calibrar():
    rs, L = renglones(), pr.libro()
    Z = np.load(pr.BANCO_NPZ)
    v = np.array(pr.medir(L, np.random.default_rng(pr.SEED)))
    o = np.argsort((np.clip((Z["X"] - v) / pr.escala(Z["X"])[1], -6, 6) ** 2).sum(1))[:pr.ELEGIDOS]
    ajustes = [list(map(float, Z["P"][q])) for q in o]
    with ProcessPoolExecutor(8) as ex:
        X = np.array(list(ex.map(control, [(rs, L, ajustes, c, i) for c in range(4) for i in range(TEXTOS)], chunksize=2))).reshape(4, TEXTOS, 4)
    guardar(RES / f"{BASE}_controles.csv", ["control", *MEDIDAS, "acierto_de_los_cortes"], [[CASOS[c], *(round(float(q), 4) for q in x)] for c in range(4) for x in X[c]])
    filas = [[c, m, *(round(float(u), 3) for u in np.percentile(X[j, :, q], [5, 50, 95]))] for j, c in enumerate(CASOS) for q, m in enumerate((*MEDIDAS, "acierto de los cortes (correlación)")) if q < 3 or j < 2]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "medida", "5 %", "mediana", "95 %"], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 45, "semilla": SEED,
        "medida_principal": "bits por signo que ganan en renglones apartados las piezas aprendidas en los demás; y cortes que caen en los finales de renglón",
        "predicciones": {
            "P1": "las piezas ayudan más que en los textos sin palabras: por encima de su 95 %",
            "P2": "ayudan tanto como en las palabras inventadas: dentro de su 90 % central",
            "P3": "los finales de renglón no coinciden con los cortes: por debajo del 5 % de los textos cuyos renglones no parten palabras, o del 95 % de los cortados en cualquier sitio",
        },
        "que_la_refutaria": "que las piezas aprendidas en unos renglones no ayuden en los otros",
        "limite_conocido": "con tan poco texto el método acierta solo parte de los cortes; las piezas no son lecturas",
        "ya_visto": "las pruebas 33, 34, 39 y 41; ninguna de estas medidas en el libro",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        X = {c: [] for c in CASOS}
        for f in csv.DictReader(h):
            X[f["control"]].append([float(f[m]) for m in MEDIDAS])
    X = {c: np.array(x) for c, x in X.items()}
    v, _, (_, _, n) = medir(renglones(), np.random.default_rng(SEED))
    filas = [[m, round(v[q], 3), *(" a ".join(str(round(float(u), 3)) for u in np.percentile(X[c][:, q], [5, 95])) for c in CASOS)] for q, m in enumerate(MEDIDAS)]
    largos = Counter()
    for w, k in n.items():
        largos[len(w)] += k
    guardar(RES / f"{BASE}.csv", ["medida", "libro", *CASOS], filas)
    guardar(RES / f"{BASE}_largos.csv", ["signos", "piezas"], [[k, largos[k]] for k in sorted(largos)])
    lo, hi = np.percentile(X[CASOS[2]][:, 0], [5, 95])
    ver = {"P1": bool(v[0] > np.percentile(X[CASOS[3]][:, 0], 95)), "P2": bool(lo <= v[0] <= hi),
           "P3": bool(v[1] < max(np.percentile(X[CASOS[0]][:, 1], 5), np.percentile(X[CASOS[1]][:, 1], 95)))}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(sorted(largos.items()), ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
