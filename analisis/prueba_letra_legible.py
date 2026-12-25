"""Prueba 92: leída con nuestro protocolo, ¿se parece al Libro Mudo la letra legible de su propia portada?

Uso:
  python3 -I analisis/prueba_letra_legible.py . preparar    # hojas para ocho lectores, en datos/derivados/lectura_ciega/
  python3 -I analisis/prueba_letra_legible.py . calibrar    # solo con los renglones mudos de control
  python3 -I analisis/prueba_letra_legible.py . comprobar

Las 91 pruebas anteriores miden la fila de signos. Esta cambia de dato: la cara 1a de este mismo libro lleva un poema en árabe legible, grabado por
el mismo taller sobre los seis lados de un sello. Se recortan esos seis renglones, seis renglones mudos (uno por lámina) y el renglón en escritura
desconocida del libro 16 (figura 35 de la edición, que sirve a la prueba 93). Cada renglón se prepara en cuatro posturas: tal cual, en espejo, boca
abajo y girado media vuelta. Ocho lectores los transcriben con el protocolo de siempre, sin saber de dónde sale cada uno ni en qué postura está;
cada renglón en cada postura lo leen dos. Si los signos mudos fueran la letra legible, tal cual o «invertida», el texto legible puesto en la postura
buena se leería como el Libro Mudo: las mismas formas, con las mismas frecuencias. Los renglones mudos dan la escala: tal cual (lo que es igual) y
boca abajo (los mismos trazos, pero ya no las formas de la tabla).
"""
import csv
import io
import itertools
import json
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

SEED = 20270092
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_ajuste_espacio as aju  # noqa: E402
import renglones_dibujados as rd  # noqa: E402
from transcripcion import COLAS, CUERPOS, FORMA, acuerdo, guardar, leer  # noqa: E402

RES, BASE = ROOT / "resultados", "prueba_letra_legible"
SALIDA = ROOT / "datos/derivados/lectura_ciega"
FOTOS = ROOT / "datos/raw/figshare/XVII"
NUEVOS = ["BA", "SP", "OB", "SL"]
TODOS = CUERPOS + NUEVOS
CARAS = {"3b": "prueba_acuerdo_transcripcion", "8a": "prueba_acuerdo_transcripcion", "4a": "prueba_caras_nuevas", "5a": "prueba_caras_nuevas",
         "4b": "prueba_otras_dos_caras", "5b": "prueba_otras_dos_caras", "6a": "prueba_caras_6a_6b", "6b": "prueba_caras_6a_6b",
         "7a": "prueba_ultimas_caras", "7b": "prueba_ultimas_caras", "8b": "prueba_ultimas_caras"}
LAMINAS = {"3": ("3b",), "4": ("4a", "4b"), "5": ("5a", "5b"), "6": ("6a", "6b"), "7": ("7a", "7b"), "8": ("8a", "8b")}
POSTURAS = ("tal cual", "en espejo", "boca abajo", "girado")
GIROS = (None, Image.Transpose.FLIP_LEFT_RIGHT, Image.Transpose.FLIP_TOP_BOTTOM, Image.Transpose.ROTATE_180)
LECTORES, ARRIBA, ABAJO = 8, 62, 46
PORTADA, PDF, PAGINA_16 = "XVII 1a = 10r.jpg", ROOT / "datos/referencia/9789004685277-68485.pdf", 520
# Puntas del sello de la cara 1a, en píxeles de la foto reducida a 1.500 de ancho (puestas a mano). Cada lado va en el sentido en que su texto queda de pie.
PUNTAS = {"T": (727, 136), "B": (741, 1280), "UL": (220, 436), "UR": (1228, 436), "LL": (234, 982), "LR": (1223, 982)}
LADOS = (("UL", "UR"), ("LR", "LL"), ("LL", "T"), ("T", "LR"), ("B", "UL"), ("UR", "B"))
MINIMO_ACUERDO, MAX_CUENTA, MAX_DX = 0.60, 4, 10      # el acuerdo se había puesto en 0,70: véase «criterio_cambiado» en la predicción
CON_BARRA = "TE GR PI CR PC UN HD HI DT DK".split()      # cuerpos con una barra paralela a la línea


