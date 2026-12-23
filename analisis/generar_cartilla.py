"""Dibuja la cartilla de signos: un ejemplo real de cada cuerpo y cada cola del protocolo de transcripción.

Uso: python3 -I analisis/generar_cartilla.py . [_v2]      (después de recortar_renglones.py)
Lee analisis/cartilla.csv (o cartilla_v2.csv) y los recortes de datos/derivados/renglones/. Escribe figuras/cartilla_signos.png (o _v2).
"""
import csv
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

raiz = Path(sys.argv[1])
version = sys.argv[2] if len(sys.argv) > 2 else ""
TRAMO, AMPLIA, REGLA = 700, 2, 34        # los de recortar_renglones.py
CELDA, ALTO, COLUMNAS = 270, 300, 6
filas = list(csv.DictReader((raiz / f"analisis/cartilla{version}.csv").open(encoding="utf-8")))
letra, chica = ImageFont.load_default(30), ImageFont.load_default(17)
hoja = Image.new("RGB", (CELDA * COLUMNAS, ALTO * -(-len(filas) // COLUMNAS)), "white")
d = ImageDraw.Draw(hoja)
for i, r in enumerate(filas):
    x0, x1 = int(r["x0"]), int(r["x1"])
    tramo = x0 // TRAMO
    if x1 > (tramo + 1) * TRAMO:
        sys.exit(f"{r['codigo']}: el ejemplo cruza dos tramos")
    im = Image.open(raiz / f"datos/derivados/renglones/{r['cara']}_r{int(r['renglon']):02d}_{tramo // 2 + 1}.png")
    alto = im.height // 2
    y = (tramo % 2) * alto
    a = x0 - tramo * TRAMO
    im = im.crop((a * AMPLIA, y, (a + x1 - x0) * AMPLIA, y + alto - REGLA))
    im.thumbnail((CELDA - 16, ALTO - 60))
    x, y = (i % COLUMNAS) * CELDA, (i // COLUMNAS) * ALTO
    hoja.paste(im, (x + (CELDA - im.width) // 2, y + 46))
    d.text((x + 10, y + 8), ("cola " if r["tipo"] == "cola" else "") + r["codigo"], fill=(180, 0, 0), font=letra)
    d.text((x + CELDA - 110, y + 18), f"{r['cara']} r{r['renglon']}", fill=(90, 90, 90), font=chica)
    d.rectangle((x, y, x + CELDA - 1, y + ALTO - 1), outline=(200, 200, 200))
hoja.save(raiz / f"figuras/cartilla_signos{version}.png", optimize=True)
print(len(filas), f"ejemplos en figuras/cartilla_signos{version}.png")
