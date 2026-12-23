"""Prueba 24: ¿puede cada signo valer por una sílaba?

Uso:
  python3 -I analisis/prueba_silabas.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_silabas.py . comprobar

Como la prueba 23, pero cada signo vale por una sílaba sencilla (consonante y vocal) en castellano, latín, italiano y catalán, con y sin las
consonantes sueltas del final, o por una letra árabe con su vocal larga. Busca la clave en siete caras y la mide en las otras cuatro.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270024
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import claves_once as co  # noqa: E402
import prueba_clave as pc  # noqa: E402
from inventos import FAMILIAS  # noqa: E402
from silabas import textos_silabas  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE = ROOT / "resultados", "prueba_silabas"
CUENTAS, POSITIVOS, ERROR = ("cuerpo", "forma", "forma y puntos"), 8, 0.10
_T = {}


def lenguas():
    if not _T:
        _T.update(co.tablas(textos_silabas(ROOT)))
    return _T


def positivo(t):
    r1, r2, l, texto, _, i = t
    T = lenguas()[l]
    return co.positivo(r1, r2, T, T[2][texto], 1, ERROR, i, np.random.default_rng([SEED, 1, i]))


def negativo(t):
    r1, r2, l, tipo, i = t
    T = lenguas()
    otro = next(iter(T[tipo][2].values())) if tipo in T else None
    return co.negativo(r1, r2, T[l][1], tipo, otro, ERROR, i, np.random.default_rng([SEED, 2, i]))


def calibrar():
    por_cuenta, T = {c: co.caras(c) for c in CUENTAS}, lenguas()
    r1, r2 = por_cuenta["forma"]
    pos, neg = [], []
    for l in T:
        for texto in T[l][2]:
            pos += [(r1, r2, l, texto, "", len(pos) + i) for i in range(POSITIVOS)]
        otras = [q for q in T if q.split(",")[0] != l.split(",")[0]]
        for c in ("forma", "forma y puntos"):
            for tipo, n in [(f, 1) for f in FAMILIAS] + [("orden entre vecinos del libro", 3), (otras[len(neg) % len(otras)], 1), (otras[(len(neg) + 3) % len(otras)], 1)]:
                neg += [(*por_cuenta[c], l, tipo, len(neg) + i) for i in range(n)]
    with ProcessPoolExecutor(8) as ex:
        vn, vp = np.array(list(ex.map(negativo, neg, chunksize=2))), np.array(list(ex.map(positivo, pos, chunksize=2)))
    filas, ln = [], np.array([t[2] for t in neg])
    for l in T:
        w = {}
        for t, v in zip(pos, vp):
            if t[2] == l:
                w.setdefault(t[3], []).append(v)
        filas += co.resumen(l, {k: np.array(v) for k, v in w.items()}, list(w), vn[ln == l])
    guardar(RES / f"{BASE}_calibracion.csv", co.CAB, filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 24, "semilla": SEED,
        "medida_principal": "ventaja por signo de la mejor clave de sílabas en 6b, 7a, 7b y 8b, buscada en las otras siete caras, sobre el mejor de dos rivales sin clave",
        "criterio": "una clave encaja si su ventaja supera a la de todos los controles negativos de esa lengua y tres búsquedas coinciden en el 60 % o más de los signos",
        "predicciones": {
            "P1": "ninguna de las 54 combinaciones (9 maneras de partir en sílabas, 2 sentidos, 3 maneras de contar signos) cumple el criterio",
            "P2": "la mejor ventaja del libro queda por debajo de cero: predice peor que no tener clave",
        },
        "que_la_refutaria": "una combinación que cumpla el criterio; aun así habría que repetirla en caras nuevas antes de proponer nada",
        "limite_conocido": "sílabas sencillas y reglas propias; en latín, italiano y catalán sin finales los controles se detectan el 38 % de las veces o menos, así que ahí un no vale poco; no cubre silabarios con más de un signo por sílaba, ni el árabe con vocales breves",
        "ya_visto": "las pruebas 16, 18 y 19, con claves de letras",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def uno_del_libro(t):
    r1, r2, l, i = t
    return co.medir(r1, r2, lenguas()[l][1], i)[:2]


def comprobar():
    with (RES / f"{BASE}_calibracion.csv").open(encoding="utf-8") as h:
        umbral = {f["lengua"]: float(f["ventaja_maxima"]) for f in csv.DictReader(h) if f["control"] == "negativos"}
    rs = {c: co.caras(c) for c in CUENTAS}
    casos = [(c, l, d) for c in CUENTAS for l in umbral for d in ("izquierda a derecha", "derecha a izquierda")]
    t = [(*(pc.reves(r) if d.startswith("derecha") else r for r in rs[c]), l, i) for i, (c, l, d) in enumerate(casos)]
    with ProcessPoolExecutor(8) as ex:
        v = list(ex.map(uno_del_libro, t))
    filas = [[*q, round(g, 3), round(umbral[q[1]], 3), round(e, 3), "sí" if g > umbral[q[1]] and e >= co.IGUALES else "no"] for q, (g, e) in zip(casos, v)]
    guardar(RES / f"{BASE}.csv", ["cuenta", "lengua", "sentido", "ventaja_sobre_el_mejor_rival", "umbral", "coincidencia", "encaja"], filas)
    mejor = max(filas, key=lambda f: f[3] - f[4])
    ver = {"combinaciones": len(filas), "encajan": sum(f[6] == "sí" for f in filas), "superan_solo_la_ventaja": sum(f[3] > f[4] for f in filas), "mejor": mejor[:6],
           "P1": all(f[6] == "no" for f in filas), "P2": max(f[3] for f in filas) < 0}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in sorted(filas, key=lambda f: f[4] - f[3])[:14]:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