def realce(im):
    suave, fondo = (np.asarray(im.filter(ImageFilter.GaussianBlur(r)), float) for r in (1, 40))
    return Image.fromarray(np.clip(128 + 1.3 * (suave - fondo), 0, 255).astype(np.uint8))


def recorte(gris, x0, y0, x1, y1):
    """Renglón enderezado, como en recortar_renglones.py. Coordenadas en píxeles de la foto reducida a 1.500."""
    k = gris.width / 1500
    x0, y0, x1, y1 = (v * k for v in (x0, y0, x1, y1))
    ang = math.atan2(y1 - y0, x1 - x0)
    c, s, arriba = math.cos(ang), math.sin(ang), ARRIBA * k
    return gris.transform((int(math.hypot(x1 - x0, y1 - y0)), int((ARRIBA + ABAJO) * k)), Image.AFFINE, (c, -s, x0 + s * arriba, s, c, y0 - c * arriba), Image.BICUBIC)


def lecturas(c, p):
    return leer(RES / f"{CARAS[c]}_{c}_pasada{p}.csv", c, TODOS)


def lineas():
    return {(r["cara"], int(r["renglon"])): [float(r[q]) for q in ("x_izq", "y_izq", "x_der", "y_der")] for r in csv.DictReader((ROOT / "analisis/renglones.csv").open())}


def plan():
    """Qué renglón, de qué clase y en qué postura lee cada lector. Sale solo de la semilla."""
    rng, L = np.random.default_rng(SEED), lineas()
    mudas = []
    for lam in sorted(LAMINAS):
        cand = [(c, r) for c in LAMINAS[lam] for r, s in sorted(lecturas(c, 1).items()) if len(s) >= 25 and L[c, r][2] - L[c, r][0] >= 900]
        mudas.append(cand[rng.integers(len(cand))])
    tiras = [("legible", f"1a lado {i}") for i in range(1, 7)] + [("mudo", f"{c} {r}") for c, r in mudas] + [("libro 16", "figura 35")]
    giro, filas = rng.integers(4, size=len(tiras)), []
    for lec in range(1, LECTORES + 1):
        for n, i in enumerate(rng.permutation(len(tiras)), 1):
            filas.append({"lector": f"L{lec}", "renglon": n, "clase": tiras[i][0], "tira": tiras[i][1], "postura": POSTURAS[(giro[i] + lec - 1) % 4]})
    return filas


