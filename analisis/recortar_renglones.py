"""Recorta cada renglón de las caras transcritas, ampliado y con una regla de posiciones.

Uso: python3 -I analisis/recortar_renglones.py . [caras]     # sin caras, todas las de renglones.csv
Lee las fotos de datos/raw/figshare/XVII/ y las líneas de base de analisis/renglones.csv (puestas a mano, en píxeles de la foto
reducida a 1.500 de ancho). Endereza cada renglón, iguala la luz y lo parte en tramos sin solape: cada imagen lleva dos tramos,
uno encima del otro. Los números rojos son la posición horizontal en píxeles de la foto original, contada desde la izquierda del
recorte; la raya roja corta marca cada 50. Escribe en datos/derivados/renglones/ (no va a git: se rehace con este script).
"""
import csv
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

raiz = Path(sys.argv[1])
FOTOS = {"3b": "XVII 3b = 7b.jpg", "8a": "XVII 8a = 3r.jpg", "4a": "XVII 4a =III 6a.jpg", "5a": "XVII 5a = 5r.jpg",
         "4b": "XVII 4b = III 6b 220.jpg", "5b": "XVII 5b =5v .jpg",
         "6a": "XVII 6a = 4r.jpg", "6b": "XVII 6b=4v.jpg",
         "7a": "XVII 7a = 2v.jpg", "7b": "XVII 7b.jpg", "8b": "XVII 8b = 3v.jpg"}
elegidas = sys.argv[2:] or list(FOTOS)
ARRIBA, ABAJO = 62, 46      # margen sobre y bajo la línea de base, en píxeles de la foto reducida
TRAMO, AMPLIA = 700, 2      # ancho de cada tramo en píxeles de la foto original, y ampliación
REGLA = 34                  # alto de la franja con la regla
ROJO = (220, 0, 0)
LETRA = ImageFont.load_default(18)
salida = raiz / "datos/derivados/renglones"
salida.mkdir(parents=True, exist_ok=True)

grises = {}
for cara, nombre in ((c, FOTOS[c]) for c in elegidas):
    im = Image.open(raiz / "datos/raw/figshare/XVII" / nombre).convert("L")
    suave = np.asarray(im.filter(ImageFilter.GaussianBlur(1)), dtype=float)
    fondo = np.asarray(im.filter(ImageFilter.GaussianBlur(40)), dtype=float)
    grises[cara] = Image.fromarray(np.clip(128 + 1.3 * (suave - fondo), 0, 255).astype(np.uint8))

n = 0
for r in csv.DictReader((raiz / "analisis/renglones.csv").open()):
    if r["cara"] not in elegidas:
        continue
    im = grises[r["cara"]]
    k = im.width / 1500
    x0, y0, x1, y1 = (float(r[c]) * k for c in ("x_izq", "y_izq", "x_der", "y_der"))
    ang = math.atan2(y1 - y0, x1 - x0)
    c, s, arriba = math.cos(ang), math.sin(ang), ARRIBA * k
    ancho, alto = int(math.hypot(x1 - x0, y1 - y0)), int((ARRIBA + ABAJO) * k)
    # Punto (u, v) del recorte -> foto: gira alrededor del extremo izquierdo de la línea de base.
    tira = im.transform((ancho, alto), Image.AFFINE, (c, -s, x0 + s * arriba, s, c, y0 - c * arriba), Image.BICUBIC)
    tramos = []
    for a in range(0, ancho, TRAMO):
        b = min(a + TRAMO, ancho)
        lienzo = Image.new("RGB", (TRAMO * AMPLIA, alto * AMPLIA + REGLA), "white")
        lienzo.paste(tira.crop((a, 0, b, alto)).resize(((b - a) * AMPLIA, alto * AMPLIA), Image.BICUBIC), (0, 0))
        d = ImageDraw.Draw(lienzo)
        for x in range(a, b, 50):
            px = (x - a) * AMPLIA
            d.line([(px, alto * AMPLIA), (px, alto * AMPLIA + 10)], fill=ROJO, width=3)
            d.text((px + 5, alto * AMPLIA + 8), str(x), fill=ROJO, font=LETRA)
        tramos.append(lienzo)
    for i in range(0, len(tramos), 2):
        par = tramos[i:i + 2]
        hoja = Image.new("RGB", (par[0].width, sum(t.height for t in par)), "white")
        for j, t in enumerate(par):
            hoja.paste(t, (0, j * par[0].height))
        hoja.save(salida / f"{r['cara']}_r{int(r['renglon']):02d}_{i // 2 + 1}.png")
        n += 1
print(n, "imágenes en", salida.relative_to(raiz))
