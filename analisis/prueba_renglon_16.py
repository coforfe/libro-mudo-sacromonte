"""Prueba 93: el renglón del libro 16, que según su propio texto tiene 22 letras, ¿tiene 22 signos, y son los del Libro Mudo?

Uso:
  python3 -I analisis/prueba_renglon_16.py . preparar     # hojas para ocho lectores, en datos/derivados/lectura_ciega_16/
  python3 -I analisis/prueba_renglon_16.py . calibrar     # solo con los renglones mudos de control
  python3 -I analisis/prueba_renglon_16.py . comprobar

El libro 16 cuenta una visión: un cordero con una corona, y en la corona un renglón en la escritura desconocida. El texto dice que ese renglón
tiene veintidós letras. Es la única vez que los autores dicen algo que se puede contar sobre esta escritura. La figura 35 de la edición lo
reproduce. En la primera tanda de lectura (prueba 92) la figura fue entera, como un solo renglón; un lector avisó de que lleva dos líneas, y esas
lecturas no se usan. Aquí un ayudante que no conoce la cifra dio la posición de las dos líneas y dijo qué tramos son de escritura muda y cuáles
de letra legible. Cada línea se endereza, se amplía hasta el tamaño de los renglones del Libro Mudo y se prepara en cuatro posturas. Ocho
lectores nuevos las transcriben sin saber qué son. Como control llevan dos renglones mudos rebajados a la calidad de la figura: uno en la misma
postura que las líneas y otro siempre tal cual, que dice cuánto se equivocan al contar con esa calidad.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SEED = 20270093
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_ajuste_espacio as aju  # noqa: E402
import prueba_letra_legible as leg  # noqa: E402
import renglones_dibujados as rd  # noqa: E402
from transcripcion import FORMA, acuerdo, guardar, leer  # noqa: E402

RES, BASE = ROOT / "resultados", "prueba_renglon_16"
SALIDA = ROOT / "datos/derivados/lectura_ciega_16"
FIGURA = ROOT / "datos/derivados/lectura_ciega/fuente_figura_35.jpeg"
LECTORES = tuple(f"L{n}" for n in range(9, 17))
# Líneas de base de las dos líneas de la figura (x, y en sus píxeles), medidas por un ayudante que no describió ni contó los signos
BASES = {"línea 1": ((10, 61.0), (800, 61.5), (1140, 49.0)), "línea 2": ((20, 144.0), (930, 144.0), (1215, 132.0))}
PASO = 83                       # separación entre las dos líneas de la figura
AMPLIA = (leg.ARRIBA + leg.ABAJO) * 2.155 / PASO      # para que los signos queden como en los renglones del Libro Mudo
DICHO, MARGEN, MAX_CUENTA = 22, 2, 4
ANCHO_FIGURA = 1241             # píxeles de ancho de la figura 35, para deshacer el espejo sin tener que abrirla


def base_en(puntos, x):
    (x0, y0), (x1, y1), (x2, y2) = puntos
    return np.where(x <= x1, y0 + (y1 - y0) * (x - x0) / (x1 - x0), y1 + (y2 - y1) * (x - x1) / (x2 - x1))


def linea_recta(fig, puntos):
    """Franja de la figura alrededor de una línea, con la línea de base puesta recta y ampliada al tamaño de los renglones mudos."""
    z = np.asarray(fig, float)
    arriba, alto = leg.ARRIBA * PASO / (leg.ARRIBA + leg.ABAJO), PASO
    filas = np.arange(z.shape[0])
    cols = [np.interp(b - arriba + np.arange(alto), filas, z[:, x], left=128, right=128) for x, b in enumerate(base_en(puntos, np.arange(z.shape[1])))]
    tira = Image.fromarray(np.clip(np.array(cols).T, 0, 255).astype(np.uint8))
    return leg.realce(tira.resize((round(tira.width * AMPLIA), round(alto * AMPLIA)), Image.BICUBIC))


def rebajada(c, r):
    """Renglón mudo llevado al tamaño de la figura y ampliado otra vez: lo que se pierde al leer en una figura impresa."""
    cruda = leg.recorte(Image.open(leg.FOTOS / aju.FOTOS[c]).convert("L"), *leg.lineas()[c, r])
    chica = cruda.resize((round(cruda.width / AMPLIA), round(cruda.height / AMPLIA)), Image.LANCZOS)
    return leg.realce(chica.resize(cruda.size, Image.BICUBIC))


def plan():
    rng = np.random.default_rng(SEED)
    usadas = {f["tira"] for f in leg.plan() if f["clase"] == "mudo"}
    L = leg.lineas()
    cand = [(c, r) for c in sorted(leg.CARAS) for r, s in sorted(leg.lecturas(c, 1).items()) if len(s) >= 25 and L[c, r][2] - L[c, r][0] >= 900 and f"{c} {r}" not in usadas]
    x, y = (cand[i] for i in rng.choice(len(cand), 2, replace=False))
    filas = []
    for n, lec in enumerate(LECTORES):
        po = leg.POSTURAS[n % 4]
        tiras = [("libro 16", "línea 1", po), ("libro 16", "línea 2", po), ("mudo rebajado", f"{x[0]} {x[1]}", po), ("mudo rebajado fijo", f"{y[0]} {y[1]}", "tal cual")]
        for k, i in enumerate(rng.permutation(4), 1):
            filas.append({"lector": lec, "renglon": k, "clase": tiras[i][0], "tira": tiras[i][1], "postura": tiras[i][2]})
    return filas


def preparar():
    SALIDA.mkdir(parents=True, exist_ok=True)
    fig = Image.open(FIGURA).convert("L")
    assert fig.width == ANCHO_FIGURA, fig.width
    base, n = {t: linea_recta(fig, p) for t, p in BASES.items()}, 0
    for f in plan():
        if f["tira"] not in base:
            c, r = f["tira"].split()
            base[f["tira"]] = rebajada(c, int(r))
        g = leg.GIROS[leg.POSTURAS.index(f["postura"])]
        tira = base[f["tira"]] if g is None else base[f["tira"]].transpose(g)
        d = SALIDA / f["lector"]
        d.mkdir(exist_ok=True)
        for k, h in enumerate(rd.hojas(tira), 1):
            h.save(d / f"{f['lector']}_r{f['renglon']:02d}_{k}.png")
            n += 1
    print(n, "hojas para", len(LECTORES), "lectores; anchos:", {t: im.width for t, im in base.items()})


def leidas(clases):
    """{(clase, tira, postura): [signos de cada lector]}."""
    out, P = {}, plan()
    for lec in LECTORES:
        L = leer(RES / f"{BASE}_{lec}.csv", lec, leg.TODOS)
        for f in P:
            if f["lector"] == lec and f["clase"] in clases:
                out.setdefault((f["clase"], f["tira"], f["postura"]), []).append(L.get(f["renglon"], []))
    return out


def tramos():
    """Tramos de cada línea según el ayudante: {línea: [(x0, x1, tipo)]}, en píxeles de la figura."""
    out = {}
    for r in csv.DictReader((RES / f"{BASE}_tramos.csv").open(encoding="utf-8")):
        out.setdefault(r["línea"], []).append((float(r["x0"]), float(r["x1"]), r["tipo"]))
    return out


def vecinos_dudosos(ts):
    """Tramos dudosos que tocan uno de escritura muda: se cuentan aparte, solo para saber cuánto depende el recuento de dónde se corta."""
    mud = [(a, b) for a, b, tp in ts if tp == "muda"]
    return [(a, b) for a, b, tp in ts if tp == "dudoso" and any(abs(a - mb) < 1 or abs(b - ma) < 1 for ma, mb in mud)]


def en_figura(s, postura, ancho):
    """Posición de un signo en píxeles de la figura, deshaciendo el espejo."""
    x = ancho - s["x"] if postura in ("en espejo", "girado") else s["x"]
    return x / AMPLIA


def calibrar():
    guardar(RES / f"{BASE}_plan.csv", ["lector", "renglon", "clase", "tira", "postura"], [list(f.values()) for f in plan()])
    lei = leidas(("mudo rebajado", "mudo rebajado fijo"))
    (cl, t, po), lecs = next((k, v) for k, v in lei.items() if k[0] == "mudo rebajado fijo")
    c, r = t.split()
    viejo = leg.lecturas(c, 1)[int(r)]
    dif = [len(x) - len(viejo) for x in lecs]
    ac = [acuerdo({1: x}, {1: viejo})[1][FORMA] for x in lecs]
    sor = [leg.medidas(x, c)[2] for x in lecs]
    filas = [["renglón fijo tal cual", t, len(viejo), " ".join(str(len(x)) for x in lecs), round(float(np.mean(ac)), 3), round(float(np.mean(sor)), 3)]]
    por = {}
    for (cl, t2, po), lecs2 in sorted(lei.items()):
        if cl == "mudo rebajado":
            c2 = t2.split()[0]
            por[po] = float(np.mean([leg.medidas(x, c2)[2] for x in lecs2]))
            filas.append([f"renglón en postura: {po}", t2, len(leg.lecturas(c2, 1)[int(t2.split()[1])]), " ".join(str(len(x)) for x in lecs2), "", round(por[po], 3)])
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "renglón mudo", "signos en la lectura guardada", "signos que cuenta cada lector", "acuerdo con la lectura guardada", "sorpresa (bits por signo)"], filas)
    for f in filas:
        print(" | ".join(str(v) for v in f))
    print("diferencias de recuento:", dif)
    if np.mean(np.abs(dif)) > MAX_CUENTA:
        sys.exit("A esta calidad los lectores no cuentan bien: no se sella.")
    mudos = [(l, a, b) for l, ts in sorted(tramos().items()) for a, b, tipo in ts if tipo == "muda"]
    pred = {
        "prueba": 93, "semilla": SEED,
        "medida_principal": "signos que cuenta cada lector, tal cual está impresa la figura 35, en el tramo que un ayudante que no conoce la cifra señaló como escritura muda",
        "tramos_de_escritura_muda_segun_el_ayudante": [{"línea": l, "desde": a, "hasta": b} for l, a, b in mudos],
        "controles": {"renglón mudo a la calidad de la figura, ocho lecturas: diferencia de recuento con la lectura guardada": {"media en valor absoluto": round(float(np.mean(np.abs(dif))), 2), "mayor": int(np.max(np.abs(dif)))},
                      "acuerdo en la forma con la lectura guardada": round(float(np.mean(ac)), 3),
                      "sorpresa de ese renglón": [round(float(min(sor)), 3), round(float(max(sor)), 3)],
                      "sorpresa del otro renglón mudo por postura": {po: round(v, 3) for po, v in por.items()}},
        "predicciones": {
            "P1": f"los dos lectores que leen la figura tal cual cuentan entre {DICHO - MARGEN} y {DICHO + MARGEN} signos en la escritura muda",
            "P2": "de las cuatro posturas, tal cual es la de menor sorpresa en la escritura muda: en el libro 16 está de pie igual que la leemos en el Libro Mudo",
            "P3": "tal cual, la sorpresa de la escritura muda no supera la mayor de las ocho lecturas del renglón mudo de control",
        },
        "que_la_refutaria": "un recuento lejos de 22 (los autores no contaban como nosotros, o la cifra es simbólica), o formas que no son las del Libro Mudo",
        "limite_conocido": "muy poco texto, leído en una figura impresa tres veces más pequeña que las fotos; los tramos los señaló un modelo; 22 es también el número de letras del alfabeto hebreo y puede ser una cifra simbólica",
        "ya_visto": "nada de la figura ni de sus lecturas. Se sabe por un lector de la primera tanda que lleva dos líneas, y por un ayudante dónde está cada una y qué tramos son de cada escritura. También, por los avisos de los lectores, cuántas filas tiene cada archivo (de 169 a 175) y cuántas cada renglón del lector L12 (28, 38, 53 y 54): son líneas enteras, no la escritura muda por separado",
        "incidencias": "los lectores se interrumpieron dos veces (límite de uso y pausa) y siguieron donde estaban; la persona usuaria cambió de modelo entre medias, así que parte de las lecturas puede haberse acabado con otro modelo",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    T = tramos()
    ancho = round(ANCHO_FIGURA * AMPLIA)
    fijo = [leg.medidas(x, k[1].split()[0])[2] for k, v in leidas(("mudo rebajado fijo",)).items() for x in v]
    lei = leidas(("libro 16",))
    filas, cuenta, sor, detalle, ancha = [], {}, {}, [], {}
    V = {linea: vecinos_dudosos(ts) for linea, ts in T.items()}
    for po in leg.POSTURAS:
        n_lectores = len(lei["libro 16", "línea 1", po])
        dentro, mas = [[] for _ in range(n_lectores)], [0] * n_lectores
        for linea in sorted(BASES):
            for i, sig in enumerate(lei["libro 16", linea, po]):
                for s in sig:
                    x = en_figura(s, po, ancho)
                    tipo = next((tp for a, b, tp in T.get(linea, []) if a <= x <= b), "fuera")
                    detalle.append([po, i + 1, linea, round(x), tipo, s["cuerpo"], s["cola"], s["arriba"], s["abajo"], s["duda"]])
                    if tipo == "muda":
                        dentro[i].append(s)
                    mas[i] += tipo == "muda" or any(a <= x <= b for a, b in V.get(linea, []))
        m = np.array([leg.medidas(x) for x in dentro], float)
        me = np.nanmean(m, axis=0)
        cuenta[po], sor[po], ancha[po] = [len(x) for x in dentro], float(me[2]), [int(v) for v in mas]
        filas.append([po, " ".join(str(len(x)) for x in dentro), " ".join(str(v) for v in mas), *(round(float(v), 3) for v in me[1:])])
    guardar(RES / f"{BASE}.csv", ["postura", "signos que cuenta cada lector en la escritura muda", "contando también los tramos dudosos vecinos", *leg.CAB[1:6]], filas)
    guardar(RES / f"{BASE}_lectura.csv", ["postura", "lector", "línea", "x en la figura", "tramo", "cuerpo", "cola", "arriba", "abajo", "duda"], detalle)
    ver = {"prueba": 93, "signos_tal_cual": cuenta["tal cual"], "signos_por_postura": cuenta, "signos_contando_los_tramos_dudosos_vecinos": ancha,
           "sorpresa": {po: round(sor[po], 3) for po in leg.POSTURAS}, "mayor_sorpresa_del_control": round(float(max(fijo)), 3),
           "P1": bool(len(cuenta["tal cual"]) > 0 and all(DICHO - MARGEN <= n <= DICHO + MARGEN for n in cuenta["tal cual"])),
           "P2": bool(min(sor, key=sor.get) == "tal cual"),
           "P3": bool(sor["tal cual"] <= max(fijo))}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(" | ".join(str(x) for x in f))
    print(ver)


if __name__ == "__main__":
    {"preparar": preparar, "calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
