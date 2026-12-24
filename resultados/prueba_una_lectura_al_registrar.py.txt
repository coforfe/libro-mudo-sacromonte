"""Prueba 66: ¿dependen los resultados de haber juntado dos lecturas?

Uso:
  python3 -I analisis/prueba_una_lectura.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_una_lectura.py . comprobar

Las pruebas usan los signos en que coinciden dos lecturas; donde no coinciden, la cadena se corta. Aquí se repiten tres resultados con cada lectura por separado: los trozos repetidos más allá de
las parejas en todo el libro (como en las pruebas 7 y 9), más allá de las parejas de cada cara (59) y el parecido entre láminas seguidas (48). También con la lectura de otro
modelo (prueba 2) en 3b y 8a. Con una sola lectura hay más signos y más errores.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270066
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import ajustados  # noqa: E402
import prueba_laminas as lam  # noqa: E402
import prueba_mas_alla as mas  # noqa: E402
import receta_enteras  # noqa: E402
from orden import consenso  # noqa: E402
from secuencias import CARAS, NUEVOS, con_errores, markov, prueba_ternas, ternas  # noqa: E402
from transcripcion import CUERPOS, FORMA, guardar, leer  # noqa: E402

pr, RES, BASE, TEXTOS, VECES = ajustados.pr, ROOT / "resultados", "prueba_una_lectura", 150, 5000
CORTAN = (*NUEVOS, "XX", "OT")
CASOS = ("solo las parejas de cada cara", "receta que repite sin cambiar")
OTRO = {"3b": "prueba_otros_lectores_3b_sonnet1.csv", "8a": "prueba_otros_lectores_8a_sonnet1.csv"}


def limpiar(rs):
    return [[None if s is None or s[0] in CORTAN else s for s in r] for r in rs]


def lecturas():
    """{nombre: {cara: renglones}}"""
    a, b = ({c: leer(RES / f"{CARAS[c]}_{c}_pasada{p}.csv", c, CUERPOS + NUEVOS) for c in CARAS} for p in (1, 2))
    o = {c: leer(RES / f, c, CUERPOS + NUEVOS) for c, f in OTRO.items()}
    out = {"las dos juntas": {c: limpiar(consenso(a[c], b[c], FORMA)) for c in CARAS}}
    for n, x in (("solo la primera", a), ("solo la segunda", b)):
        out[n] = {c: limpiar(consenso(x[c], x[c], FORMA)) for c in CARAS}
    out["la primera, con otro modelo en 3b y 8a"] = {**out["solo la primera"], **{c: limpiar(consenso(x, x, FORMA)) for c, x in o.items()}}
    return out


def ordenes(d):
    """El menor de los dos valores de p de la prueba 48, y la mayor de las dos correlaciones."""
    v = lam.medir(d)
    return min(v[1], v[3]), max(v[0], v[2])


def control(t):
    d, ajuste, caso, i = t
    rng = np.random.default_rng([SEED, caso, i])
    caras_rs = list(d.values())
    if caso == 0:
        filas = []
        for rs in caras_rs:
            x, k = markov(rs, sum(map(len, rs)), rng), 0
            for r in rs:
                filas.append(x[k:k + len(r)])
                k += len(r)
    else:
        formas, p, _ = pr.datos(pr.libro())
        filas = [f for c, _ in receta_enteras.renglones(ajuste, caras_rs, formas, p, rng) for f in c]
    plano = np.empty(sum(map(len, filas)), dtype=object)
    plano[:] = [s for f in filas for s in f]
    # Una sola lectura: más errores (17 %) y casi ningún hueco
    y, k, out = con_errores(plano, rng, 0.17), 0, []
    for rs in caras_rs:
        cara = []
        for _ in rs:
            f = filas[sum(map(len, out)) + len(cara)]
            cara.append([None if rng.random() < 0.02 else y[k + a] for a in range(len(f))])
            k += len(f)
        out.append(cara)
    return [mas.medir(out, rng, 300)[0][4], prueba_ternas([t for c in out for t in ternas(c)], rng, 300)[3]]


def calibrar():
    d, A = lecturas()["las dos juntas"], ajustados.ajustes()[0]
    with ProcessPoolExecutor(8) as ex:
        X = np.array(list(ex.map(control, [(d, A[i], c, i) for c in range(2) for i in range(TEXTOS)], chunksize=5))).reshape(2, TEXTOS, 2)
    filas = [[c, TEXTOS, *(round(float((X[j, :, q] <= .01).mean()), 2) for q in range(2))] for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control, leído una sola vez", "textos", "más allá de las parejas de cada cara: p de 0.01 o menos", "más allá de las parejas del libro: p de 0.01 o menos"], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 66, "semilla": SEED,
        "medida_principal": "si se mantienen, con cada lectura por separado, los trozos repetidos (pruebas 9 y 59) y el parecido entre láminas seguidas (48)",
        "detectado_en_controles": {f[0]: f[2:] for f in filas},
        "predicciones": {
            "P1": "con cada lectura por separado, las ternas se repiten más de lo que dan las parejas de cada cara: p de 0.01 o menos en las dos",
            "P2": "también al poner la lectura de otro modelo en 3b y 8a, y también más allá de las parejas de todo el libro",
            "P3": "con cada lectura por separado, las láminas seguidas se parecen más: p de 0.05 o menos en alguno de los dos órdenes, en las dos lecturas",
        },
        "que_la_refutaria": "que alguno de los tres resultados desaparezca con una sola lectura",
        "limite_conocido": "los dos lectores son el mismo modelo y pueden compartir errores; el otro modelo solo leyó dos caras",
        "ya_visto": "los tres resultados con las dos lecturas juntas; ninguno con una sola",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def una(t):
    n, d = t
    rs, rng = list(d.values()), np.random.default_rng(SEED)
    m, g, o = mas.medir(rs, rng, VECES), prueba_ternas([t for c in rs for t in ternas(c)], rng, VECES), ordenes(d)
    return [n, sum(s is not None for c in rs for r in c for s in r), m[0][0], round(m[0][2], 2), round(m[0][3], 1), round(m[0][4], 4), round(m[1][2], 2), round(m[1][4], 4), round(g[0] / g[1], 2), round(g[2], 1), round(g[3], 4), round(o[1], 2), round(o[0], 4)]


def comprobar():
    with ProcessPoolExecutor(4) as ex:
        filas = list(ex.map(una, lecturas().items()))
    guardar(RES / f"{BASE}.csv", ["lectura", "signos", "ternas repetidas", "veces más que por las parejas de cada cara", "z", "p", "cuaternas: veces más que por las ternas", "p de las cuaternas",
                                  "veces más que por las parejas del libro", "z del libro", "p del libro", "láminas seguidas: correlación", "p de las láminas"], filas)
    ver = {"P1": all(f[5] <= .01 for f in filas[1:3]), "P2": filas[3][5] <= .01 and filas[3][10] <= .01, "P3": all(f[12] <= .05 for f in filas[1:3])}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
