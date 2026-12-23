"""Prueba 3: ¿hay demasiados signos distintos para un alfabeto?

Uso:
  python3 -I analisis/prueba_signos_distintos.py . calibrar     # textos de comparación y predicción
  python3 -I analisis/prueba_signos_distintos.py . comprobar

Cuenta los signos distintos en que coinciden las dos pasadas de la prueba 1 y los compara con trozos del mismo tamaño de textos
reales: castellano y árabe, este contado por letras y por la forma que toma cada letra según su posición en la palabra.
"""
import json
import sys
from pathlib import Path

import numpy as np

SEED = 20270003
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from orden import codificar, consenso, textos  # noqa: E402
from transcripcion import FORMA, guardar, leer  # noqa: E402

RES = ROOT / "resultados"
CARAS = ("3b", "8a")
TROZOS = 1000
TODO = "todo (forma y puntos)"
PAREJA = {FORMA: ("castellano, letras", "árabe, letras sin puntos", "árabe, formas según posición, sin puntos"),
          TODO: ("castellano, letras", "árabe, letras", "árabe, formas según posición")}


def contar(x, k):
    n = np.bincount(x, minlength=k)
    p = n[n > 0] / n.sum()
    return int((n > 0).sum()), int((n >= 2).sum()), float(2 ** -(p * np.log2(p)).sum())


def libro(medida):
    s = [x for c in CARAS for r in consenso(*(leer(RES / f"prueba_acuerdo_transcripcion_{c}_pasada{p}.csv", c) for p in (1, 2)), medida)
         for x in r if x is not None]
    return codificar(s)


def trozos(n, rng):
    out = {}
    for nombre, s in textos(ROOT).items():
        x, k = codificar(s)
        out[nombre] = np.array([contar(x[i:i + n], k) for i in rng.integers(0, len(x) - n, TROZOS)])
    return out


def calibrar():
    pred = {
        "prueba": 3, "semilla": SEED,
        "medida_principal": "número de formas distintas (cuerpo y cola) en los signos en que coinciden las dos pasadas, frente a 1000 trozos del mismo tamaño",
        "predicciones": {
            "P1": "las 41 formas quedan dentro del 95 % central del árabe por formas según la posición, sin puntos, o por debajo",
            "P2": "las 41 formas superan el 97,5 % de los trozos de castellano y de árabe por letras sin puntos",
            "P3": "contando los puntos, los 69 signos distintos quedan dentro del 95 % central del árabe por formas según la posición, o por debajo",
            "P4": "el número eficaz de signos (que da menos peso a los raros), sin puntos, también cae dentro del 95 % central del árabe por formas o por debajo",
        },
        "que_la_refutaria": "P1 y P3 falsas: habría más signos distintos que en el árabe con todas sus formas, y el argumento de los editores contra un alfabeto se reforzaría",
        "ya_visto": "los recuentos 41 y 69, publicados con la prueba 1; ningún recuento de los textos de comparación ni el número eficaz",
    }
    (RES / "prueba_signos_distintos_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    rng = np.random.default_rng(SEED)
    filas, val = [], {}
    for medida, comparar in PAREJA.items():
        x, k = libro(medida)
        real = contar(x, k)
        filas.append([medida, "Libro Mudo (3b y 8a)", len(x), real[0], "", "", real[1], "", "", round(real[2], 1), "", "", ""])
        tz = trozos(len(x), rng)
        for nombre in comparar:
            q = np.percentile(tz[nombre], [50, 2.5, 97.5], axis=0)
            val[medida, nombre] = (real, q)
            filas.append([medida, nombre, len(x), *(round(float(q[i, j]), 1) for j in range(3) for i in range(3)),
                          round(float((tz[nombre][:, 0] < real[0]).mean()), 3)])
    guardar(RES / "prueba_signos_distintos.csv", ["medida", "texto", "signos", "distintos", "distintos_2.5", "distintos_97.5", "con_2_o_mas",
                                                  "con_2_o_mas_2.5", "con_2_o_mas_97.5", "eficaces", "eficaces_2.5", "eficaces_97.5",
                                                  "fraccion_de_trozos_con_menos_distintos_que_el_libro"], filas)
    a = val[FORMA, "árabe, formas según posición, sin puntos"]
    b = val[TODO, "árabe, formas según posición"]
    ver = {"P1": bool(a[0][0] <= a[1][2, 0]),
           "P2": all(bool(a[0][0] > val[FORMA, t][1][2, 0]) for t in PAREJA[FORMA][:2]),
           "P3": bool(b[0][0] <= b[1][2, 0]), "P4": bool(a[0][2] <= a[1][2, 2]),
           "forma_dentro_del_95": bool(a[1][1, 0] <= a[0][0] <= a[1][2, 0]), "todo_dentro_del_95": bool(b[1][1, 0] <= b[0][0] <= b[1][2, 0])}
    (RES / "prueba_signos_distintos_veredicto.json").write_text(json.dumps(ver, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


{"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
