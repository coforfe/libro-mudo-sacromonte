"""Añadido a la prueba 93, hecho después de comprobarla y sin predicción: a la calidad de la figura, ¿se distinguen las dos escrituras?

Uso:
  python3 -I analisis/anadido_renglon_16.py .

Aplica las medidas de la prueba 93 (sorpresa, parejas que el libro repite, cuerpos con barra) a cuatro cosas leídas tal cual por los mismos
lectores: los tramos de escritura muda de la figura 35, sus tramos de letra legible y los dos renglones mudos rebajados a esa calidad. Añade
cuántos signos cabrían en los tramos mudos con el espacio que ocupan en esos dos renglones.
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_letra_legible as leg  # noqa: E402
import prueba_renglon_16 as r16  # noqa: E402

CAB = ["qué se lee, tal cual", "lecturas", "signos por lectura", *leg.CAB[1:6]]


def main():
    T, ancho = r16.tramos(), round(r16.ANCHO_FIGURA * r16.AMPLIA)
    lei = r16.leidas(("libro 16", "mudo rebajado", "mudo rebajado fijo"))
    grupos = {}
    for tipo in ("muda", "legible"):
        for i in (0, 1):
            sig = [s for l in sorted(T) for s in lei["libro 16", l, "tal cual"][i] if any(a <= r16.en_figura(s, "tal cual", ancho) <= b for a, b, t in T[l] if t == tipo)]
            grupos.setdefault(f"figura 35, tramos de escritura {tipo}", []).append(leg.medidas(sig))
    pasos = []
    for (cl, t, po), v in sorted(lei.items()):
        if cl != "libro 16" and po == "tal cual":
            grupos[f"renglón mudo rebajado {t}"] = [leg.medidas(x, t.split()[0]) for x in v]
            pasos += [(max(s["x"] for s in x) - min(s["x"] for s in x)) / (len(x) - 1) for x in v]
    filas = [[n, len(m), *(round(float(q), 3) for q in np.mean(np.array(m, float), axis=0))] for n, m in grupos.items()]
    largo = sum((b - a) * r16.AMPLIA for ts in T.values() for a, b, t in ts if t == "muda")
    filas.append(["signos que cabrían en los tramos mudos, según el espacio de los dos renglones: menor y mayor", len(pasos), f"{largo / max(pasos):.0f} a {largo / min(pasos):.0f}", *[""] * 5])
    leg.guardar(leg.RES / "prueba_renglon_16_escrituras.csv", CAB, filas)
    for f in filas:
        print(*f, sep=" | ")


if __name__ == "__main__":
    main()