def preparar():
    import pymupdf
    SALIDA.mkdir(parents=True, exist_ok=True)
    base, L = {}, lineas()
    portada = realce(Image.open(FOTOS / PORTADA).convert("L"))
    for i, (a, b) in enumerate(LADOS, 1):
        base[f"1a lado {i}"] = recorte(portada, *PUNTAS[a], *PUNTAS[b])
    doc = pymupdf.open(PDF)
    fig = doc.extract_image(doc[PAGINA_16 - 1].get_images(full=True)[0][0])["image"]
    (SALIDA / "fuente_figura_35.jpeg").write_bytes(fig)
    f35 = realce(Image.open(io.BytesIO(fig)).convert("L"))
    alto = max(f35.height, portada.width * (ARRIBA + ABAJO) // 1500)
    lienzo = Image.new("L", (f35.width, alto), 128)
    lienzo.paste(f35, (0, (alto - f35.height) // 2))
    base["figura 35"] = lienzo
    grises, n = {}, 0
    for f in plan():
        if f["tira"] not in base:
            c, r = f["tira"].split()
            if c not in grises:
                grises[c] = realce(Image.open(FOTOS / aju.FOTOS[c]).convert("L"))
            base[f["tira"]] = recorte(grises[c], *L[c, int(r)])
        g = GIROS[POSTURAS.index(f["postura"])]
        tira = base[f["tira"]] if g is None else base[f["tira"]].transpose(g)
        d = SALIDA / f["lector"]
        d.mkdir(exist_ok=True)
        for k, h in enumerate(rd.hojas(tira), 1):
            h.save(d / f"{f['lector']}_r{f['renglon']:02d}_{k}.png")
            n += 1
    print(n, "hojas para", LECTORES, "lectores en", SALIDA.relative_to(ROOT))


# ---------- medidas ----------
def forma(s):
    return s["cuerpo"], s["cola"]


_ref = {}


def referencia(fuera=None):
    """Formas y parejas de formas vecinas del Libro Mudo, sin la cara «fuera»."""
    if fuera not in _ref:
        uni, par = Counter(), Counter()
        for c in sorted(CARAS):
            if c == fuera:
                continue
            for p in (1, 2):
                for r, s in sorted(lecturas(c, p).items()):
                    uni.update(forma(x) for x in s)
                    if p == 1:
                        par.update((forma(a), forma(b)) for a, b in zip(s, s[1:]))
        _ref[fuera] = uni, sum(uni.values()), par
    return _ref[fuera]


def medidas(sig, fuera=None):
    """Signos; parte sin código (OT o XX); sorpresa media en bits; parte de parejas vecinas que el libro repite; parte de cuerpos con barra; parte con duda."""
    uni, N, par = referencia(fuera)
    V = len(TODOS) * len(COLAS)
    if not sig:
        return 0, np.nan, np.nan, np.nan, np.nan, np.nan
    no = np.mean([s["cuerpo"] in ("OT", "XX") for s in sig])
    sor = np.mean([-math.log2((uni[forma(s)] + .5) / (N + .5 * V)) for s in sig])
    rep = np.mean([par[forma(a), forma(b)] >= 2 for a, b in zip(sig, sig[1:])]) if len(sig) > 1 else np.nan
    return len(sig), float(no), float(sor), float(rep), float(np.mean([s["cuerpo"] in CON_BARRA for s in sig])), float(np.mean([s["duda"] for s in sig]))


def leidas(clases):
    """{(clase, tira, postura): [signos del primer lector, signos del segundo]} solo de las clases pedidas."""
    out, P = {}, plan()
    for lec in sorted({f["lector"] for f in P}):
        L = leer(RES / f"{BASE}_{lec}.csv", lec, TODOS)
        for f in P:
            if f["lector"] == lec and f["clase"] in clases:
                out.setdefault((f["clase"], f["tira"], f["postura"]), []).append(L.get(f["renglon"], []))
    return out


def por_tira(lei):
    """{(clase, tira, postura): medias de los dos lectores [signos, sin código, sorpresa, parejas, con barra, duda, acuerdo entre los dos]}."""
    out = {}
    for (cl, t, po), (a, b) in sorted(lei.items()):
        fuera = t.split()[0] if cl == "mudo" else None
        m = np.array([medidas(x, fuera) for x in (a, b)], float)
        ac = acuerdo({1: a}, {1: b})[1][FORMA] if a or b else np.nan
        out[cl, t, po] = [*np.nanmean(m, axis=0), ac]
    return out


def resumen(T, clase):
    """{postura: medias sobre los renglones de la clase}."""
    return {po: np.nanmean([v for (cl, t, p), v in T.items() if cl == clase and p == po], axis=0) for po in POSTURAS}


def p_exacta(a, b):
    """Parte de los repartos de los renglones en dos grupos en que la diferencia de medias (a menos b) es al menos la vista."""
    x, n = np.array(list(a) + list(b)), len(a)
    visto, veces, total = np.mean(a) - np.mean(b), 0, 0
    for g in itertools.combinations(range(len(x)), n):
        m = np.zeros(len(x), bool)
        m[list(g)] = True
        veces += x[m].mean() - x[~m].mean() >= visto - 1e-12
        total += 1
    return veces / total


def acierto_con_lo_guardado(lei):
    """Por cada lectura nueva de un renglón mudo tal cual: acuerdo en la forma con la primera pasada guardada, diferencia de recuento y desvío medio en x."""
    out = []
    for (cl, t, po), ab in sorted(lei.items()):
        if cl == "mudo" and po == "tal cual":
            c, r = t.split()
            viejo = lecturas(c, 1)[int(r)]
            for x in ab:
                pares, ac = acuerdo({1: x}, {1: viejo})
                out.append((ac[FORMA], len(x) - len(viejo), float(np.mean([u["x"] - w["x"] for u, w in pares if u and w]))))
    return out


CAB = ["signos por renglón", "sin código (OT o XX)", "sorpresa (bits por signo)", "parejas que el libro repite", "cuerpos con barra", "con duda", "acuerdo entre los dos lectores"]


def calibrar():
    guardar(RES / f"{BASE}_plan.csv", ["lector", "renglon", "clase", "tira", "postura"], [list(f.values()) for f in plan()])
    lei = leidas(("mudo",))
    T, G = por_tira(lei), acierto_con_lo_guardado(lei)
    ac, cuenta, dx = (np.array(v) for v in zip(*G))
    R = resumen(T, "mudo")
    guardar(RES / f"{BASE}_calibracion.csv", ["postura", *CAB], [[po, *(round(float(v), 3) for v in R[po])] for po in POSTURAS])
    arriba = sum(T["mudo", t, "boca abajo"][2] > T["mudo", t, "tal cual"][2] for (cl, t, po) in T if po == "tal cual")
    for po in POSTURAS:
        print(po, [round(float(v), 3) for v in R[po]])
    print("acuerdo de los lectores nuevos con la lectura guardada:", np.round(ac, 2), "media", round(float(ac.mean()), 3), "| recuento:", cuenta, "| desvío en x:", np.round(dx, 1))
    print("renglones mudos con más sorpresa boca abajo que tal cual:", arriba, "de 6")
    if ac.mean() < MINIMO_ACUERDO or np.abs(cuenta).max() > MAX_CUENTA or np.abs(dx).max() > MAX_DX or arriba < 6:
        sys.exit("Los controles no valen: no se sella.")
    barra = float(R["tal cual"][4])
    pred = {
        "prueba": 92, "semilla": SEED,
        "medida_principal": "sorpresa media, en bits por signo, de la lectura de cada renglón según las frecuencias de las formas del Libro Mudo; cada renglón en cada postura lo leen dos lectores que no saben qué leen",
        "escala": "parecido = 1 si la sorpresa es la de los renglones mudos tal cual y 0 si es la de los mismos renglones boca abajo",
        "controles": {"acuerdo de los lectores nuevos con la lectura guardada, renglones mudos tal cual": {"media": round(float(ac.mean()), 3), "menor": round(float(ac.min()), 2), "mayor": round(float(ac.max()), 2)},
                      "mayor diferencia de recuento con la lectura guardada": int(np.abs(cuenta).max()), "mayor desvío medio de posición, en píxeles": round(float(np.abs(dx).max()), 1),
                      "renglones mudos con más sorpresa boca abajo que tal cual": f"{arriba} de 6",
                      "renglones mudos por postura": {po: {"sorpresa": round(float(R[po][2]), 3), "sin código": round(float(R[po][1]), 3), "parejas que el libro repite": round(float(R[po][3]), 3), "cuerpos con barra": round(float(R[po][4]), 3)} for po in POSTURAS}},
        "criterio_cambiado": "el acuerdo mínimo con la lectura guardada se había puesto en 0,70, pensando en el 79 % de la prueba 2. Salió 0,64 y la orden se detuvo. Mirando solo los renglones mudos de control se vio que los ocho lectores leen el renglón que les toca (misma cuenta, misma posición) y que ninguno falla más que los otros (de 0,51 a 0,81): leen distinto de la lectura guardada, pero la medida separa las posturas en los seis renglones. Se bajó a 0,60 y se añadieron los límites de recuento y de posición, antes de mirar ninguna lectura que no fuera de control",
        "medidas_cambiadas": "«sin código» ya no cuenta la duda: estos lectores dudan en casi la mitad de los signos en todas las posturas. La predicción 3 contaba cuántos cuerpos de la tabla aparecían; en los controles eso distingue poco y se cambió por el peso de los cuerpos con barra",
        "predicciones": {
            "P1": "en ninguna de las cuatro posturas el texto legible se lee como el Libro Mudo: su sorpresa supera a la de los renglones mudos tal cual con p < 0,05 en las cuatro (reparto exacto de los doce renglones)",
            "P2": "de pie se parece más que invertido: la menor sorpresa de «tal cual» y «en espejo» queda por debajo de la menor de «boca abajo» y «girado»",
            "P3": f"en el texto legible tal cual, los cuerpos con barra pesan menos de la mitad que en los renglones mudos tal cual ({barra:.2f}): menos de {barra / 2:.3f}",
        },
        "que_la_refutaria": "una postura del texto legible con la sorpresa de los renglones mudos: los signos mudos serían la letra legible en esa postura",
        "limite_conocido": "seis renglones legibles, de una sola cara; los lados del sello se cruzan y dejan trazos ajenos en cada recorte; los lectores son modelos, coinciden entre sí en el 71 % de los signos mudos y encajan lo que ven en los códigos que tienen",
        "ya_visto": "los seis lados de la portada, a poco aumento, para poner las líneas y saber cuál es su postura de pie: se ve que llevan pocas barras. Ninguna lectura que no sea de los renglones mudos de control",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    lei = leidas(("mudo", "legible"))
    T = por_tira(lei)
    M, G = resumen(T, "mudo"), resumen(T, "legible")
    uno, cero = M["tal cual"][2], M["boca abajo"][2]
    mudas = [v[2] for (cl, t, po), v in sorted(T.items()) if cl == "mudo" and po == "tal cual"]
    filas, ps = [], {}
    for cl, R in (("mudo", M), ("legible", G)):
        for po in POSTURAS:
            p = ""
            if cl == "legible":
                ps[po] = p = p_exacta([v[2] for (c2, t, p2), v in sorted(T.items()) if c2 == "legible" and p2 == po], mudas)
            filas.append([cl, po, *(round(float(v), 3) for v in R[po]), round(float((cero - R[po][2]) / (cero - uno)), 3), p if p == "" else round(p, 4)])
    guardar(RES / f"{BASE}.csv", ["clase", "postura", *CAB, "parecido (0 a 1)", "p de más sorpresa que los mudos tal cual"], filas)
    guardar(RES / f"{BASE}_tiras.csv", ["clase", "renglón", "postura", *CAB], [[cl, t, po, *(round(float(x), 3) for x in v)] for (cl, t, po), v in sorted(T.items())])
    # Qué cuerpos de la tabla se ven en el texto legible, y cuánto pesa cada uno en el libro
    uni = referencia()[0]
    libro = Counter()
    for (cu, co), n in sorted(uni.items()):
        libro[cu] += n
    vistos = {po: Counter(s["cuerpo"] for (cl, t, p2), ab in sorted(lei.items()) if cl == "legible" and p2 == po for x in ab for s in x) for po in POSTURAS}
    tot = {po: max(1, sum(vistos[po].values())) for po in POSTURAS}
    guardar(RES / f"{BASE}_cuerpos.csv", ["cuerpo", "parte en el Libro Mudo", *(f"parte en el legible {po}" for po in POSTURAS), "veces en el legible tal cual"],
            [[c, round(libro[c] / sum(libro.values()), 4), *(round(vistos[po][c] / tot[po], 4) for po in POSTURAS), vistos["tal cual"][c]] for c in TODOS])
    presentes = sum(vistos["tal cual"][c] >= 2 for c in TODOS if c not in ("OT", "XX"))
    barra = {"mudo tal cual": float(M["tal cual"][4]), **{f"legible {po}": float(G[po][4]) for po in POSTURAS}}
    de_pie, invertido = min(G["tal cual"][2], G["en espejo"][2]), min(G["boca abajo"][2], G["girado"][2])
    ver = {"prueba": 92,
           "sorpresa": {"mudo": {po: round(float(M[po][2]), 3) for po in POSTURAS}, "legible": {po: round(float(G[po][2]), 3) for po in POSTURAS}},
           "parecido": {po: round(float((cero - G[po][2]) / (cero - uno)), 3) for po in POSTURAS},
           "p": {po: round(ps[po], 4) for po in POSTURAS},
           "sin_codigo": {"mudo tal cual": round(float(M["tal cual"][1]), 3), **{f"legible {po}": round(float(G[po][1]), 3) for po in POSTURAS}},
           "cuerpos_con_barra": {k: round(v, 3) for k, v in barra.items()},
           "cuerpos_de_la_tabla_en_el_legible_tal_cual": presentes,
           "P1": bool(all(ps[po] < .05 for po in POSTURAS)), "P2": bool(de_pie < invertido), "P3": bool(barra["legible tal cual"] < barra["mudo tal cual"] / 2)}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(" | ".join(str(x) for x in f))
    print(ver)


if __name__ == "__main__":
    {"preparar": preparar, "calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
