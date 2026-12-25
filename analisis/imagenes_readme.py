"""Imágenes para los README: una por tanda de pruebas y las del resumen ejecutivo, con lo que se mide marcado sobre la lámina.

Uso: python3 -I analisis/imagenes_readme.py .      → docs/img/pruebas/*.jpg y docs/img/resumen/*.jpg

Usa solo las fotos ya guardadas en datos/raw/figshare (Wiegers y Van Koningsveld, Brill, CC BY 4.0) y no descarga nada. Las marcas no se ponen a mano: salen de las posiciones que anotaron las dos
lecturas, y los ejemplos se eligen por ser claros. Casi no llevan texto (solo el nombre de la cara o de la lámina), para que sirvan en los dos idiomas. No es una prueba: no mide nada nuevo.
"""
import csv
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_ajuste_espacio as aju  # noqa: E402
import prueba_laminas as lam  # noqa: E402
import prueba_lectura_borde as bor  # noqa: E402
import textos_renglones as tr  # noqa: E402

FOTOS, RES, IMG = ROOT / "datos/raw/figshare/XVII", ROOT / "resultados", ROOT / "docs/img"
AZUL, NARANJA, ANCHO = (30, 120, 235), (235, 120, 20), 1200
ARRIBA, ABAJO = 58, 42      # alto de la caja sobre y bajo la línea grabada, en píxeles de la foto a 1.500 de ancho
_F = {}


def letra(n):
    return ImageFont.load_default(n)


class Cara:
    """Una cara: foto con la luz igualada, líneas de base y signos de cada renglón con su posición."""

    def __init__(self, c):
        im = Image.open(FOTOS / aju.FOTOS[c]).convert("L")
        self.k = im.width / 1500
        a = np.asarray(im.filter(ImageFilter.GaussianBlur(0.8)), float)
        f = np.asarray(im.filter(ImageFilter.GaussianBlur(60)), float)
        self.im = Image.fromarray(np.clip(np.where(f > 45, 150 + 1.15 * (a - f), a), 0, 255).astype(np.uint8)).convert("RGB")
        self.borde = (a < 25) | (f > 175) | (f < 60)      # fuera de la lámina, o el canto, que brilla
        ys, xs = np.where(f > 60)
        self.caja = (max(0, xs.min() - 30), max(0, ys.min() - 30), min(im.width, xs.max() + 30), min(im.height, ys.max() + 30))
        self.lin = {int(r["renglon"]): [float(r[q]) * self.k for q in ("x_izq", "y_izq", "x_der", "y_der")] for r in csv.DictReader((ROOT / "analisis/renglones.csv").open()) if r["cara"] == c}
        self.ps = bor.lecturas(c)
        self.x = {r: [float(np.mean([q["x"] for q in p if q])) for p in ps] for r, ps in self.ps.items()}

    def forma(self, r, i):
        a, b = self.ps[r][i]
        return bor.forma(a) if a and b and bor.forma(a) == bor.forma(b) else None

    def lados(self, r, i, j):
        """Desde y hasta dónde llegan los signos i a j (incluidos), medido sobre la línea."""
        x = self.x[r]
        paso = float(np.median(np.diff(x)))
        a = (x[i - 1] + x[i]) / 2 if i and x[i] - x[i - 1] < 1.6 * paso else x[i] - paso / 2
        b = (x[j] + x[j + 1]) / 2 if j + 1 < len(x) and x[j + 1] - x[j] < 1.6 * paso else x[j] + paso / 2
        return a, b

    def punto(self, r, u, v):
        x0, y0, x1, y1 = self.lin[r]
        t = math.atan2(y1 - y0, x1 - x0)
        return x0 + u * math.cos(t) - v * math.sin(t), y0 + u * math.sin(t) + v * math.cos(t)

    def marcar(self, im, r, i, j, color=AZUL, grueso=7, arriba=ARRIBA, abajo=ABAJO, holgura=3):
        a, b = self.lados(r, i, j)
        a, b = a - holgura * self.k, b + holgura * self.k
        p = [self.punto(r, u, v * self.k) for u, v in ((a, -arriba), (b, -arriba), (b, abajo), (a, abajo))]
        ImageDraw.Draw(im).line([*p, p[0], p[1]], fill=color, width=grueso, joint="curve")

    def tira(self, r, u0, u1, arriba=ARRIBA + 6, abajo=ABAJO + 6, im=None):
        """Trozo de un renglón, enderezado."""
        x0, y0, x1, y1 = self.lin[r]
        t, h = math.atan2(y1 - y0, x1 - x0), arriba * self.k
        c, s = math.cos(t), math.sin(t)
        return (im or self.im).transform((int(u1 - u0), int((arriba + abajo) * self.k)), Image.AFFINE, (c, -s, x0 + u0 * c + s * h, s, c, y0 + u0 * s - c * h), Image.BICUBIC)


