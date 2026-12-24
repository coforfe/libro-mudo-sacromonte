"""Prueba 65: ¿caen los trozos repetidos en el mismo lugar del renglón, como en una lista o una letanía?

Uso:
  python3 -I analisis/prueba_mismo_lugar.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_mismo_lugar.py . comprobar

Se toman todas las parejas de secuencias iguales de tres signos en renglones distintos y se cuenta cuántas caen en el mismo sitio, con un signo de margen, contando desde la izquierda, desde
la derecha, y en renglones seguidos (cualquiera de los dos lados). Cada cuenta se pone en relación con la que sale al cambiar de sitio entre sí las secuencias que tienen el mismo signo central.
Eso no basta como azar: si los renglones empiezan en principio de palabra, los comienzos ya coinciden más. Por eso el libro se compara con textos de los dos modelos escritos
en renglones enteros y sin fórmulas, juntando las tres medidas por la que más destaca.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270065
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_mas_alla as mas  # noqa: E402
import prueba_modelos_renglones as mod  # noqa: E402
from secuencias import con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

pr, RES, BASE, TEXTOS, VECES = mod.pr, ROOT / "resultados", "prueba_mismo_lugar", 120, 2000
CASOS = ("receta, sin lugar fijo", "texto real, sin lugar fijo", "receta, uno de cada seis renglones empieza con una fórmula", "receta, uno de cada tres", "texto real, uno de cada seis", "texto real, uno de cada tres")
FORMULA = (0, 0, 1 / 6, 1 / 3, 1 / 6, 1 / 3)
MEDIDAS = ("mismo sitio desde la izquierda", "mismo sitio desde la derecha", "mismo sitio en renglones seguidos")


def medir(caras, rng, veces=VECES):
    """[(real, esperado, z)] por medida."""
    T = [(c, k, i, len(r) - 3 - i, tuple(r[i:i + 3])) for c, rs in enumerate(caras) for k, r in enumerate(rs) for i in range(len(r) - 2) if None not in r[i:i + 3]]
    cod = {s: i for i, s in enumerate(sorted({t[4] for t in T}, key=str))}
    med = {s: i for i, s in enumerate(sorted({t[4][1] for t in T}, key=str))}
    g, m = np.array([cod[t[4]] for t in T]), np.array([med[t[4][1]] for t in T])
    c, k, izq, der = (np.array([t[q] for t in T]) for q in range(4))
    o = np.argsort(g, kind="stable")
    ini = np.flatnonzero(np.r_[True, np.diff(g[o]) > 0, True])
    P = np.array([(o[x], o[y]) for a, b in zip(ini, ini[1:]) for x in range(a, b) for y in range(a + 1, b) if y > x])
    a, b = P.T
    om = np.argsort(m, kind="stable")

    def cuenta(q):        # q[..., j]: de qué secuencia toma el sitio la j
        x, y = q[..., a], q[..., b]
        otro = (c[x] != c[y]) | (k[x] != k[y])
        i, d = (np.abs(izq[x] - izq[y]) <= 1) & otro, (np.abs(der[x] - der[y]) <= 1) & otro
        return np.stack([i.sum(-1), d.sum(-1), ((i | d) & (c[x] == c[y]) & (np.abs(k[x] - k[y]) == 1)).sum(-1)], -1).astype(float)
    real, nulo = cuenta(np.arange(len(T))), []
    for v in range(0, veces, 250):
        q = np.empty((min(250, veces - v), len(T)), int)
        q[:, om] = np.argsort(rng.random(q.shape) + m[om], axis=1)[:, :]
        q[:, om] = om[q[:, om]]
        nulo.append(cuenta(q))
    nulo = np.concatenate(nulo)
    z = (real - nulo.mean(0)) / (nulo.std(0) + 1e-9)
    return [(float(real[j]), float(nulo[:, j].mean()), float(z[j])) for j in range(3)]


def control(t):
    caras_rs, d, par, caso, i = t
    rng = np.random.default_rng([SEED, caso, i])
    if caso in (0, 2, 3):
        formas, p, _ = pr.datos(d)
        caras = [f for f, _ in mod.ren.receta_enteras.renglones(par, caras_rs, formas, p, rng)]
    else:
        caras = mod.escribir_real(par, caras_rs, d, rng)
    # Fórmulas: cinco principios de renglón del propio texto, de cuatro a seis signos, que se ponen al empezar otros renglones
    largos = [r for c in caras for r in c if len(r) > 8]
    F = [largos[int(j)][:int(rng.integers(4, 7))] for j in rng.choice(len(largos), 5, replace=False)]
    caras = [[(lambda f: [*f, *r[len(f):]])(F[int(rng.integers(5))]) if rng.random() < FORMULA[caso] and len(r) > 8 else r for r in c] for c in caras]
    plano = np.empty(sum(len(f) for c in caras for f in c), dtype=object)
    plano[:] = [s for c in caras for f in c for s in f]
    y, k, hueco, out = con_errores(plano, rng, 0.10), 0, np.mean([s is None for c in caras_rs for r in c for s in r]), []
    for c in caras:
        cara = []
        for f in c:
            g = [None if rng.random() < hueco else y[k + a] for a in range(len(f))]
            k += len(f)
            cara.append(g[::-1] if i % 2 else g)
        out.append(cara)
    return [q[2] for q in medir(out, rng, 200)]


def destaca(X, V):
    """Por fila de V, la medida que más se sale de los textos sin fórmulas X, en desviaciones suyas."""
    return ((np.atleast_2d(V) - X.mean(0)) / X.std(0)).max(1)


def parte(X, V):
    """Parte de los textos sin fórmulas que destacan tanto como cada fila de V."""
    a = destaca(X, X)
    return (1 + (a[None] >= destaca(X, V)[:, None] - 1e-12).sum(1)) / (len(X) + 1)


def calibrar():
    caras_rs, d, A = mas.libro(), pr.libro(), mod.ren.ajustados.ajustes()
    with ProcessPoolExecutor(6) as ex:
        X = np.array(list(ex.map(control, [(caras_rs, d, A[2 if c in (1, 4, 5) else 0][i], c, i) for c in range(6) for i in range(TEXTOS)], chunksize=5))).reshape(6, TEXTOS, 3)
    guardar(RES / f"{BASE}_controles.csv", ["control", *MEDIDAS], [[CASOS[j], *(round(float(v), 4) for v in f)] for j in range(6) for f in X[j]])
    filas = [[c, TEXTOS, *(" a ".join(f"{u:.1f}" for u in np.percentile(X[j][:, q], [5, 50, 95])) for q in range(3)), round(float((parte(X[int(j in (1, 4, 5))], X[j]) <= .05).mean()), 3)] for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "textos", *(f"z: {m}" for m in MEDIDAS), "destaca: p de 0.05 o menos"], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 65, "semilla": SEED,
        "medida_principal": "parejas de secuencias iguales de tres signos que caen en el mismo sitio del renglón, frente a textos de los dos modelos sin fórmulas",
        "detectado_en_controles": {f[0]: f[5] for f in filas},
        "predicciones": {
            "P1": "no caen en el mismo sitio más que en los textos sin fórmulas de ninguno de los dos modelos: p de más de 0.05 en los dos",
            "P2": "tampoco sin 3b: p de más de 0.05 en los dos",
            "P3": "en renglones seguidos no coinciden más que en la mitad de los textos sin fórmulas de la receta",
        },
        "que_la_refutaria": "que los trozos repetidos caigan en el mismo sitio más que al azar",
        "limite_conocido": "una fórmula en uno de cada seis renglones se escaparía casi siempre, y en uno de cada tres, a veces; no se sabe por qué lado empieza el renglón, y por eso se miran los dos",
        "ya_visto": "las pruebas 13, 50 y 59, sobre los signos de los bordes y los trozos repetidos; nunca el sitio de los trozos",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    L, caras = mas.libro(), list(mas.CARAS)
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    X = [np.array([[float(v) for v in f[1:]] for f in F if f[0] == c]) for c in CASOS[:2]]
    filas, ps, zs = [], [], []
    for n, x in (("once caras", L), ("sin 3b", [r for c, r in zip(caras, L) if c != "3b"])):
        v = medir(x, np.random.default_rng(SEED), 5000)
        z = [q[2] for q in v]
        ps.append([float(parte(y, z)[0]) for y in X]), zs.append(z)
        filas += [[n, m, int(q[0]), round(q[1], 1), round(q[2], 2), *(round(float((y[:, j] >= q[2]).mean()), 3) for y in X), *(round(p, 4) for p in ps[-1])] for j, (m, q) in enumerate(zip(MEDIDAS, v))]
    guardar(RES / f"{BASE}.csv", ["caras", "medida", "parejas", "esperadas", "z", "textos con z igual o mayor: receta", "textos con z igual o mayor: real", "p de las tres juntas: receta", "p de las tres juntas: real"], filas)
    ver = {"P1": min(ps[0]) > .05, "P2": min(ps[1]) > .05, "P3": zs[0][2] <= float(np.median(X[0][:, 2]))}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
