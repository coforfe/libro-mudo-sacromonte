"""Prueba 7: ¿se repiten secuencias de tres signos más de lo que explica el orden entre vecinos?

Uso:
  python3 -I analisis/prueba_secuencias.py . calibrar     # controles y predicción
  python3 -I analisis/prueba_secuencias.py . comprobar

Cuenta las ternas repetidas en el consenso de 3b, 8a, 4a y 5a. Para comparar, permuta el tercer signo entre las ternas que comparten el
segundo: así se conservan exactamente las parejas de vecinos y solo se rompe lo que va más allá.
"""
import json
import sys
from pathlib import Path

import numpy as np

SEED = 20270007
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from orden import textos  # noqa: E402
from secuencias import cadenas, como_el_trazado, con_errores, contar, markov, nombre, prueba_ternas, ternas  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES = ROOT / "resultados"
LAS4 = ("3b", "8a", "4a", "5a")
VECES, TROZOS, VECES_CONTROL, ALFA = 5000, 150, 300, 0.01


def calibrar():
    rng = np.random.default_rng(SEED)
    rs = [r for v in cadenas(RES, LAS4).values() for r in v]
    n = sum(map(len, rs))
    filas = []

    def anotar(nom, sacar):
        v = [prueba_ternas(ternas(como_el_trazado(sacar(), rs)), rng, VECES_CONTROL) for _ in range(TROZOS)]
        filas.append([nom, TROZOS, round(float(np.mean([q[3] <= ALFA for q in v])), 3), *(round(float(q), 1) for q in np.percentile([q[2] for q in v], [5, 50, 95]))])
        print(*filas[-1], sep=" | ")
    for nom, s in textos(ROOT).items():
        def trozo(s=s):
            i = rng.integers(0, len(s) - n)
            return con_errores(s[i:i + n], rng)
        anotar(nom, trozo)
    anotar("simulado: solo el orden entre vecinos del libro", lambda: markov(rs, n, rng))
    guardar(RES / "prueba_secuencias_calibracion.csv", ["texto", "trozos", "detectado_p01", "z_5", "z_mediana", "z_95"], filas)
    pred = {
        "prueba": 7, "semilla": SEED, "signos": sum(s is not None for r in rs for s in r), "ternas": len(ternas(rs)),
        "medida_principal": "ternas repetidas en el consenso de las cuatro caras, frente a 5000 permutaciones que conservan las parejas de vecinos",
        "predicciones": {
            "P1": "hay más ternas repetidas de lo que explican las parejas: p de 0.01 o menos",
            "P2": "z queda por debajo de la mediana del árabe por letras",
            "P3": "al menos una terna sale 5 veces o más y en tres caras o más",
        },
        "que_la_refutaria": "p mayor que 0.01: el orden no iría más allá de los signos vecinos, como en un texto hecho signo a signo",
        "ya_visto": "las transcripciones; que un lector señaló en 4a la secuencia TE, LA.P, GR en cinco renglones; las parejas más frecuentes de 3b y 8a. "
                    "Ningún recuento de ternas",
    }
    (RES / "prueba_secuencias_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    rng = np.random.default_rng(SEED)
    cs = cadenas(RES, LAS4)
    todas = [r for v in cs.values() for r in v]
    casos = {"las cuatro caras": todas, **{f"solo {c}": v for c, v in cs.items()},
             "sin D1 ni colas I, D y O": [[None if s is None or s[0] == "D1" or s[1] in "IDO" else s for s in r] for r in todas]}
    filas, val = [], {}
    for n, rs in casos.items():
        t = ternas(rs)
        val[n] = prueba_ternas(t, rng, VECES)
        filas.append([n, len(t), val[n][0], round(val[n][1], 1), round(val[n][2], 2), round(val[n][3], 4)])
    guardar(RES / "prueba_secuencias.csv", ["caso", "ternas", "repetidas", "esperadas", "z", "p"], filas)
    lista = []
    for largo in (3, 4, 5, 6):
        c, donde = contar(cs, largo)
        lista += [[largo, nombre(g), v, len(set(donde[g])), " ".join(f"{q}:{donde[g].count(q)}" for q in LAS4 if q in donde[g])]
                  for g, v in sorted(c.items(), key=lambda q: (-q[1], nombre(q[0]))) if v >= (3 if largo == 3 else 2)]
    guardar(RES / "prueba_secuencias_lista.csv", ["largo", "secuencia", "veces", "caras", "reparto"], lista)
    import csv
    ref = {f["texto"]: float(f["z_mediana"]) for f in csv.DictReader((RES / "prueba_secuencias_calibracion.csv").open(encoding="utf-8"))}
    v = val["las cuatro caras"]
    ver = {"P1": v[3] <= ALFA, "P2": v[2] < ref["árabe, letras"], "P3": any(f[0] == 3 and f[2] >= 5 and f[3] >= 3 for f in lista)}
    (RES / "prueba_secuencias_veredicto.json").write_text(json.dumps(ver, indent=1) + "\n", encoding="utf-8")
    for f in filas + lista:
        print(*f, sep=" | ")
    print(ver)


{"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
