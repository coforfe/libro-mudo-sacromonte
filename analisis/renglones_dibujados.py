"""Dibuja renglones de signos inventados sobre fotos de láminas lisas, para la prueba 22. No se ejecuta solo.

Cada signo se dibuja con los trazos que pide su código en el protocolo, con variación de tamaño, posición e inclinación. Los trazos se tratan como surcos
en el plomo, con luz de lado, y la foto pasa después por el mismo realce que las demás. El orden de los signos es al azar."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

LISAS = ("XVII 13b.jpg", "XVII 14a = IV (!) 1r.jpg")
TRAMO, AMPLIA, REGLA, ALTO, BASE, ORILLA = 700, 2, 34, 240, 138, 130
H, B = 74, 35      # altura de una vertical alta y de una barra


def cuerpo(c, r):
    """Trazos [(x, y), ...] con y hacia arriba desde la línea; ancho del signo; x de la vertical que baja a la cola."""
    j = lambda s=3: float(r.normal(0, s))      # noqa: E731
    h, b, a = H + j(6), B + j(3), 50 + j(5)
    if c == "LA":
        return [[(8, h), (8 + j(1), 0)]], 16, 8
    if c == "LD":
        return [[(6, h), (6, 0)], [(7, h), (30 + j(), h - 22 + j())]], 34, 6
    if c == "LK":
        return [[(6, h), (6, 0)], [(9, h - 4), (32 + j(), h - 28 + j())], [(8, h * .5), (36 + j(), 2)]], 40, 6
    if c == "LI":
        return [[(30, h), (30, 0)], [(29, h), (8 + j(), h - 28 + j(4))]], 36, 30
    if c == "D1":
        return [[(7, b), (7 + j(2), 0)]], 14, 7
    if c == "TE":
        x = a * .48 + j(2)
        return [[(0, b), (a, b + j(2))], [(x, b), (x, 0)]], a, x
    if c == "GR":
        x = a - 3
        return [[(0, b), (a, b + j(2))], [(x, b), (x, 0)]], a, x
    if c == "PI":
        return [[(0, b), (a, b + j(2))], [(6, b), (6 + j(2), 0)], [(a - 6, b), (a - 6 + j(2), 0)]], a, a - 6
    if c == "TR":
        return [[(0, b), (a, b + j(2))], [(4, b), (a / 2, 1)], [(a - 4, b), (a / 2, 1)]], a, a / 2
    if c == "CR":
        return [[(0, b - 4), (a, b - 4 + j(2))], [(a / 2, b + 13 + j()), (a / 2, 0)], [(a, b - 4), (a, b + 7)]], a + 2, a / 2
    if c == "PC":
        a += 24
        return [[(0, b), (a, b + j(2))], [(5, b), (5, 0)], [(a - 5, b), (a - 5, 0)], [(a / 2, b + 17 + j()), (a / 2, b - 12 * r.random() if r.random() < .5 else 0)]], a, a - 5
    if c == "UN":
        return [[(5, b), (5, 0)], [(5, b - 6), (a - 12, b - 6)], [(a - 12, b + 18 + j()), (a - 12, 0)]], a - 7, a - 12
    if c == "HD":
        return [[(6, h), (6, 0)], [(6, b), (a + 4, b + j(2))], [(a, b), (a, 0)]], a + 6, a
    if c == "HI":
        return [[(5, b), (5, 0)], [(5, b), (a - 2, b + j(2))], [(a - 2, h), (a - 2, 0)]], a + 4, a - 2
    if c == "DT" or c == "DK":
        t = [[(0, h), (72, h + j(2))], [(18, h), (18, 0)], [(48, h), (48, 0)]]
        return t + ([[(50, h * .5), (80 + j(), 2)]] if c == "DK" else []), 82 if c == "DK" else 72, 48
    if c == "CH":
        return [[(0, 0), (22 + j(2), b + 4)], [(22, b + 4), (44 + j(), 0)]], 46, 22
    if c == "CG":
        t = [[(0, 0), (34, h - 14)], [(34, h - 14), (72, 0)], [(16, 0), (30 + j(2), b * .9)], [(32, b * .9), (48 + j(2), 0)]]
        return t[:3 + (r.random() < .5)], 74, 34
    if c == "OK":
        return [[(0, 0), (40 + j(), h - 12)], [(40, h - 12), (62 + j(), h - 38 + j())], [(23, (h - 12) * .55), (48 + j(), 3)]], 64, 23
    if c == "RO":
        return [[(0, 0), (34, h - 16)], [(34, h - 16), (72, 0)], [(16, b * .8), (38, 0)], [(38, 0), (54, b * .8)]], 74, 36
    if c == "NN":
        return [[(0, 0), (26 + j(2), b + 9)], [(28, b + 9), (28, 0)]], 34, 28
    raise ValueError(c)


def cola(c, x, r):
    j = lambda s=3: float(r.normal(0, s))      # noqa: E731
    p = 30 + j(4)
    baja = [(x, 2), (x, -p)]
    return {"0": [], "S": [baja], "P": [baja, [(x, -p), (x + 34 + j(4), -p - 12 * r.random())]], "B": [baja, [(x - 24 + j(2), -p), (x + 25 + j(2), -p + j(2))]],
            "I": [[(x, 2), (x, -p - 6)], [(x - 28 + j(), -4), (x, -p - 6)]], "D": [baja, [(x + 1, -p), (x + 26 + j(), -2)]]}[c]


def surcos(trazos, forma, ancho, hondo, r):
    """Mapa de profundidad (1 = trazo limpio) de varios trazos, algo temblones y con hondura desigual."""
    z = np.zeros(forma, np.float32)
    for t, w, d in zip(trazos, ancho, hondo):
        for (xa, ya), (xb, yb) in zip(t, t[1:]):
            n = max(3, int(np.hypot(xb - xa, yb - ya) / 2))
            u = np.linspace(0, 1, n)
            comba = r.normal(0, 1.5) * np.sin(np.pi * u)
            g, largo = d * (1 + .25 * np.sin(np.pi * 2 * u * r.random() + 6 * r.random())), np.hypot(xb - xa, yb - ya) + 1e-6
            px, py = xa + (xb - xa) * u - (yb - ya) / largo * comba, ya + (yb - ya) * u + (xb - xa) / largo * comba
            x0, x1, y0, y1 = int(max(0, px.min() - 8)), int(min(forma[1], px.max() + 9)), int(max(0, py.min() - 8)), int(min(forma[0], py.max() + 9))
            if x1 <= x0 or y1 <= y0:
                continue
            yy, xx = np.mgrid[y0:y1, x0:x1]
            for a, b, h in zip(px, py, g):
                q = 1 - ((xx - a) ** 2 + (yy - b) ** 2) / w ** 2
                z[y0:y1, x0:x1] = np.maximum(z[y0:y1, x0:x1], h * np.sqrt(np.clip(q, 0, 1)))
    return z


def renglon(signos, desgaste, r):
    """signos: [(cuerpo, cola, arriba, abajo)]. Devuelve el mapa de surcos y la x central de cada cuerpo."""
    trazos, centros, x = [], [], 25 + 30 * r.random()
    for c, k, ar, ab in signos:
        t, w, xc = cuerpo(c, r)
        t = t + cola(k, xc, r)
        izq = min(p[0] for q in t for p in q)
        x += max(0, -izq * .6)
        # Mano poco firme: las puntas no caen justo donde debían
        trazos += [[(x + px + r.normal(0, 1.8), BASE - py + r.normal(0, 1.8)) for px, py in q] for q in t]
        alto = max(p[1] for q in t for p in q)
        bajo = min(p[1] for q in t for p in q)
        for n, y0, s in ((ar, alto + 14, 1), (ab, min(bajo, 0) - 16, -1)):
            for i in range(n):
                q = x + w / 2 + (i - (n - 1) / 2) * 20 + r.normal(0, 2) if n < 3 else x + w / 2 + (i % 2 * 2 - 1) * 10 * (i < 2)
                y = y0 + s * (14 if n > 2 and i > 1 else 0) + r.normal(0, 2)
                trazos.append([(q, BASE - y), (q + r.normal(0, 2), BASE - y + 7)])
        centros.append(int(x + w / 2))
        x += w + 5 + 11 * r.random()
    ancho = int(x + 40)
    forma = (ALTO, ancho)
    z = surcos(trazos, forma, r.uniform(3.2, 4.6, len(trazos)), r.uniform(.75, 1.15, len(trazos)), r)
    linea, a = [], 0
    while a < ancho:
        b = min(ancho, a + r.uniform(60, 260))
        linea.append([(a, BASE + r.normal(0, 1)), (b, BASE + r.normal(0, 1))])
        a = b + r.uniform(0, 14)
    z = np.maximum(z, surcos(linea, forma, [2.6] * len(linea), [.6] * len(linea), r))
    # El desgaste va por zonas: un campo suave que quita hondura
    campo = np.asarray(Image.fromarray(r.random((4, max(3, ancho // 90))).astype(np.float32)).resize((ancho, ALTO), Image.BICUBIC))
    return z * np.clip(1 - desgaste * (.35 + 1.3 * np.clip(campo, 0, 1)), .04, 1), centros


def foto(z, lisa, r, fuerza=190):
    """Sombrea los surcos con luz de lado, los suma a un trozo liso de foto y aplica el realce de recortar_renglones.py."""
    alto, ancho = z.shape
    L, W = lisa
    m = np.pad(z, ORILLA)
    ang = r.uniform(.15, 1.1) * (1 if r.random() < .5 else -1)
    gy, gx = np.gradient(m)
    y0, x0 = int(r.integers(int(.25 * L.shape[0]), int(.75 * L.shape[0]) - m.shape[0])), max(0, (W - m.shape[1]) // 2 + int(r.integers(-60, 60)))
    f = L[y0:y0 + m.shape[0], x0:x0 + m.shape[1]].astype(float)
    if f.shape[1] < m.shape[1]:
        f = np.pad(f, ((0, 0), (0, m.shape[1] - f.shape[1])), mode="reflect")
    f = np.clip(f + fuerza * (1.2 * (gx * np.cos(ang) + gy * np.sin(ang)) - .55 * m), 0, 255)
    im = Image.fromarray(f.astype(np.uint8))
    g = np.clip(128 + 1.3 * (np.asarray(im.filter(ImageFilter.GaussianBlur(1)), float) - np.asarray(im.filter(ImageFilter.GaussianBlur(40)), float)), 0, 255)
    return Image.fromarray(g.astype(np.uint8)).crop((ORILLA, ORILLA, ORILLA + ancho, ORILLA + alto))


def hojas(tira):
    """Como recortar_renglones.py: tramos con regla, dos por imagen."""
    letra, rojo, (ancho, alto), tramos = ImageFont.load_default(18), (220, 0, 0), tira.size, []
    for a in range(0, ancho, TRAMO):
        b = min(a + TRAMO, ancho)
        im = Image.new("RGB", (TRAMO * AMPLIA, alto * AMPLIA + REGLA), "white")
        im.paste(tira.crop((a, 0, b, alto)).resize(((b - a) * AMPLIA, alto * AMPLIA), Image.BICUBIC), (0, 0))
        d = ImageDraw.Draw(im)
        for x in range(a, b, 50):
            d.line([((x - a) * AMPLIA, alto * AMPLIA), ((x - a) * AMPLIA, alto * AMPLIA + 10)], fill=rojo, width=3)
            d.text(((x - a) * AMPLIA + 5, alto * AMPLIA + 8), str(x), fill=rojo, font=letra)
        tramos.append(im)
    out = []
    for i in range(0, len(tramos), 2):
        par = tramos[i:i + 2]
        h = Image.new("RGB", (par[0].width, sum(t.height for t in par)), "white")
        for j, t in enumerate(par):
            h.paste(t, (0, j * par[0].height))
        out.append(h)
    return out
