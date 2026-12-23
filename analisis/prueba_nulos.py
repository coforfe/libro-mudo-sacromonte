"""Prueba 19: ¿hay signos que no digan nada, puestos para despistar?

Uso:
  python3 -I analisis/prueba_nulos.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_nulos.py . comprobar

Busca la mejor clave permitiendo que algunos signos sean nulos, en ocho lenguas o maneras de escribirlas (el hebreo se
dejó fuera: el método no encontraba la clave ni en los textos que la tienen). Se mide como en la prueba 18: en
caras no usadas, frente a dos rivales sin clave, y exigiendo que tres búsquedas lleguen a la misma clave. Los controles llevan entre un 10 y
un 30 % de signos nulos y un 10 % de errores de lectura.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np

SEED = 20270019
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_clave as pc  # noqa: E402
from claves_nulos import buscar_nulos, nota_nulos  # noqa: E402
from inventos import FAMILIAS  # noqa: E402
from mas_lenguas import todas  # noqa: E402
from orden import codificar  # noqa: E402
from secuencias import como_el_trazado, con_errores, markov  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES = ROOT / "resultados"
LENGUAS = ("castellano", "árabe sin puntos", "árabe", "latín", "aljamiado", "aljamiado sin puntos", "italiano", "catalán")
NULOS, CUENTAS = (0.0, 0.1, 0.2, 0.3), ("cuerpo", "forma")
VUELTAS, INTENTOS, PARTIDAS, POSITIVOS, IGUALES, ERROR = 40000, 12, 3, 8, 0.6, 0.10


def preparar():
    if len(pc._T) < 9:
        pc._T.update(todas(ROOT))
    return pc._T


def medir(r1, r2, l, i):
    """Ventaja mediana en lo reservado, coincidencia entre claves, parte de nulos de la primera clave, clave, signos y texto reservado."""
    tablas = preparar()[l][1]
    tipos = sorted({s for r in r1 for s in r if s is not None}, key=str)
    t = {s: q for q, s in enumerate(tipos)}
    (xa, ia), (xb, ib) = pc.numeros(r1, t), pc.numeros(r2, t)
    veces = np.bincount(xa).astype(float)
    frec = float(np.log((veces + 0.5) / (veces.sum() + 0.5 * len(veces)))[xb].sum())
    rival = max(frec, pc.sin_clave(xa, ia, xb, ib, veces))
    claves = [buscar_nulos(xa, ia, veces, *tablas, VUELTAS, INTENTOS, 10 * i + q)[1] for q in range(PARTIDAS)]
    g = [(nota_nulos(xb, ib, c, veces, *tablas) - rival) / len(xb) for c in claves]
    igual = np.mean([(a[xb] == b[xb]).mean() for a, b in combinations(claves, 2)])
    return float(np.median(g)), float(igual), float((claves[0][xb] == len(tablas[2])).mean()), claves[0], tipos, xb


def positivo(t):
    r1, r2, l, nulos, i = t
    rng, T = np.random.default_rng([SEED, 1, i]), preparar()
    s, n1, n2 = next(iter(T[l][2].values())), sum(map(len, r1)), sum(map(len, r2))
    j, n = int(rng.integers(0, len(s) - n1 - n2)), n1 + n2
    hueco = rng.random(n) < nulos
    letras = iter(s[j:j + n])
    v = [("nulo", int(rng.integers(4))) if h else (next(letras), 0) for h in hueco]
    tabla = {c: q for q, c in enumerate(sorted(set(v)))}
    y = con_errores([tabla[c] for c in v], rng, ERROR)
    g, igual, _, clave, tipos, xb = medir(como_el_trazado(y[:n1], r1), como_el_trazado(y[n1:], r2), l, i)
    inv, alf = {q: c[0] for c, q in tabla.items()}, [*T[l][0], "nulo"]
    return g, igual, float(np.mean([alf[clave[q]] == inv[tipos[q]] for q in xb]))


def negativo(t):
    r1, r2, l, tipo, i = t
    rng, T, n1, n2 = np.random.default_rng([SEED, 2, i]), preparar(), sum(map(len, r1)), sum(map(len, r2))
    if tipo == "orden entre vecinos del libro":
        s = codificar([str(c) for c in markov(r1 if rng.random() < 0.5 else pc.reves(r1), n1 + n2, rng)])[0]
    elif tipo in FAMILIAS:
        x, _ = codificar([s for r in r1 for s in r if s is not None])
        s = FAMILIAS[tipo](np.bincount(x) / len(x), n1 + n2, rng)
    else:
        q = next(iter(T[tipo][2].values()))
        j = int(rng.integers(0, len(q) - n1 - n2))
        s = codificar(q[j:j + n1 + n2])[0]
    y = con_errores(s, rng, ERROR)
    return medir(como_el_trazado(y[:n1], r1), como_el_trazado(y[n1:], r2), l, i)[:2]


CAB = ["lengua", "nulos", "textos", "ventaja_mediana", "ventaja_maxima", "coincidencia_mediana", "detectados", "signos_bien_leidos"]


def calibrar():
    por_cuenta = {c: (pc.renglones(pc.BUSCA, c), pc.renglones(pc.MIDE, c)) for c in CUENTAS}
    r1, r2 = por_cuenta["forma"]
    pos = [(r1, r2, l, q, 1000 * k + 100 * n + i) for k, l in enumerate(LENGUAS) for n, q in enumerate(NULOS) for i in range(POSITIVOS)]
    neg = []
    for l in LENGUAS:
        otras = [q for q in LENGUAS if q.split()[0] != l.split()[0]]
        for a, b in por_cuenta.values():
            for tipo, n in [(f, 3) for f in FAMILIAS] + [("orden entre vecinos del libro", 6)] + [(q, 1) for q in otras]:
                neg += [(a, b, l, tipo, len(neg) + i) for i in range(n)]
    with ProcessPoolExecutor(8) as ex:
        vn, vp = np.array(list(ex.map(negativo, neg, chunksize=6))), np.array(list(ex.map(positivo, pos, chunksize=4)))
    filas, ln = [], np.array([t[2] for t in neg])
    for l in LENGUAS:
        w = vn[ln == l]
        techo = float(w[:, 0].max())
        filas.append([l, "negativos", len(w), round(float(np.median(w[:, 0])), 3), round(techo, 3), round(float(np.median(w[:, 1])), 3), "", ""])
        for q in NULOS:
            v = np.array([a for t, a in zip(pos, vp) if t[2:4] == (l, q)])
            filas.append([l, q, len(v), round(float(np.median(v[:, 0])), 3), "", round(float(np.median(v[:, 1])), 3),
                          round(float(((v[:, 0] > techo) & (v[:, 1] >= IGUALES)).mean()), 3), round(float(np.median(v[:, 2])), 3)])
    guardar(RES / "prueba_nulos_calibracion.csv", CAB, filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 19, "semilla": SEED,
        "medida_principal": "ventaja por signo de la mejor clave con nulos en 4b, 5b, 6a y 6b, buscada en 3b, 8a, 4a y 5a, sobre el mejor de dos rivales sin clave",
        "criterio": "una clave encaja si su ventaja supera a la de todos los controles negativos de esa lengua y tres búsquedas coinciden en el 60 % o más de los signos",
        "predicciones": {
            "P1": "ninguna de las 32 combinaciones (8 lenguas, 2 sentidos, 2 maneras de contar) cumple el criterio",
            "P2": "la mejor ventaja del libro sigue por debajo de cero: predice peor que no tener clave",
        },
        "que_la_refutaria": "una combinación que cumpla el criterio; aun así no se propondría ninguna lectura sin repetirla en 7a, 7b y 8b",
        "limite_conocido": "nulos puestos al azar y elegidos de cuatro signos; un falsario podría ponerlos con alguna costumbre",
        "ya_visto": "las pruebas 16 y 18, sin nulos",
    }
    (RES / "prueba_nulos_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def uno_del_libro(t):
    return medir(*t)[:3]


def comprobar():
    import csv
    with (RES / "prueba_nulos_calibracion.csv").open(encoding="utf-8") as h:
        umbral = {f["lengua"]: float(f["ventaja_maxima"]) for f in csv.DictReader(h) if f["nulos"] == "negativos"}
    rs = {c: (pc.renglones(pc.BUSCA, c), pc.renglones(pc.MIDE, c)) for c in CUENTAS}
    casos = [(c, l, d) for c in CUENTAS for l in LENGUAS for d in ("izquierda a derecha", "derecha a izquierda")]
    t = [(*(pc.reves(r) if d.startswith("derecha") else r for r in rs[c]), l, i) for i, (c, l, d) in enumerate(casos)]
    with ProcessPoolExecutor(8) as ex:
        v = list(ex.map(uno_del_libro, t))
    filas = [[*q, round(g, 3), round(umbral[q[1]], 3), round(e, 3), round(n, 3), "sí" if g > umbral[q[1]] and e >= IGUALES else "no"] for q, (g, e, n) in zip(casos, v)]
    guardar(RES / "prueba_nulos.csv", ["cuenta", "lengua", "sentido", "ventaja_sobre_el_mejor_rival", "umbral", "coincidencia", "parte_de_nulos", "encaja"], filas)
    mejor = max(filas, key=lambda f: f[3] - f[4])
    ver = {"encajan": sum(f[7] == "sí" for f in filas), "superan_solo_la_ventaja": sum(f[3] > f[4] for f in filas), "mejor": mejor[:3],
           "P1": all(f[7] == "no" for f in filas), "P2": max(f[3] for f in filas) < 0}
    (RES / "prueba_nulos_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
