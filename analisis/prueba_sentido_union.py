"""Prueba 47: ¿se escribió de derecha a izquierda?

Uso:
  python3 -I analisis/prueba_sentido_union.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_sentido_union.py . comprobar

Si un texto sigue de un renglón al siguiente sin cuidar dónde acaba la palabra, los dos signos de la unión formarán una pareja normal en el sentido correcto, y una cualquiera
en el otro. Se unen los renglones de cada cara de las dos maneras y se mide: lo habitual que es la pareja de la unión, frente a unir renglones al azar de la misma
cara, y si el método de la prueba 45 pone ahí un corte. Si los renglones acaban en final de palabra, los dos sentidos darán lo mismo.
"""
import csv
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270047
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_palabras as pal  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from secuencias import CARAS, cadenas, con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

pr, receta = pal.pr, pal.receta
RES, BASE, TEXTOS, VECES, REPES = ROOT / "resultados", "prueba_sentido_union", 80, 2000, 3
CASOS = ("de izquierda a derecha", "de derecha a izquierda", "renglones que acaban en final de palabra")
FUENTES = ("texto real", "palabras inventadas")
MEDIDAS = ("pareja de la unión, de izquierda a derecha", "pareja de la unión, de derecha a izquierda", "corte en la unión, de izquierda a derecha", "corte en la unión, de derecha a izquierda")


def parejas(caras, rng):
    """[(z, p)] en cada sentido. Lo habitual de cada pareja se aprende solo dentro de los renglones."""
    J, a, b = Counter(), Counter(), Counter()
    for rs in caras:
        for r in rs:
            for x, y in zip(r, r[1:]):
                if x is not None and y is not None:
                    J[x, y] += 1
                    a[x] += 1
                    b[y] += 1
    n, k = sum(J.values()), len(set(a) | set(b))

    def h(x, y):      # x a la izquierda, y a la derecha
        e = a[x] * b[y] / n
        return np.log((J[x, y] + 2 * e + 0.1 / k) / (3 * e + 0.1 / k)) if x is not None and y is not None else 0.0
    out = []
    for sentido in (1, -1):
        real, nulo = 0.0, np.zeros(VECES)
        for rs in caras:
            m = len(rs)
            # Siguiendo de izquierda a derecha: final derecho de un renglón y principio izquierdo del siguiente. Al revés: izquierdo de uno y derecho del siguiente
            M = np.array([[h(rs[i][-1], rs[j][0]) if sentido == 1 else h(rs[j][-1], rs[i][0]) for j in range(m)] for i in range(m)])
            real += sum(M[i, i + 1] for i in range(m - 1))
            o = np.argsort(rng.random((VECES, m)), axis=1)
            nulo += M[o[:, :-1], o[:, 1:]].sum(1)
        out.append((float((real - nulo.mean()) / (nulo.std() + 1e-9)), float((1 + (nulo >= real - 1e-12).sum()) / (VECES + 1))))
    return out


def corte(rs, rng):
    """Cuánto más corta el método en los finales de renglón que dentro; media de varias repeticiones."""
    tabla = {s: i for i, s in enumerate(sorted({s for r in rs for s in r if s is not None}, key=str))}
    tramos, marcas, act, mar = [], [], [], []
    for r in [*rs, [None]]:
        for i, s in enumerate(r):
            if s is None:
                if len(act) > 1:
                    tramos.append(act), marcas.append(mar)
                act, mar = [], []
            else:
                mar.append(i == 0 and len(act) > 0)
                act.append(tabla[s])
    base, m = pal.Base(tramos, len(tabla)), np.concatenate([np.array(x[1:], bool) for x in marcas])
    c = np.mean([np.concatenate([x[1:-1] for x in pal.muestrear(tramos, base, rng)[0]]) for _ in range(REPES)], axis=0)
    return float((c[m].mean() - c[~m].mean()) / c.std())


def medir(caras, rng):
    rs = [r for c in caras for r in c]
    z = parejas(caras, rng)
    return [z[0][0], z[1][0], corte(rs, rng), corte([r[::-1] for r in rs], rng)], [z[0][1], z[1][1]]


