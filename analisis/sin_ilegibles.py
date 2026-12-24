"""Añadido de la prueba 54, hecho después de ver el resultado: ¿cambia algo sin los signos ilegibles?

Uso: python3 -I analisis/sin_ilegibles.py .
Los códigos XX (ilegible) y OT (no es ninguno de los conocidos) contaban como signos en las pruebas que leen los renglones con «cadenas», y cinco de los siete XX caen en el
borde derecho. Aquí se quitan y se repiten, solo para el libro, las medidas de las pruebas 44, 45, 47, 48, 49, 54, 55 y 56.
"""
import csv
import sys
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_receta_renglones as ren  # noqa: E402
import prueba_dos_caras as dos  # noqa: E402
import prueba_laminas as lam  # noqa: E402
import prueba_piezas_cerca as pie  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from secuencias import CARAS, cadenas  # noqa: E402

RES = ren.RES
con = cadenas(RES, tuple(CARAS))
sin = {c: [[None if s and s[0] in ("XX", "OT") else s for s in r] for r in rs] for c, rs in con.items()}
F = list(csv.DictReader((RES / "prueba_receta_renglones_controles.csv").open(encoding="utf-8")))
X, g = np.array([[float(f[m]) for m in ren.MEDIDAS] for f in F]), np.array([ren.CASOS.index(f["control"]) for f in F])
filas = []
for n, d in (("con ilegibles, como se selló", con), ("sin ilegibles", sin)):
    rs = list(d.values())
    filas += [[44, n, m, round(float(np.exp(v)), 2)] for m, v in zip(lam.voc.MEDIDAS, lam.voc.medir(d))]
    v = pie.pal.medir([r for r in sum(rs, [])], np.random.default_rng(pie.pal.SEED))[0]
    filas += [[45, n, m, round(q, 3)] for m, q in zip(pie.pal.MEDIDAS, v)]
    a, p = ren.medir_sentido(rs, np.random.default_rng(20270047))
    filas += [[47, n, m, round(v, 3)] for m, v in zip(("pareja de la unión, hacia la derecha", "pareja de la unión, hacia la izquierda", "corte, hacia la derecha", "corte, hacia la izquierda"), a)]
    v = lam.medir(d)
    filas += [[48, n, f"{o}: {m}", round(v[2 * q + k], 4)] for q, o in enumerate(lam.ORDENES) for k, m in enumerate(("correlación", "p"))]
    a, p = ren.medir_cruce(rs, np.random.default_rng(20270049))
    filas += [[49, n, f"cruce, hacia la {m}: {t}", round(v, 3)] for q, m in enumerate(("derecha", "izquierda")) for t, v in (("valor", a[q]), ("p", p[q]))]
    x = np.array(ren.todas(rs, np.random.default_rng(ren.SEED)))
    filas += [[54, n, m, round(float(v), 2)] for m, v in zip(ren.MEDIDAS, x)]
    voto = regla(X, g)(x)[0]
    for j, c in enumerate(ren.CASOS):
        filas += [[54, n, f"voto a: {c}", round(float(voto[j]), 3)],
                  [54, n, f"textos tan raros como el libro: {c}", round(float((ren.lejos(X[g == j], X[g == j]) >= ren.lejos(X[g == j], x)[0]).mean()), 3)],
                  [54, n, f"textos con los bordes tan desiguales: {c}", round(float((X[g == j][:, 7] >= x[7]).mean()), 3)]]
    v = pie.medir(rs, np.random.default_rng(pie.SEED))
    filas += [[55, n, m, round(q, 3)] for m, q in zip(pie.MEDIDAS, v)]
    v = dos.medir(d)[0]
    filas += [[56, n, f"{o}: {m}", round(v[2 * q + k], 4)] for q, o in enumerate(dos.ORDENES) for k, m in enumerate(("correlación", "parte de las 32 igual o mejor"))]
k = len(filas) // 2
ren.guardar(RES / "sin_ilegibles.csv", ["prueba", "medida", "como se selló", "sin ilegibles"], [[a[0], a[2], a[3], b[3]] for a, b in zip(filas[:k], filas[k:])])
for a, b in zip(filas[:k], filas[k:]):
    print(a[0], a[2], a[3], b[3], sep=" | ")
