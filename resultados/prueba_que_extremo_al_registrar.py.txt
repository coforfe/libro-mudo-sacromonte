"""Prueba 53: ¿se marca más el principio o el final de las palabras?

Uso:
  python3 -I analisis/prueba_que_extremo.py . calibrar     # árabe, castellano y latín, ya usados en la prueba 50
  python3 -I analisis/prueba_que_extremo.py . comprobar    # además, italiano, catalán, hebreo y palabras inventadas; y el libro

En el libro solo el borde derecho de los renglones tiene signos preferidos (prueba 50). Si en las lenguas uno de los dos extremos de las palabras se marca siempre más, eso diría
de qué lado acaban los renglones. Se escriben textos reales con los signos del libro, en renglones que no parten palabras, y se mide lo mismo en el principio y en el final.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270053
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_extremos as ext  # noqa: E402
from claves import _arabe, _latin  # noqa: E402
from mas_lenguas import _hebreo, _romance  # noqa: E402
from transcripcion import guardar, palabras_castellano  # noqa: E402

bor, pr, RES, BASE, TEXTOS = ext.bor, ext.pr, ext.RES, "prueba_que_extremo", 150
LENGUAS = {"árabe": lambda: _arabe(ROOT, "openiti_ar_ibnbattuta_rihla.txt"), "castellano": lambda: palabras_castellano(ROOT), "latín": lambda: _latin(ROOT, "pg218_latin_caesar.txt"),
           "catalán": lambda: _romance(ROOT, "ca_muntaner_texto.txt"), "hebreo": lambda: _hebreo(ROOT, "sefaria_he_albo_ikkarim.txt"), "italiano": lambda: _romance(ROOT, "pg21424_it_boccaccio_comento1.txt")}
VISTAS, INVENTO = ("árabe", "castellano", "latín"), "palabras inventadas"
bor.SEED = ext.SEED = SEED


def real(t):
    """(z del principio, z del final) de un texto en esa lengua."""
    rs, l, i = t
    if l not in bor._T:
        bor._T.clear()
        bor._T[l] = LENGUAS[l]()
    v = bor.control((rs, bor.CASOS[0], 1000 * list(LENGUAS).index(l) * 2 + 2 * i))
    return v[0][0], v[2][0]


def inventada(t):
    v = ext.inventadas(t)
    return v[0][0], v[2][0]


def densidad(X, x, ancho=0.7):
    """Parecido de x a los textos de X (núcleo de Gauss sobre las dos medidas)."""
    return float(np.exp(-((X - x) ** 2).sum(1) / 2 / ancho ** 2).mean()) + 1e-9


def ventaja(X, izq, der):
    """Cuántas veces más probable es que el lado derecho sea el final que el principio."""
    return densidad(X, np.array([izq, der])) / densidad(X, np.array([der, izq]))


def resumen(l, x):
    d = x[:, 1] - x[:, 0]
    return [l, len(x), *(" a ".join(f"{u:.2f}" for u in np.percentile(x[:, q], [5, 50, 95])) for q in (0, 1)), round(float((d > 0).mean()), 2)]


def calibrar():
    rs = bor.renglones()
    with ProcessPoolExecutor(8) as ex:
        X = {l: np.array(list(ex.map(real, [(rs, l, i) for i in range(TEXTOS)], chunksize=5))) for l in VISTAS}
    guardar(RES / f"{BASE}_controles.csv", ["lengua", "z del principio", "z del final"], [[l, *(round(float(q), 4) for q in f)] for l, x in X.items() for f in x])
    filas = [resumen(l, x) for l, x in X.items()]
    for l, x in X.items():
        otras = np.vstack([X[q] for q in VISTAS if q != l])
        v = np.array([ventaja(otras, *f) for f in x])
        filas[VISTAS.index(l)] += [round(float((v > 1).mean()), 2), round(float((v > 3).mean()), 2), round(float((v < 1 / 3).mean()), 2)]
    guardar(RES / f"{BASE}_calibracion.csv", ["lengua", "textos", "z del principio", "z del final", "se marca más el final", "acierta el lado con las otras dos", "acierta con ventaja de 3", "falla con ventaja de 3"], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 53, "semilla": SEED,
        "medida_principal": "si los signos del borde de unos renglones predicen los de otros, al principio y al final; y a cuál de los dos extremos se parece el borde derecho del libro",
        "acierto_en_controles": {f[0]: f[5] for f in filas},
        "predicciones": {
            "P1": "en italiano, catalán y hebreo también se marca más el final que el principio: en más de la mitad de los textos de cada una",
            "P2": "con las seis lenguas, es al menos 3 veces más probable que el borde derecho del libro sea el final de las palabras que el principio",
            "P3": "en las palabras inventadas ningún extremo se marca más: el final gana en entre el 40 y el 60 % de los textos",
        },
        "que_la_refutaria": "que en unas lenguas se marque más el final y en otras el principio",
        "limite_conocido": "si las palabras son inventadas, esto no dice nada del sentido de la escritura",
        "ya_visto": "en la prueba 50, los dos bordes del libro, y que en árabe, castellano y latín juntos se marca algo más el final. No las otras tres lenguas",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    rs, L = bor.renglones(), pr.libro()
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        X = {l: [] for l in VISTAS}
        for f in csv.DictReader(h):
            X[f["lengua"]].append([float(f["z del principio"]), float(f["z del final"])])
    Z = np.load(pr.BANCO_NPZ)
    v = np.array(pr.medir(L, np.random.default_rng(pr.SEED)))
    o = np.argsort((np.clip((Z["X"] - v) / pr.escala(Z["X"])[1], -6, 6) ** 2).sum(1))[:pr.ELEGIDOS]
    ajustes = [list(map(float, Z["P"][q])) for q in o]
    with ProcessPoolExecutor(8) as ex:
        for l in LENGUAS:
            if l not in VISTAS:
                X[l] = list(ex.map(real, [(rs, l, i) for i in range(TEXTOS)], chunksize=5))
        X[INVENTO] = list(ex.map(inventada, [(rs, L, ajustes, i) for i in range(TEXTOS)], chunksize=5))
    X = {l: np.array(x) for l, x in X.items()}
    m = ext.medir(ext.renglones(), np.random.default_rng(ext.SEED))
    izq, der = m[0][0], m[2][0]
    filas = [[*resumen(l, x), round(ventaja(x, izq, der), 2)] for l, x in X.items()]
    todas = np.vstack([X[l] for l in LENGUAS])
    filas.append([*resumen("las seis lenguas", todas), round(ventaja(todas, izq, der), 2)])
    guardar(RES / f"{BASE}.csv", ["lengua", "textos", "z del principio", "z del final", "se marca más el final", "veces más probable que el borde derecho del libro sea el final"], filas)
    guardar(RES / f"{BASE}_libro.csv", ["borde", "z"], [["izquierdo", round(izq, 2)], ["derecho", round(der, 2)]])
    f = {q[0]: q for q in filas}
    ver = {"P1": all(f[l][4] > .5 for l in ("italiano", "catalán", "hebreo")), "P2": f["las seis lenguas"][5] >= 3, "P3": .4 <= f[INVENTO][4] <= .6}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for q in filas:
        print(*q, sep=" | ")
    print("libro", round(izq, 2), round(der, 2), ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
