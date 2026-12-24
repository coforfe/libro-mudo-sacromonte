"""Prueba 54: ¿imita la receta también los renglones?

Uso:
  python3 -I analisis/prueba_receta_renglones.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_receta_renglones.py . comprobar

La receta que inventa palabras cortas y repite las recientes sin cambiarlas se ajustó al libro en la prueba 37 sin mirar los renglones. Aquí se escribe con ella en renglones que no parten palabras y se toman las diez
medidas de las pruebas 47, 49 y 50. Se compara con la misma receta partiendo palabras y con textos reales en seis lenguas, con renglones enteros. Como no se sabe
el sentido de la escritura, de cada medida de dos lados se usan la suma y la diferencia sin signo.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270054
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_sentido_union as sen  # noqa: E402

medir_sentido = sen.medir
import prueba_cruce as cru  # noqa: E402

medir_cruce = cru.medir
import prueba_extremos as ext  # noqa: E402

medir_extremos = ext.medir
import prueba_que_extremo as que  # noqa: E402
import ajustados  # noqa: E402
import receta_enteras  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from secuencias import con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

bor, pr, RES, BASE, TEXTOS = ext.bor, ext.pr, ext.RES, "prueba_receta_renglones", 120
CASOS = ("receta, renglones enteros", "receta, partiendo palabras", "texto real, renglones enteros")
PARES = ("pareja de la unión", "corte en la unión", "trozos que cruzan", "borde según los demás renglones", "borde según los trozos repetidos")
MEDIDAS = tuple(f"{p}: {q}" for p in PARES for q in ("suma", "diferencia"))
# El generador de textos reales mide al terminar: aquí devuelve los renglones
bor.medir = lambda rs, rng: [[s and s[0] for s in r] for r in rs]
bor.SEED = SEED


def todas(caras, rng):
    """Las diez medidas, con los dos lados juntos."""
    (a, b, c, d), _ = medir_sentido(caras, rng)
    (e, f), _ = medir_cruce(caras, rng)
    z = [v[0] for v in medir_extremos([r for rs in caras for r in rs], rng)]
    out = []
    for x, y in ((a, b), (c, d), (e, f), (z[0], z[2]), (z[1], z[3])):
        out += [x + y, abs(x - y)]
    return [float(v) for v in out]


def control(t):
    caras_rs, L, ajustes, caso, i = t
    if caso < 2:
        rng = np.random.default_rng([SEED, caso, i])
        formas, p, _ = pr.datos(L)
        filas = [f for c, _ in receta_enteras.renglones(ajustes[i], caras_rs, formas, p, rng, caso == 0) for f in c]
        y, k, hueco, rs = con_errores([s for f in filas for s in f], rng, 0.10), 0, np.mean([s is None for c in caras_rs for r in c for s in r]), []
        for f in filas:
            rs.append([None if rng.random() < hueco else y[k + a] for a in range(len(f))])
            k += len(f)
    else:
        l = list(que.LENGUAS)[i % 6]
        if l not in bor._T:
            bor._T.clear()
            bor._T[l] = que.LENGUAS[l]()
        rs = bor.control((bor.renglones(), bor.CASOS[0], 2 * i))
    caras, k = [], 0
    for c in caras_rs:
        caras.append(rs[k:k + len(c)])
        k += len(c)
    return todas(caras, np.random.default_rng([SEED, 9, caso, i]))


def lejos(X, V):
    """Distancia de cada fila de V al centro de X, en unidades de su propia dispersión."""
    m, s = X.mean(0), X.std(0) + 1e-9
    z, C = (np.atleast_2d(V) - m) / s, np.cov(((X - m) / s).T)
    return np.einsum("ij,jk,ik->i", z, np.linalg.inv(0.9 * C + 0.1 * np.eye(len(m))), z)


def calibrar():
    caras_rs, L = sen.libro(), pr.libro()
    ajustes = ajustados.ajustes()[0]
    with ProcessPoolExecutor(8) as ex:
        X = np.array(list(ex.map(control, [(caras_rs, L, ajustes, c, i) for c in range(3) for i in range(TEXTOS)], chunksize=2)))
    g, voto = np.repeat(range(3), TEXTOS), np.zeros(len(X), int)
    for k in range(5):
        dentro = np.tile(np.arange(TEXTOS) // 6 % 5 != k, 3)
        voto[~dentro] = regla(X[dentro], g[dentro])(X[~dentro]).argmax(1)
    guardar(RES / f"{BASE}_controles.csv", ["control", *MEDIDAS], [[CASOS[j], *(round(q, 4) for q in x)] for j, x in zip(g, X.tolist())])
    filas = [[c, TEXTOS, *(" a ".join(f"{u:.2f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for q in range(10)), *(round(float((voto[g == j] == h).mean()), 2) for h in range(3))] for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "textos", *MEDIDAS, *(f"asignado a: {c}" for c in CASOS)], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 54, "semilla": SEED,
        "medida_principal": "voto de una regla entre los tres controles, con las diez medidas de los renglones",
        "acierto_en_controles": {c: filas[j][12 + j] for j, c in enumerate(CASOS)},
        "predicciones": {
            "P1": "el libro cabe entre los textos de la receta con renglones enteros: no está más lejos del centro que el 95 % de ellos",
            "P2": "la regla no asigna el libro a la receta que parte palabras",
            "P3": "un borde mucho más marcado que el otro, como en el libro o más, sale en al menos el 5 % de los textos de la receta con renglones enteros",
        },
        "que_la_refutaria": "que la receta no dé nunca un solo borde marcado",
        "limite_conocido": "las medidas del libro ya se conocían una a una; lo nuevo es la comparación. Los textos reales no están ajustados al libro ni llevan frases repetidas, así que entre ellos y la receta el voto dice poco",
        "ya_visto": "las pruebas 47, 49, 50 y 53. Un primer control se descartó: usaba ajustes de la receta que cambia lo que repite, y repetía demasiado",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.DictReader(h))
    X, g = np.array([[float(f[m]) for m in MEDIDAS] for f in F]), np.array([CASOS.index(f["control"]) for f in F])
    x = np.array(todas(sen.libro(), np.random.default_rng(SEED)))
    voto = regla(X, g)(x)[0]
    filas = [[m, round(float(x[q]), 2), *(" a ".join(f"{u:.2f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for j in range(3))] for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}.csv", ["medida", "libro", *CASOS], filas)
    cabe = [float((lejos(X[g == j], X[g == j]) >= lejos(X[g == j], x)[0]).mean()) for j in range(3)]
    borde = [float((X[g == j][:, 7] >= x[7]).mean()) for j in range(3)]
    guardar(RES / f"{BASE}_votos.csv", ["control", "voto", "textos tan raros como el libro", "textos con los bordes tan desiguales como el libro"], [[c, *(round(float(q), 3) for q in f)] for c, *f in zip(CASOS, voto, cabe, borde)])
    ver = {"P1": cabe[0] >= .05, "P2": bool(voto[1] < voto.max()), "P3": borde[0] >= .05}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(voto.round(3).tolist(), "cabe", cabe, "bordes", borde, ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
