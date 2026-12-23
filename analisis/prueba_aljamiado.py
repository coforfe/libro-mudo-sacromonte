"""Prueba 18: ¿encaja una clave sencilla en castellano escrito con letras árabes, o en italiano, catalán o hebreo?

Uso:
  python3 -I analisis/prueba_aljamiado.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_aljamiado.py . comprobar

Como la prueba 16, con otras lenguas y dos mejoras. Cada clave se busca tres veces desde puntos distintos: además de ganar a los rivales, las
búsquedas tienen que llegar a la misma clave. Y los controles llevan un 10 % de errores de lectura, no un 5 % (prueba 17).
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np

SEED = 20270018
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_clave as pc  # noqa: E402
from inventos import FAMILIAS  # noqa: E402
from mas_lenguas import todas  # noqa: E402
from orden import codificar  # noqa: E402
from secuencias import como_el_trazado, con_errores, markov  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES = ROOT / "resultados"
LENGUAS = ("aljamiado", "aljamiado sin puntos", "italiano", "catalán", "hebreo")
PARTIDAS, POSITIVOS, IGUALES, ERROR = 3, 12, 0.6, 0.10
pc.INTENTOS = 4


def preparar():
    if len(pc._T) < 9:
        pc._T.update(todas(ROOT))
    return pc._T


def medir(r1, r2, l, i):
    """Mediana de la ventaja en lo reservado y coincidencia entre las claves halladas; y la primera clave."""
    v = [pc.ajustar(r1, r2, l, 10 * i + q) for q in range(PARTIDAS)]
    xb = v[0][3]
    return float(np.median([a[0][0] for a in v])), float(np.mean([(a[1][xb] == b[1][xb]).mean() for a, b in combinations(v, 2)])), v[0]


def positivo(t):
    r1, r2, l, texto, modo, i = t
    rng, T = np.random.default_rng([SEED, 1, i]), preparar()
    s, n1, n2 = T[l][2][texto], sum(map(len, r1)), sum(map(len, r2))
    j = int(rng.integers(0, len(s) - n1 - n2))
    v = [(c, int(rng.integers(2)) if modo.startswith("dos") else 0) for c in s[j:j + n1 + n2]]
    tabla = {c: q for q, c in enumerate(sorted(set(v)))}
    y = con_errores([tabla[c] for c in v], rng, ERROR)
    g, igual, (_, clave, tipos, xb) = medir(como_el_trazado(y[:n1], r1), como_el_trazado(y[n1:], r2), l, i)
    inv = {q: c[0] for c, q in tabla.items()}
    return g, igual, float(np.mean([T[l][0][clave[q]] == inv[tipos[q]] for q in xb]))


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


def controles(por_cuenta):
    r1, r2 = por_cuenta["forma"]
    pos, neg = [], []
    for l in LENGUAS:
        for texto in preparar()[l][2]:
            for modo in ("un signo por letra", "dos signos por letra"):
                pos += [(r1, r2, l, texto, modo, len(pos) + i) for i in range(POSITIVOS)]
        otras = [q for q in ("castellano", "árabe", "latín", *LENGUAS) if q.split()[0] != l.split()[0]]
        for a, b in por_cuenta.values():
            for tipo, n in [(f, 4) for f in FAMILIAS] + [("orden entre vecinos del libro", 8)] + [(q, 2) for q in otras]:
                neg += [(a, b, l, tipo, len(neg) + i) for i in range(n)]
    with ProcessPoolExecutor(8) as ex:
        vn, vp = np.array(list(ex.map(negativo, neg, chunksize=8))), np.array(list(ex.map(positivo, pos, chunksize=4)))
    filas, umbral, ln = [], {}, np.array([t[2] for t in neg])
    for l in LENGUAS:
        w = vn[ln == l]
        umbral[l] = float(w[:, 0].max())
        filas.append([l, "negativos", "", len(w), round(float(np.median(w[:, 0])), 3), round(umbral[l], 3), round(float(np.median(w[:, 1])), 3), round(float(w[:, 1].max()), 3), "", ""])
        for texto, modo in dict.fromkeys((t[3], t[4]) for t in pos if t[2] == l):
            v = np.array([q for t, q in zip(pos, vp) if t[2:5] == (l, texto, modo)])
            pasa = (v[:, 0] > umbral[l]) & (v[:, 1] >= IGUALES)
            filas.append([l, texto, modo, len(v), round(float(np.median(v[:, 0])), 3), "", round(float(np.median(v[:, 1])), 3), "", round(float(pasa.mean()), 3), round(float(np.median(v[:, 2])), 3)])
    return filas, umbral


CAB = ["lengua", "texto", "modo", "textos", "ventaja_mediana", "ventaja_maxima", "coincidencia_mediana", "coincidencia_maxima", "detectados", "signos_bien_leidos"]


def calibrar():
    filas, _ = controles({c: (pc.renglones(pc.BUSCA, c), pc.renglones(pc.MIDE, c)) for c in pc.CUENTAS})
    guardar(RES / "prueba_aljamiado_calibracion.csv", CAB, filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 18, "semilla": SEED,
        "medida_principal": "ventaja por signo de la mejor clave en 4b, 5b, 6a y 6b, buscada en 3b, 8a, 4a y 5a, sobre el mejor de dos rivales sin clave",
        "criterio": f"una clave encaja si su ventaja supera a la de todos los controles negativos de esa lengua y, además, tres búsquedas coinciden en el {IGUALES:.0%} o más de los signos",
        "predicciones": {
            "P1": "ninguna de las 30 combinaciones (5 lenguas, 2 sentidos, 3 maneras de contar) cumple el criterio",
            "P2": "en ninguna coinciden las tres búsquedas en el 60 % de los signos, aunque se olvide la ventaja",
            "P3": "la combinación con más ventaja respecto a su umbral es de aljamiado, con o sin puntos",
        },
        "que_la_refutaria": "una combinación que cumpla el criterio; aun así no se propondría ninguna lectura sin repetirla en 7a, 7b y 8b",
        "limite_conocido": "el aljamiado se hace con reglas propias y simplificadas; con otra ortografía los controles se detectan el 17 % de las veces o menos, así que un no solo vale para la probada",
        "ya_visto": "la prueba 16 en árabe, castellano y latín; ninguna clave de estas lenguas sobre el libro",
    }
    (RES / "prueba_aljamiado_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def uno_del_libro(t):
    preparar()
    return medir(*t)[:2]


def comprobar():
    import csv
    with (RES / "prueba_aljamiado_calibracion.csv").open(encoding="utf-8") as h:
        umbral = {f["lengua"]: float(f["ventaja_maxima"]) for f in csv.DictReader(h) if f["texto"] == "negativos"}
    casos = [(c, l, d) for c in pc.CUENTAS for l in LENGUAS for d in ("izquierda a derecha", "derecha a izquierda")]
    rs = {c: (pc.renglones(pc.BUSCA, c), pc.renglones(pc.MIDE, c)) for c in pc.CUENTAS}
    t = [(*(pc.reves(r) if d.startswith("derecha") else r for r in rs[c]), l, i) for i, (c, l, d) in enumerate(casos)]
    with ProcessPoolExecutor(8) as ex:
        v = list(ex.map(uno_del_libro, t))
    filas = [[*q, round(g, 3), round(umbral[q[1]], 3), round(e, 3), "sí" if g > umbral[q[1]] and e >= IGUALES else "no"] for q, (g, e) in zip(casos, v)]
    guardar(RES / "prueba_aljamiado.csv", ["cuenta", "lengua", "sentido", "ventaja_sobre_el_mejor_rival", "umbral", "coincidencia", "encaja"], filas)
    mejor = max(filas, key=lambda f: f[3] - f[4])
    ver = {"encajan": sum(f[6] == "sí" for f in filas), "superan_solo_la_ventaja": sum(f[3] > f[4] for f in filas), "mejor": mejor[:3],
           "P1": all(f[6] == "no" for f in filas), "P2": max(f[5] for f in filas) < IGUALES, "P3": mejor[1].startswith("aljamiado")}
    (RES / "prueba_aljamiado_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