def control(t):
    caras_rs, L, ajustes, caso, i = t
    rng, F = np.random.default_rng([SEED, caso, i]), [len(r) for rs in caras_rs for r in rs]
    if not pal._T:
        pal._T.update({"árabe": pal._arabe(ROOT, "openiti_ar_ibnbattuta_rihla.txt"), "castellano": pal.palabras_castellano(ROOT), "latín": pal._latin(ROOT, "pg218_latin_caesar.txt")})
    real = i % 2 == 0 or caso == 2
    if real:
        T = pal._T
        P = T[sorted(T)[i // 2 % 3]]
        j = int(rng.integers(0, len(P) - 4000))
        P = P[j:j + 4000]
        x = [c for w in P for c in w]
    else:
        par = [{"cambio": 0.0}.get(k, v) for k, v in zip(receta.NOMBRES, ajustes[int(rng.integers(len(ajustes)))])]
        formas, p, puntos = pr.datos(L)
        x = [formas[f] for c in receta.escribir(par, [sum(F)], p, puntos, rng) for f, _ in c]
    filas, k, w = [], 0, iter(P) if caso == 2 else None
    for largo in F:
        if caso == 2:
            f = []
            while len(f) < largo - 2:
                f += next(w)
        else:
            f = x[k:k + largo]
            k += largo
        filas.append(f)
    plano = np.empty(sum(map(len, filas)), dtype=object)
    plano[:] = [s for f in filas for s in f]
    y, k, hueco, out = con_errores(plano, rng, 0.10), 0, np.mean([s is None for rs in caras_rs for r in rs for s in r]), []
    for f in filas:
        g = [None if rng.random() < hueco else y[k + a] for a in range(len(f))]
        k += len(f)
        out.append(g[::-1] if caso == 1 or (caso == 2 and i % 2) else g)      # tal como se ve en la lámina
    caras, k = [], 0
    for rs in caras_rs:
        caras.append(out[k:k + len(rs)])
        k += len(rs)
    return medir(caras, rng)[0]


def libro():
    return list(cadenas(RES, tuple(CARAS)).values())


def calibrar():
    caras_rs, L = libro(), pr.libro()
    Z = np.load(pr.BANCO_NPZ)
    v = np.array(pr.medir(L, np.random.default_rng(pr.SEED)))
    o = np.argsort((np.clip((Z["X"] - v) / pr.escala(Z["X"])[1], -6, 6) ** 2).sum(1))[:pr.ELEGIDOS]
    ajustes = [list(map(float, Z["P"][q])) for q in o]
    with ProcessPoolExecutor(8) as ex:
        X = np.array(list(ex.map(control, [(caras_rs, L, ajustes, c, i) for c in range(3) for i in range(TEXTOS)], chunksize=2)))
    g, voto = np.repeat(range(3), TEXTOS), np.zeros(len(X), int)
    for k in range(5):
        dentro = np.tile(np.arange(TEXTOS) // 2 % 5 != k, 3)
        voto[~dentro] = regla(X[dentro], g[dentro])(X[~dentro]).argmax(1)
    fuente = np.tile(np.arange(TEXTOS) % 2, 3)
    guardar(RES / f"{BASE}_controles.csv", ["control", "fuente", *MEDIDAS], [[CASOS[j], FUENTES[0 if j == 2 else f], *(round(float(q), 4) for q in x)] for j, f, x in zip(g, fuente, X)])
    filas = []
    for j, c in enumerate(CASOS):
        for f in ((0, 1) if j < 2 else (0,)):
            w = (g == j) & ((fuente == f) | (j == 2))
            filas.append([c, FUENTES[f], int(w.sum()), *(" a ".join(f"{u:.2f}" for u in np.percentile(X[w][:, q], [5, 50, 95])) for q in range(4)), *(round(float((voto[w] == h).mean()), 2) for h in range(3))])
            print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "fuente", "textos", *MEDIDAS, *(f"asignado a: {c}" for c in CASOS)], filas)
    pred = {
        "prueba": 47, "semilla": SEED,
        "medida_principal": "voto de una regla con cuatro medidas de la unión de los renglones, dos por cada sentido",
        "acierto_en_controles": {f"{f[0]}, {f[1]}": f[7 + CASOS.index(f[0])] for f in filas},
        "predicciones": {
            "P1": "la regla asigna el libro a la escritura de derecha a izquierda",
            "P2": "la pareja de la unión es mejor que al azar de derecha a izquierda: p de 0.05 o menos",
            "P3": "de derecha a izquierda, el corte en la unión es menor que de izquierda a derecha",
        },
        "que_la_refutaria": "que el corte sea igual en los dos sentidos: los renglones acabarían en final de palabra",
        "limite_conocido": "supone que cada renglón sigue en el de debajo y que el texto no se interrumpe",
        "ya_visto": "la prueba 45: el corte de izquierda a derecha es de 0.27. Nada de derecha a izquierda",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.DictReader(h))
    X, g = np.array([[float(f[m]) for m in MEDIDAS] for f in F]), np.array([CASOS.index(f["control"]) for f in F])
    x, p = medir(libro(), np.random.default_rng(SEED))
    voto = regla(X, g)(x)[0]
    filas = [[m, round(x[q], 2), round(p[q], 4) if q < 2 else "", *(" a ".join(f"{u:.2f}" for u in np.percentile(X[g == j][:, q], [5, 95])) for j in range(3))] for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}.csv", ["medida", "libro", "p", *CASOS], filas)
    guardar(RES / f"{BASE}_votos.csv", ["caso", "voto"], [[c, round(float(q), 3)] for c, q in zip(CASOS, voto)])
    ver = {"P1": int(voto.argmax()) == 1, "P2": p[1] <= .05, "P3": x[3] < x[2]}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(dict(zip(CASOS, voto.round(3).tolist())), ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
