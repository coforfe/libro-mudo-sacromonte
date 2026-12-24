"""Añadido a la prueba 91, después de ver el resultado: ¿es la luz de la foto la que adelgaza el trazo hacia abajo?

Uso: python3 -I analisis/prueba_cansancio_luz.py .

La luz se mide donde no hay escritura: en la franja de plomo que queda entre renglones, cuánto varía el gris de un punto a otro (el relieve del plomo se ve más con luz rasante) y lo claro que es. Se mira si cambia de
arriba abajo como el dibujo, y qué queda del cambio común al descontar, renglón a renglón, esas dos medidas.
"""
import csv
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_cansancio as can  # noqa: E402


def luz():
    out = []
    for c in sorted(can.aju.FOTOS):
        im = Image.open(ROOT / "datos/raw/figshare/XVII" / can.aju.FOTOS[c]).convert("L")
        k = im.width / 1500
        a, f = np.asarray(im.filter(ImageFilter.GaussianBlur(0.7 * k)), float), np.asarray(im.filter(ImageFilter.GaussianBlur(25 * k)), float)
        L = {int(r["renglon"]): [float(r[q]) * k for q in ("x_izq", "y_izq", "x_der", "y_der")] for r in csv.DictReader((ROOT / "analisis/renglones.csv").open()) if r["cara"] == c}
        for r in can.bor.lecturas(c):
            x0, y0, x1, y1 = L[r]
            # Franja de 10 píxeles, 52 por debajo de la línea: bajo las colas y sobre el renglón siguiente
            xs = np.linspace(x0 + 0.1 * (x1 - x0), x1 - 0.1 * (x1 - x0), 1200)
            ys = y0 + (y1 - y0) * (xs - x0) / (x1 - x0)
            p = [(np.clip((ys + d * k).astype(int), 0, a.shape[0] - 1), xs.astype(int)) for d in range(48, 58)]
            v, g = np.array([(a - f)[q] for q in p]), np.array([f[q] for q in p])
            out.append([np.log(np.percentile(v, 75) - np.percentile(v, 25) + 1e-6), np.log(np.median(g) + 1)])
    return np.array(out)


def main():
    cara, lugar, B = can.datos()
    G, caras = luz(), sorted(set(cara.tolist()))
    for c in caras:
        q = cara == c
        G[q] = (G[q] - G[q].mean(0)) / (G[q].std(0) + 1e-9)
    # Descontar la luz dentro de cada cara, con la relación común a todas, estimada sin contar el lugar
    X = np.column_stack([G, lugar])
    coef = np.linalg.lstsq(X, B, rcond=None)[0]
    limpio = B - G @ coef[:2]
    rng, filas = np.random.default_rng(can.SEED), []
    V = np.column_stack([G, np.zeros((len(G), 3))])
    P, p = can.pendientes(cara, lugar, V), can.medir(cara, lugar, V, rng, 200)[1]
    for q, n in enumerate(("relieve del plomo entre renglones", "claridad del plomo entre renglones")):
        filas.append([n, round(float(P[:, q].mean()), 3), int((P[:, q] < 0).sum()), round(float(p[q]), 4)])
    P, p = can.pendientes(cara, lugar, limpio), can.medir(cara, lugar, limpio, rng, 200)[1]
    for q, n in enumerate(can.MEDIDAS):
        filas.append([f"{n}, descontada la luz", round(float(P[:, q].mean()), 3), int((P[:, q] < 0).sum()), round(float(p[q]), 4)])
    can.guardar(can.RES / f"{can.BASE}_luz.csv", ["medida", "pendiente media, del centro al borde de abajo", "caras en que baja, de 11", "p de un cambio común"], filas)
    for f in filas:
        print(*f, sep=" | ")
    r = [np.corrcoef(G[:, a], B[:, 2])[0, 1] for a in (0, 1)]
    print("relación del grueso con el relieve y la claridad:", np.round(r, 2))


if __name__ == "__main__":
    main()