def cara(c):
    if c not in _F:
        _F[c] = Cara(c)
    return _F[c]


def buscar(g):
    """[(cara, renglón, primer signo)] donde sale una secuencia de formas (cuerpo, cola)."""
    out = []
    for c in tr.ORDEN:
        for r, ps in cara(c).ps.items():
            f = [cara(c).forma(r, i) for i in range(len(ps))]
            out += [(c, r, i) for i in range(len(f) - len(g) + 1) if f[i:i + len(g)] == list(g)]
    return out


def F(t):
    return [tuple(s.split(".")) for s in t.split()]


def rotulo(im, t, donde=(14, 10), n=44):
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = d.textbbox(donde, t, font=letra(n))
    d.rounded_rectangle([x0 - 10, y0 - 8, x1 + 10, y1 + 8], radius=8, fill=(20, 24, 28))
    d.text(donde, t, fill="white", font=letra(n))
    return im


def pila(ims, hueco=10, ancho=ANCHO):
    ims = [i.resize((ancho, round(i.height * ancho / i.width)), Image.LANCZOS) for i in ims]
    W, y = Image.new("RGB", (ancho, sum(i.height for i in ims) + hueco * (len(ims) - 1)), "white"), 0
    for i in ims:
        W.paste(i, (0, y))
        y += i.height + hueco
    return W


