"""Añadido a la prueba 92, hecho después de comprobarla y sin predicción: ¿qué clases de forma tienen en común las dos escrituras?

Uso:
  python3 -I analisis/anadido_letra_legible.py .

Con las mismas lecturas de la prueba 92 (ocho lectores, dos por renglón), agrupa los cuerpos del protocolo en clases de forma y compara los seis
renglones mudos con los seis de letra legible, leídos tal cual. Añade las colas y los puntos. Da la media de los seis renglones (cada uno, la media de sus dos lectores) y el menor y el mayor de
los seis, para que se vea si la diferencia es de todos o de alguno.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
_s = importlib.util.spec_from_file_location("leg", ROOT / "analisis/prueba_letra_legible.py")
leg = importlib.util.module_from_spec(_s)
_s.loader.exec_module(leg)

CLASES = (("vertical sola, alta o corta (LA, D1)", ("LA", "D1")),
          ("ángulo u oblicua sola (CH, SL)", ("CH", "SL")),
          ("barra con patas (TE, GR, PI, CR, PC, UN, HD, HI, DT, DK)", tuple(leg.CON_BARRA)),
          ("otras formas de varios trazos (LD, LK, LI, TR, CG, OK, RO, NN, BA)", ("LD", "LK", "LI", "TR", "CG", "OK", "RO", "NN", "BA")),
          ("marcas sin cuerpo (SP, OB)", ("SP", "OB")),
          ("sin código (OT, XX)", ("OT", "XX")))
assert sorted(c for _, cs in CLASES for c in cs) == sorted(leg.TODOS), "las clases no reparten todos los cuerpos"


def valores(sig):
    n = len(sig)
    v = [sum(s["cuerpo"] in cs for s in sig) / n for _, cs in CLASES]
    return v + [sum(s["cola"] != "0" for s in sig) / n, sum(s["arriba"] for s in sig) / n, sum(s["abajo"] for s in sig) / n]


def main():
    lei = leg.leidas(("mudo", "legible"))
    nombres = [f"parte de signos: {n}" for n, _ in CLASES] + ["parte de signos con cola", "puntos encima, por signo", "puntos debajo, por signo"]
    col = {}
    for clase, postura in (("mudo", "tal cual"), ("legible", "tal cual"), ("legible", "en espejo")):
        tiras = [ab for (cl, t, po), ab in sorted(lei.items()) if cl == clase and po == postura]
        assert len(tiras) == 6
        por = np.array([np.mean([valores(x) for x in ab], axis=0) for ab in tiras])      # cada renglón: media de sus dos lectores, como en la prueba
        col[clase, postura] = (sum(len(x) for ab in tiras for x in ab), por.mean(0), por.min(0), por.max(0))
    cab = ["medida"]
    for clase, postura in col:
        cab += [f"{clase} {postura}", f"{clase} {postura}: menor de seis renglones", f"{clase} {postura}: mayor de seis renglones"]
    filas = [["signos leídos (dos lectores por renglón)"] + [x for k in col for x in (col[k][0], "", "")]]
    for i, n in enumerate(nombres):
        filas.append([n] + [round(float(x), 3) for k in col for x in (col[k][1][i], col[k][2][i], col[k][3][i])])
    leg.guardar(leg.RES / "prueba_letra_legible_clases.csv", cab, filas)
    for f in filas:
        print(*f, sep=" | ")


if __name__ == "__main__":
    main()
