"""Prueba 59: ¿van las repeticiones más allá de las parejas de signos de cada cara?

Uso:
  python3 -I analisis/prueba_mas_alla.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_mas_alla.py . comprobar

Las pruebas 7, 9 y 39 ven trozos que se repiten; en la 55, las piezas aprendidas no ayudan más que las parejas. Puede ser que cada cara tenga sus parejas favoritas y que con
eso baste. Se cuentan las secuencias de tres y de cuatro signos que se repiten y se comparan con las que salen al cambiar entre sí los finales de las que tienen el mismo centro y
están en la misma cara: así se conservan exactamente las parejas (o las ternas) de cada cara. No se cuentan los signos ilegibles.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270059
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import ajustados  # noqa: E402
import prueba_bordes as bor  # noqa: E402
import receta_enteras  # noqa: E402
from secuencias import CARAS, cadenas, con_errores, markov, repeticiones  # noqa: E402
from transcripcion import guardar  # noqa: E402

pr, RES, BASE, TEXTOS, VECES = ajustados.pr, ROOT / "resultados", "prueba_mas_alla", 200, 1000
CASOS = ("solo las parejas de cada cara", "receta que repite sin cambiar", "texto real, con los signos del libro")
MEDIDAS = ("ternas, más allá de las parejas", "cuaternas, más allá de las ternas")
bor.medir = lambda rs, rng: [[s and s[0] for s in r] for r in rs]
bor.SEED = SEED


def libro():
    return [[[None if s and s[0] in ("XX", "OT") else s for s in r] for r in rs] for rs in cadenas(RES, tuple(CARAS)).values()]


def medir(caras, rng, veces=VECES):
    """Por medida: (repetidas, esperadas, veces más, z, p). Repetida: igual a otra ya contada, en cualquier cara."""
    tabla = {s: i for i, s in enumerate(sorted({s for rs in caras for r in rs for s in r if s is not None}, key=str))}
    k, out = len(tabla), []
    for n in (3, 4):
        Q = np.array([[c, *(tabla[s] for s in r[i:i + n])] for c, rs in enumerate(caras) for r in rs for i in range(len(r) - n + 1) if None not in r[i:i + n]])
        a, centro, z = Q[:, 1], Q[:, 0].copy(), Q[:, -1]
        for q in range(2, n):
            centro = centro * k + Q[:, q]
        g = np.unique(centro, return_inverse=True)[1]
        o = np.argsort(g, kind="stable")
        a, g, z = a[o], g[o], z[o]
        medio = np.unique(Q[o][:, 2:n], axis=0, return_inverse=True)[1].reshape(-1)
        m = np.argsort(rng.random((veces, len(g))) + g, axis=1)
        nulo = repeticiones((medio * k + a) * k + z[m])
        real = int(repeticiones((medio * k + a) * k + z)[0])
        out.append((real, float(nulo.mean()), float(real / max(nulo.mean(), .5)), float((real - nulo.mean()) / (nulo.std() + 1e-9)), float((1 + (nulo >= real).sum()) / (veces + 1))))
    return out


def control(t):
    caras_rs, ajuste, caso, i = t
    rng = np.random.default_rng([SEED, caso, i])
    if caso == 0:
        caras = []
        for rs in caras_rs:
            x, k, c = markov(rs, sum(map(len, rs)), rng), 0, []
            for r in rs:
                c.append([None if s is None else x[k + a] for a, s in enumerate(r)])
                k += len(r)
            caras.append(c)
        return medir(caras, rng, 300)
    if caso == 1:
        formas, p, _ = pr.datos(pr.libro())
        filas = [f for c, _ in receta_enteras.renglones(ajuste, caras_rs, formas, p, rng) for f in c]
        y, k, hueco, rs = con_errores([s for f in filas for s in f], rng, 0.10), 0, np.mean([s is None for c in caras_rs for r in c for s in r]), []
        for f in filas:
            rs.append([None if rng.random() < hueco else y[k + a] for a in range(len(f))])
            k += len(f)
    else:
        rs = bor.control((bor.renglones(), bor.CASOS[0], 2 * i))
    caras, k = [], 0
    for c in caras_rs:
        caras.append(rs[k:k + len(c)])
        k += len(c)
    return medir(caras, rng, 300)


def calibrar():
    caras_rs, A = libro(), ajustados.ajustes()[0]
    with ProcessPoolExecutor(8) as ex:
        X = np.array(list(ex.map(control, [(caras_rs, A[i], c, i) for c in range(3) for i in range(TEXTOS)], chunksize=5))).reshape(3, TEXTOS, 2, 5)
    filas = [[c, m, TEXTOS, *(" a ".join(f"{u:.2f}" for u in np.percentile(X[j, :, q, w], [5, 50, 95])) for w in (2, 3)), round(float((X[j, :, q, 4] <= .01).mean()), 2)] for j, c in enumerate(CASOS) for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "medida", "textos", "veces más de lo esperado", "z", "p de 0.01 o menos"], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 59, "semilla": SEED,
        "medida_principal": "secuencias de tres signos que se repiten, frente a las que dan por sí solas las parejas de cada cara",
        "detectado_en_controles": {f"{f[0]}: {f[1]}": f[5] for f in filas},
        "predicciones": {
            "P1": "las ternas se repiten más de lo que dan las parejas de cada cara: p de 0.01 o menos",
            "P2": "también sin 3b: p de 0.01 o menos",
            "P3": "las cuaternas se repiten más de lo que dan las ternas de cada cara: p de 0.05 o menos",
        },
        "que_la_refutaria": "que las parejas de cada cara basten: no habría trozos como palabras, solo costumbres sobre qué signo sigue a cuál",
        "limite_conocido": "que haya trozos repetidos no dice si son palabras de una lengua o inventadas",
        "ya_visto": "las pruebas 7, 9, 28, 39 y 55; en ellas las parejas se conservaban en todo el libro, no cara a cara",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    d = libro()
    con = medir(d, np.random.default_rng(SEED), 5000)
    sin = medir([rs for c, rs in zip(CARAS, d) if c != "3b"], np.random.default_rng(SEED), 5000)
    filas = [[n, m, v[q][0], round(v[q][1], 1), round(v[q][2], 2), round(v[q][3], 2), round(v[q][4], 4)] for n, v in (("once caras", con), ("sin 3b", sin)) for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}.csv", ["caras", "medida", "repetidas", "esperadas", "veces más", "z", "p"], filas)
    ver = {"P1": con[0][4] <= .01, "P2": sin[0][4] <= .01, "P3": con[1][4] <= .05}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
