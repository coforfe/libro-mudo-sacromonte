"""Añadido a la prueba 17, después de ver el resultado: ¿de quién son las diferencias con el otro modelo?

Uso: python3 -I analisis/anadido_errores_libro.py .

En la 8a, el otro modelo leyó dos veces. Si sus dos lecturas coinciden entre sí y no con la nuestra, hay un desacuerdo firme; si cada vez leyó una
cosa, la diferencia es de su propia inseguridad.
"""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from transcripcion import FORMA, MEDIDAS, guardar, leer, pares_por_renglon  # noqa: E402

RES, f = ROOT / "resultados", MEDIDAS[FORMA]
a, b = (leer(RES / f"prueba_acuerdo_transcripcion_8a_pasada{p}.csv", "8a") for p in (1, 2))
usados = {r: [x for x, y in ps if x and y and f(x) == f(y)] for r, ps in pares_por_renglon(a, b).items()}
otros = []
for p in (1, 2):
    s = leer(RES / f"prueba_otros_lectores_8a_sonnet{p}.csv", "8a")
    otros.append({(r, x["x"]): y for r, ps in pares_por_renglon(usados, s).items() for x, y in ps if x})
n = {"los dos leen lo mismo que nosotros": 0, "los dos leen otra cosa, y la misma": 0, "los dos leen otra cosa, y distinta": 0, "solo uno lee otra cosa": 0, "alguno no lo ve": 0}
for r, xs in usados.items():
    for x in xs:
        u, v = (o[r, x["x"]] for o in otros)
        if not u or not v:
            k = "alguno no lo ve"
        elif f(u) == f(x) == f(v):
            k = "los dos leen lo mismo que nosotros"
        elif f(u) != f(x) and f(v) != f(x):
            k = "los dos leen otra cosa, y la misma" if f(u) == f(v) else "los dos leen otra cosa, y distinta"
        else:
            k = "solo uno lee otra cosa"
        n[k] += 1
t = sum(n.values())
filas = [[k, v, round(v / t, 3)] for k, v in n.items()]
guardar(RES / "prueba_errores_clave_dos_lecturas.csv", ["caso", "signos", "parte"], filas)
for x in filas:
    print(*x, sep=" | ")
