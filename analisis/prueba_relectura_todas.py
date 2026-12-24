"""Añadido de la prueba 38, hecho después de ver el resultado: cada cara frente a las otras diez, con las lecturas nuevas de 3b y 8a.

Uso: python3 -I analisis/prueba_relectura_todas.py .
"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_relectura as p  # noqa: E402

p.CARAS.update({c: p.BASE for c in p.DOS})
d, filas = p.cadenas(p.RES, tuple(p.CARAS)), []
for c in d:
    p.DOS = (c,)
    (z, pv), s = p.distintas(d)[c], p.compartidas(d)[c]
    filas.append([c, round(z, 2), round(pv, 4), round(s, 3)])
    print(*filas[-1], sep=" | ")
p.guardar(p.RES / f"{p.BASE}_todas.csv", ["cara", "z_frente_a_las_otras_diez", "p", "secuencias_que_estan_en_las_otras_diez"], filas)