def rejilla(ims, columnas, hueco=10, fondo="white"):
    a, h = max(i.width for i in ims), max(i.height for i in ims)
    filas = -(-len(ims) // columnas)
    W = Image.new("RGB", (columnas * a + hueco * (columnas - 1), filas * h + hueco * (filas - 1)), fondo)
    for n, i in enumerate(ims):
        W.paste(i, ((n % columnas) * (a + hueco) + (a - i.width) // 2, (n // columnas) * (h + hueco) + (h - i.height) // 2))
    return W


def guardar(nombre, im):
    p = IMG / f"{nombre}.jpg"
    p.parent.mkdir(parents=True, exist_ok=True)
    if im.width != ANCHO:
        im = im.resize((ANCHO, round(im.height * ANCHO / im.width)), Image.LANCZOS)
    im.convert("RGB").save(p, quality=82, optimize=True, progressive=True)
    print(nombre, im.size, f"{p.stat().st_size // 1024} KB")


def pagina(c, marcas=(), caja=None):
    """Cara entera o recortada (en partes de la foto) con marcas (renglón, primero, último[, color])."""
    f = cara(c)
    im = f.im.copy()
    for m in marcas:
        f.marcar(im, *m[:3], color=m[3] if len(m) > 3 else AZUL)
    w, h = im.size
    return im.crop([int(v * t) for v, t in zip(caja, (w, h, w, h))] if caja else f.caja)


def renglon_con(c, r, i, n, margen=4, color=AZUL, ancho=1500):
    """Tira con la secuencia centrada y recuadrada."""
    f = cara(c)
    im = f.im.copy()
    f.marcar(im, r, i, i + n - 1, color)
    a, b = f.lados(r, i, i + n - 1)
    m = (a + b) / 2
    return rotulo(f.tira(r, m - ancho / 2, m + ancho / 2, im=im), c)


def signo(c, r, i, lado=190, arriba=62, abajo=46):
    """Un signo suelto, centrado."""
    f = cara(c)
    x = f.x[r][i]
    m = lado * f.k / 2
    t = f.tira(r, x - m * 0.42, x + m * 0.42, arriba, abajo)
    t = ImageOps.autocontrast(t.convert("L"), cutoff=(1.5, 8)).convert("RGB")
    d, w = ImageDraw.Draw(t), t.width
    d.polygon([(w / 2 - 13, t.height), (w / 2 + 13, t.height), (w / 2, t.height - 20)], fill=AZUL)      # señala cuál es, entre sus vecinos
    return t.resize((round(200 * t.width / t.height), 200), Image.LANCZOS)


def claros(forma, n=1, caras=tr.ORDEN):
    """Los ejemplos más claros de una forma: sin duda en ninguna lectura, con sitio a los lados y en caras poco gastadas."""
    out = []
    for c in caras:
        f = cara(c)
        for r, ps in f.ps.items():
            paso = float(np.median(np.diff(f.x[r])))
            for i in range(1, len(ps) - 1):
                if f.forma(r, i) == forma and ps[i][0]["duda"] == ps[i][1]["duda"] == 0:
                    s = min(f.x[r][i] - f.x[r][i - 1], f.x[r][i + 1] - f.x[r][i]) / paso
                    u, v = (int(q) for q in f.punto(r, f.x[r][i], 0))
                    m = int(75 * f.k)
                    if f.borde[max(0, v - m):v + m, max(0, u - m):u + m].mean() > 0.002:
                        continue
                    t = np.asarray(f.tira(r, f.x[r][i] - 14 * f.k, f.x[r][i] + 14 * f.k, 50, 35).convert("L"), float)
                    out.append((-min(s, 1.4) - 1.5 * t.std() / 40, c, r, i))
    return [q[1:] for q in sorted(out)[:n]]


def tandas():
    # Viabilidad: los tres tipos de cara
    v = [Image.open(FOTOS / n).convert("RGB") for n in ("XVII 5a = 5r.jpg", "XVII 1a = 10r.jpg", "XVII 0a = 1r.jpg")]
    guardar("pruebas/000_tres_caras", rejilla([i.resize((round(i.width * 900 / i.height), 900), Image.LANCZOS) for i in v], 3))
    # 2 a 6: la misma pareja de signos en caras distintas
    P = buscar(F("LA.P TR.0"))
    guardar("pruebas/002_006_parejas", pila([renglon_con(c, r, i, 2) for c, r, i in [next(q for q in P if q[0] == c) for c in ("3b", "4a", "5a", "5b")]]))
    # 7 a 11: la misma secuencia de tres signos, que vuelve en caras nuevas
    P = buscar(F("LI.0 LA.P TR.0"))
    guardar("pruebas/007_011_secuencias", pila([renglon_con(c, r, i, 3) for c, r, i in [next(q for q in P if q[0] == c) for c in ("3b", "4a", "5a", "4b")]]))
    # 12 a 16: signos con el mismo cuerpo y distinta cola
    filas = [rejilla([signo(*q) for f in F(t) for q in claros(f, 4)], 8, 6) for t in ("D1.0 D1.I", "PI.0 PI.I", "LI.0 LI.I")]
    guardar("pruebas/012_016_colas", pila(filas))
    # 17 a 21: las once caras transcritas
    guardar("pruebas/017_021_once_caras", rejilla([rotulo(cara(c).im.crop(cara(c).caja).resize((480, 470), Image.LANCZOS), c, (12, 8), 34) for c in tr.ORDEN], 4))
    # 22 a 26: los puntos, sobre unos signos sí y otros no
    f = cara("3b")
    m = [(r, i, i) for r in (4, 5, 6, 7) for i, (a, b) in enumerate(f.ps[r]) if a and b and a["arriba"] and b["arriba"]]
    guardar("pruebas/022_026_puntos", pagina("3b", m, (0.08, 0.30, 0.95, 0.68)))
    # 27 a 31: renglones dibujados, de solución conocida, con poco y mucho desgaste (sin la regla roja de abajo)
    g = {int(r["renglon"]): float(r["desgaste"]) for r in csv.DictReader((RES / "prueba_protocolo_renglones.csv").open())}
    ims = []
    for v in (min(g.values()), max(g.values())):
        i = Image.open(ROOT / f"datos/derivados/renglones_z2/z2_r{min(r for r in g if g[r] == v):02d}_1.png").convert("RGB")
        ims.append(i.crop((0, 0, i.width, round(i.height * 0.455))))
    guardar("pruebas/027_031_renglones_dibujados", pila(ims))
    # 32 a 36: lo que se repite, igual y cerca
    P = buscar(F("LA.P TR.0 TE.B LA.P PI.0"))
    guardar("pruebas/032_036_igual_y_cerca", pagina("3b", [(r, i, i + 4) for c, r, i in P if c == "3b"], (0.04, 0.40, 0.98, 0.76)))
    # 37 a 41: 3b, la cara distinta, junto a 8a
    guardar("pruebas/037_041_3b_y_8a", rejilla([rotulo(cara(c).im.crop(cara(c).caja).resize((900, 880), Image.LANCZOS), c, (20, 14), 50) for c in ("3b", "8a")], 2))
    # 42 a 46: el final de cada renglón y el principio del siguiente
    f = cara("5a")
    m = [(r, len(p) - 3, len(p) - 1) for r, p in f.ps.items() if 2 <= r <= 7] + [(r, 0, 2, NARANJA) for r in f.ps if 3 <= r <= 8]
    guardar("pruebas/042_046_uniones", pagina("5a", m, (0.0, 0.14, 1.0, 0.86)))
    # 47 a 51: el último signo de cada renglón por la derecha
    f = cara("4b")
    guardar("pruebas/047_051_borde_derecho", pagina("4b", [(r, len(p) - 1, len(p) - 1) for r, p in f.ps.items()]))
    # 52 a 56: el hueco entre el borde de la lámina y el primer y último signo
    f = cara("6a")
    im, d = f.im.copy(), None
    d = ImageDraw.Draw(im)
    foto = np.asarray(Image.open(FOTOS / aju.FOTOS["6a"]).convert("L"))
    for r, x in f.x.items():
        y = int(f.punto(r, x[0], 0)[1])
        dentro = np.where(foto[min(y, foto.shape[0] - 1)] > 60)[0]
        for a, b, col in ((dentro[0], f.punto(r, x[0], 0)[0] - 15 * f.k, AZUL), (f.punto(r, x[-1], 0)[0] + 15 * f.k, dentro[-1], NARANJA)):
            if b > a:
                d.line([(a, y), (b, y)], fill=col, width=16)
    guardar("pruebas/052_056_huecos", im.crop(f.caja))
    # 57 a 61: dónde no coinciden las dos lecturas
    f = cara("7b")
    guardar("pruebas/057_061_no_coinciden", pagina("7b", [(r, i, i, NARANJA) for r, p in f.ps.items() for i in range(len(p)) if f.forma(r, i) is None]))
    # 62 a 66: el mismo trozo en lugares distintos del renglón
    P = [q for q in buscar(F("D1.I LA.P PI.0 PI.0")) if q[0] in ("4a", "4b", "3b", "5a")]
    enteros = []
    for c, r, i in P[:5]:
        f = cara(c)
        im = f.im.copy()
        f.marcar(im, r, i, i + 3, grueso=10)
        largo = f.x[r][-1] + 60
        enteros.append(rotulo(f.tira(r, f.x[r][0] - 60, max(largo, f.x[r][0] - 60 + 2300), im=im), c, (10, 6), 60))
    guardar("pruebas/062_066_distinto_lugar", pila(enteros))
    # 67 a 71: signos que los lectores confunden
    filas = [rejilla([signo(*q) for f in F(t) for q in claros(f, 8 // len(t.split()))][:8], 8, 6) for t in ("RO.0 OK.0", "GR.0 HD.0", "PI.0 PC.0")]
    guardar("pruebas/067_071_parecidos", pila(filas))
    # 72 a 76: el mismo trozo, con las mismas colas
    P = buscar(F("D1.I LA.P PI.0 PI.0 D1.I"))
    guardar("pruebas/072_076_mismas_colas", pila([renglon_con(c, r, i, 5, ancho=1100) for c, r, i in P[:4]]))
    # 77 a 81: el mismo signo en cada lámina
    filas = []
    for t in F("LA.P D1.I PI.0"):
        filas.append(rejilla([rotulo(signo(*claros(t, 1, [c for c in tr.ORDEN if c[0] == l])[0]), l, (8, 4), 28) for l in "345678"], 6, 6))
    guardar("pruebas/077_081_dibujo_por_lamina", pila(filas))
    # 82 a 86: las formas que no explican los errores de lectura
    filas = list(csv.DictReader((RES / "prueba_cuantos_signos_formas.csv").open(encoding="utf-8")))
    ims = []
    for q in sorted(filas, key=lambda q: -int(q["veces"])):
        e = claros((q["cuerpo"], q["cola"])) or [(c, r, i) for c, r, i in buscar([(q["cuerpo"], q["cola"])])[:1]]
        ims.append(signo(*e[0]))
    guardar("pruebas/082_086_signos", rejilla(ims, 9, 8))
    print(len(ims), "formas")
    # 87 a 91: dos trozos de seis signos que faltan en una o dos láminas y vuelven
    ims = []
    for t, col in (("PI.I GR.0 D1.I PI.0 D1.I D1.0", AZUL), ("LA.P NN.D D1.0 PI.0 LA.P D1.I", NARANJA)):
        ims += [renglon_con(c, r, i, 6, color=col, ancho=1300) for c, r, i in buscar(F(t))]
    guardar("pruebas/087_091_vuelven", pila(ims))
    # 92 a 96: la escritura muda, un lado del sello del libro 18 y la letra legible de la portada del Libro Mudo
    import prueba_letra_legible as leg
    gris = {c: leg.realce(Image.open(FOTOS / f).convert("L")) for c, f in (("6b", aju.FOTOS["6b"]), ("1a", leg.PORTADA))}
    ims = [rotulo(leg.recorte(gris["6b"], *leg.lineas()["6b", 5]).convert("RGB"), "6b", n=56)]
    ims += [rotulo(leg.recorte(gris["1a"], *leg.PUNTAS[a], *leg.PUNTAS[b]).convert("RGB"), "1a", n=56) for a, b in (leg.LADOS[0],)]
    import prueba_otros_libros as otros
    sello = leg.realce(Image.open(otros.FOTO_18).convert("L"))
    ims[1:1] = [rotulo(leg.recorte(sello, *otros.PUNTAS[a], *otros.PUNTAS[b]).convert("RGB"), "18", n=56) for a, b in (leg.LADOS[0], leg.LADOS[4])]
    guardar("pruebas/092_096_dos_escrituras", pila(ims))


def resumen():
    # 1. Trozos que se repiten: el mismo, en cuatro caras
    P, vistas = buscar(F("D1.I LA.P PI.0 PI.0 D1.I")), {}
    for q in P:
        vistas.setdefault(q[0], q)
    print("trozo del resumen:", P)
    guardar("resumen/1_trozo_repetido", pila([renglon_con(*q, 5, ancho=1300) for q in vistas.values()]))
    # 2. La cola: tres cuerpos, cada uno sin cola y con ella (de los cuatro ejemplos más claros, el que tiene menos vecinos encima)
    guardar("resumen/2_cola", rejilla([signo(*claros(F(t)[0], 4)[n]) for t, n in (("D1.0", 1), ("D1.I", 2), ("PI.0", 0), ("PI.I", 1), ("LI.0", 2), ("LI.I", 3))], 6, 8))
    # 3. Cuánto se parecen las láminas dos a dos: más oscuro, más trozos en común
    _, M, _ = lam.laminas(dict(zip(tr.ORDEN, tr.libro())))
    v = M[np.triu_indices(6, 1)]
    lado, W = 96, Image.new("RGB", (ANCHO, 6 * 96 + 100), "white")
    d, x0 = ImageDraw.Draw(W), (ANCHO - 6 * lado) // 2
    for i in range(6):
        for q in ((x0 + i * lado + 36, 24), (x0 - 50, 90 + i * lado + 22)):
            d.text(q, "345678"[i], fill=(40, 40, 40), font=letra(46))
        for j in range(6):
            t = (M[i, j] - v.min()) / (v.max() - v.min())
            col = (228, 228, 228) if i == j else tuple(int(255 + (b - 255) * (0.06 + 0.94 * t)) for b in (18, 74, 150))
            d.rectangle([x0 + j * lado + 3, 90 + i * lado + 3, x0 + (j + 1) * lado - 3, 90 + (i + 1) * lado - 3], fill=col)
    guardar("resumen/3_laminas", W)
    # 4. El pasaje del libro 16 que dice tener 22 letras: acaba un renglón por la izquierda (arriba) y empieza el siguiente por la derecha (abajo)
    import prueba_letra_legible as leg
    import prueba_otros_libros as otros
    g = leg.realce(Image.open(otros.FOTO_16).convert("L"))
    a, b = (otros.tira_16(g, otros.RAYAS[t], x0, x1).convert("RGB") for t, x0, x1 in (("línea 1", 195, 675), ("línea 2", 1120, 1300)))
    W = Image.new("RGB", (a.width, a.height * 2 + 12), "white")
    W.paste(a, (0, 0))
    W.paste(b, (a.width - b.width, a.height + 12))
    guardar("resumen/4_veintidos", W)


if __name__ == "__main__":
    tandas()
    resumen()
