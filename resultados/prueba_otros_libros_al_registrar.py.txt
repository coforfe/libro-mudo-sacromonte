"""Prueba 94: los signos del libro 16 (folio 6a) y del sello del libro 18 (folio 14b), ¿son los del Libro Mudo?

Uso:
  python3 -I analisis/prueba_otros_libros.py . preparar     # hojas para cuatro lectores, en datos/derivados/lectura_ciega_otros/
  python3 -I analisis/prueba_otros_libros.py . calibrar     # solo con los tramos de control
  python3 -I analisis/prueba_otros_libros.py . comprobar

Con las fotos originales, y no con las figuras impresas de la edición. Cuatro lectores transcriben con el protocolo de siempre, sin saber de dónde
sale cada tramo: los seis lados del sello del libro 18, las dos líneas del libro 16 que llevan escritura desconocida, cuatro tramos del Libro Mudo y
cuatro de letra legible del mismo folio del libro 16. Estos ocho últimos dan la escala: 1 es leerse como el Libro Mudo y 0, como la letra legible.
Tres ayudantes que no conocen la cifra de 22 señalan qué partes de las dos líneas del libro 16 son de escritura muda; decide la mayoría.
"""
import csv
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SEED = 20270094
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_ajuste_espacio as aju  # noqa: E402
import prueba_letra_legible as leg  # noqa: E402
import prueba_renglon_16 as r16  # noqa: E402
import renglones_dibujados as rd  # noqa: E402
from transcripcion import FORMA, acuerdo, guardar, leer  # noqa: E402

RES, BASE = ROOT / "resultados", "prueba_otros_libros"
SALIDA = ROOT / "datos/derivados/lectura_ciega_otros"
FOTO_16, FOTO_18 = ROOT / "datos/raw/figshare/XVI/XVI 6a.jpg", ROOT / "datos/raw/figshare/XVIII/XVIII 14b.jpg"
LECTORES = ("M1", "M2", "M3", "M4")
# Todo en píxeles de la foto reducida a 1.500 de ancho. Puntas del sello, puestas a mano; los lados van en el sentido de la portada del Libro Mudo.
PUNTAS = {"UL": (312, 458), "UR": (1163, 491), "B": (738, 1215), "T": (730, 370), "LL": (342, 981), "LR": (1095, 1052)}
# Rayas del folio 6a: las dos líneas con escritura desconocida y cuatro de letra legible.
RAYAS = {"línea 1": ((190, 679), (595, 678), (805, 677), (1015, 674), (1155, 669), (1300, 666)),
         "línea 2": ((190, 752), (665, 752), (875, 751), (1015, 750), (1155, 746), (1305, 743)),
         "legible a": ((295, 607), (575, 605), (855, 599), (1135, 589)),
         "legible b": ((295, 822), (505, 826), (715, 829), (995, 830), (1205, 827)),
         "legible c": ((315, 887), (525, 893), (735, 898), (945, 900), (1155, 898)),
         "legible d": ((335, 951), (545, 959), (755, 964), (965, 967), (1105, 966))}
PASO = 75                                          # separación entre renglones del folio 6a
CRECE = (leg.ARRIBA + leg.ABAJO) / PASO            # para que sus signos queden del tamaño de los del Libro Mudo
LARGO = 850                                        # largo de los tramos de control, como los lados del sello
MINIMO_ACUERDO, MAX_CUENTA, DICHO, MARGEN = 0.60, 4, 22, 2
MITAD = 1760                                       # mitad de la hoja de la línea 2, en píxeles


def tira_16(gris, raya, x0, x1):
    """Tramo del folio 6a con la raya enderezada y al tamaño de los renglones del Libro Mudo."""
    k = gris.width / 1500
    z = np.asarray(gris, float)
    fino = k * CRECE
    xs = np.arange(round((x1 - x0) * fino)) / fino + x0
    base = np.interp(xs, *zip(*raya))
    alto = (np.arange(round((leg.ARRIBA + leg.ABAJO) * k)) / k - leg.ARRIBA) / CRECE
    Y, X = (base[None] + alto[:, None]) * k, np.broadcast_to(xs[None] * k, (len(alto), len(xs)))
    from scipy.ndimage import map_coordinates
    return Image.fromarray(np.clip(map_coordinates(z, [Y, X], order=1, mode="nearest"), 0, 255).astype(np.uint8))


def plan():
    """Tramos y orden en que los lee cada lector. Sale solo de la semilla."""
    rng, L = np.random.default_rng(SEED), leg.lineas()
    usadas = {f["tira"] for f in leg.plan() + r16.plan()}
    cand = [(c, r) for c in sorted(leg.CARAS) for r, s in sorted(leg.lecturas(c, 1).items()) if len(s) >= 25 and L[c, r][2] - L[c, r][0] >= 900 and f"{c} {r}" not in usadas]
    tiras, vistas = [], set()
    for i in rng.permutation(len(cand)):
        c, r = cand[i]
        if c[0] not in vistas and len(vistas) < 4:
            vistas.add(c[0])
            tiras.append(("mudo", f"{c} {r}", int(rng.integers(L[c, r][2] - L[c, r][0] - LARGO + 1))))
    for t in ("legible a", "legible b", "legible c", "legible d"):
        a, b = RAYAS[t][0][0], RAYAS[t][-1][0]
        tiras.append(("legible", t, int(rng.integers(b - a - LARGO / CRECE + 1)) + a))
    tiras += [("sello 18", f"lado {i}", 0) for i in range(1, 7)] + [("libro 16", t, RAYAS[t][0][0]) for t in ("línea 1", "línea 2")]
    return [{"lector": lec, "renglon": n, "clase": tiras[i][0], "tira": tiras[i][1], "desde": tiras[i][2]} for lec in LECTORES for n, i in enumerate(rng.permutation(len(tiras)), 1)]


def preparar():
    g16, g18 = (leg.realce(Image.open(f).convert("L")) for f in (FOTO_16, FOTO_18))
    L, base, n = leg.lineas(), {}, 0
    for f in plan():
        t = f["tira"]
        if t not in base:
            if f["clase"] == "mudo":
                c, r = t.split()
                gris = leg.realce(Image.open(leg.FOTOS / aju.FOTOS[c]).convert("L"))
                k = gris.width / 1500
                base[t] = leg.recorte(gris, *L[c, int(r)])
                base[t] = base[t].crop((round(f["desde"] * k), 0, round((f["desde"] + LARGO) * k), base[t].height))
            elif f["clase"] == "sello 18":
                a, b = leg.LADOS[int(t[-1]) - 1]
                base[t] = leg.recorte(g18, *PUNTAS[a], *PUNTAS[b])
            else:
                x1 = f["desde"] + LARGO / CRECE if f["clase"] == "legible" else RAYAS[t][-1][0]
                base[t] = tira_16(g16, RAYAS[t], f["desde"], x1)
        d = SALIDA / f["lector"]
        d.mkdir(parents=True, exist_ok=True)
        for k, h in enumerate(rd.hojas(base[t]), 1):
            h.save(d / f"{f['lector']}_r{f['renglon']:02d}_{k}.png")
            n += 1
    print(n, "hojas para", len(LECTORES), "lectores; anchos:", {t: im.width for t, im in base.items()})


def leidas(clases):
    """{(clase, tramo): [signos de cada lector]}."""
    out, P = {}, plan()
    for lec in LECTORES:
        L = leer(RES / f"{BASE}_{lec}.csv", lec, leg.TODOS)
        for f in P:
            if f["lector"] == lec and f["clase"] in clases:
                out.setdefault((f["clase"], f["tira"]), []).append(L.get(f["renglon"], []))
    return out


def guardado(f, unidad):
    """Signos de la lectura guardada que caen en un tramo mudo, con la x del recorte."""
    c, r = f["tira"].split()
    return [{**s, "x": s["x"] - f["desde"] * unidad} for s in leg.lecturas(c, 1)[int(r)] if 0 <= s["x"] - f["desde"] * unidad <= LARGO * unidad]


def escala_x(c):
    """Píxeles de recorte por píxel de la foto reducida a 1.500 (las hojas y las lecturas guardadas usan los del recorte)."""
    return Image.open(leg.FOTOS / aju.FOTOS[c]).width / 1500


def por_tramo(lei):
    """{(clase, tramo): medias de los lectores [signos, sin código, sorpresa, parejas, con barra, duda]}."""
    return {k: np.nanmean([leg.medidas(x, k[1].split()[0] if k[0] == "mudo" else None) for x in v], axis=0) for k, v in lei.items()}


def tramos():
    """Partes de las dos líneas del libro 16 según cada ayudante: {(línea, ayudante): [(x0, x1, tipo)]}, en píxeles de la hoja."""
    A = {}
    for r in csv.DictReader((RES / f"{BASE}_tramos.csv").open(encoding="utf-8")):
        A.setdefault((r["línea"], r["ayudante"]), []).append((float(r["x0"]), float(r["x1"]), r["tipo"]))
    return A


def tipo_en(A, linea, x):
    """El tipo que dan al menos dos de los tres ayudantes; si no hay mayoría, «dudoso»."""
    t = [next((tp for a, b, tp in A[linea, y] if a <= x <= b), "vacío") for l, y in sorted(A) if l == linea]
    return next((q for q in sorted(set(t)) if t.count(q) >= 2), "dudoso")


def p_exacta(a, b):
    """Reparto exacto: probabilidad de que a quede, de media, tan por debajo de b."""
    z, n = np.array(list(a) + list(b)), len(a)
    d = [z[list(i)].mean() - np.delete(z, i).mean() for i in itertools.combinations(range(len(z)), n)]
    return float(np.mean(np.array(d) <= np.mean(a) - np.mean(b) + 1e-12))


def calibrar():
    P = plan()
    guardar(RES / f"{BASE}_plan.csv", list(P[0]), [list(f.values()) for f in P])
    lei = leidas(("mudo", "legible"))
    T, ac, cu = por_tramo(lei), [], []
    for f in P[:len(P) // len(LECTORES)]:
        if f["clase"] == "mudo":
            viejo = guardado(f, escala_x(f["tira"].split()[0]))
            for x in lei["mudo", f["tira"]]:
                ac.append(acuerdo({1: x}, {1: viejo})[1][FORMA])
                cu.append(len(x) - len(viejo))
    guardar(RES / f"{BASE}_calibracion.csv", ["clase", "tramo", *leg.CAB[:6]], [[*k, *(round(float(v), 3) for v in T[k])] for k in sorted(T)])
    for k in sorted(T):
        print(*k, np.round(T[k], 3))
    print("acuerdo con la lectura guardada:", np.round(ac, 2), "media", round(float(np.mean(ac)), 3), "| recuento:", cu)
    m, g = ([v for k, v in T.items() if k[0] == c] for c in ("mudo", "legible"))
    if np.mean(ac) < MINIMO_ACUERDO or np.mean(np.abs(cu)) > MAX_CUENTA or max(v[2] for v in m) >= min(v[2] for v in g):
        sys.exit("Los controles no valen: no se sella.")
    pred = {
        "prueba": 94, "semilla": SEED,
        "medida_principal": "sorpresa de cada tramo, en bits por signo, según las frecuencias de las formas del Libro Mudo; media de cuatro lectores que no saben qué leen",
        "escala": "parecido = 1 si la sorpresa es la de los tramos mudos de control y 0 si es la de los tramos legibles del libro 16",
        "controles": {"acuerdo con la lectura guardada": round(float(np.mean(ac)), 3), "mayor diferencia de recuento": int(np.max(np.abs(cu))),
                      "sorpresa de los tramos mudos": [round(float(v[2]), 2) for v in m], "sorpresa de los tramos legibles": [round(float(v[2]), 2) for v in g],
                      "cuerpos con barra, mudos": [round(float(v[4]), 2) for v in m], "cuerpos con barra, legibles": [round(float(v[4]), 2) for v in g]},
        "predicciones": {
            "P1": "los signos del sello del libro 18 se leen más como el Libro Mudo que como la letra legible: parecido medio mayor que 0,5 y sorpresa menor que la de los tramos legibles con p < 0,05",
            "P2": "en el libro 16, la escritura muda sorprende menos que la letra legible de sus mismas dos líneas (en la figura impresa salió al revés)",
            "P3": f"la mediana de los cuatro recuentos de signos del pasaje mudo del libro 16 está entre {DICHO - MARGEN} y {DICHO + MARGEN}. Se cuenta la parte muda de la línea 1 y, en la línea 2, la muda o dudosa del extremo derecho, por donde sigue el pasaje",
        },
        "que_la_refutaria": "P1 y P2: que sorprendan tanto como la letra legible, y entonces serían otra escritura inventada y no la del Libro Mudo. P3: un recuento lejos de 22",
        "limite_conocido": "poco texto: unos ochenta signos en el sello y veintitantos en el libro 16; los lados del sello se cruzan; los lectores son modelos",
        "regla_del_recuento": "fijada con las respuestas de los ayudantes a la vista y sin abrir ninguna lectura: los dos primeros dejaron en duda el extremo derecho de la línea 2, y se añadió un tercero para decidir por mayoría",
        "ya_visto": "las dos fotos y los recortes, para situar las líneas: a simple vista, los signos del sello y los de esas partes del libro 16 parecen de la misma clase que los del Libro Mudo. De la prueba 93, que en la figura impresa salieron 24 signos, o hasta 28. De las lecturas nuevas, las del lector M2 en tres renglones (14, 15 y parte del 16, entre ellos un lado del sello), al comprobar que ningún lector había abierto archivos ajenos; ningún recuento del libro 16",
        "revision_de_los_lectores": "el acuerdo con la lectura guardada es mucho mayor que en la prueba 92 (0,86 frente a 0,64), así que se revisó qué archivos abrió cada uno: solo sus hojas, el protocolo y la cartilla; M2 recuperó además sus propias lecturas de su registro de sesión. Los cuatro son del modelo claude-opus-5-6; los de la prueba 92 eran de otro modelo",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    lei = leidas(("mudo", "legible", "sello 18", "libro 16"))
    A = tramos()
    for tipo in ("muda", "legible"):
        for i in range(len(LECTORES)):
            lei.setdefault(("libro 16, por partes", tipo), []).append([s for t in ("línea 1", "línea 2") for s in lei["libro 16", t][i] if tipo_en(A, t, s["x"]) == tipo])
    dudosos = [sum(tipo_en(A, t, s["x"]) == "dudoso" for t in ("línea 1", "línea 2") for s in lei["libro 16", t][i]) for i in range(len(LECTORES))]
    T = por_tramo(lei)
    S = {c: [float(v[2]) for k, v in sorted(T.items()) if k[0] == c] for c in ("mudo", "legible", "sello 18")}
    arriba, abajo = np.mean(S["mudo"]), np.mean(S["legible"])
    par = {k: float((abajo - v[2]) / (abajo - arriba)) for k, v in T.items()}
    guardar(RES / f"{BASE}.csv", ["clase", "tramo", *leg.CAB[:6], "parecido (0 a 1)"], [[*k, *(round(float(v), 3) for v in T[k]), round(par[k], 3)] for k in sorted(T)])
    guardar(RES / f"{BASE}_lectura.csv", ["clase", "tramo", "lector", "x en la hoja", "parte", "cuerpo", "cola", "arriba", "abajo", "duda"],
            [[*k, LECTORES[i], s["x"], tipo_en(A, k[1], s["x"]) if k[0] == "libro 16" else "", s["cuerpo"], s["cola"], s["arriba"], s["abajo"], s["duda"]]
             for k, v in sorted(lei.items()) if k[0] in ("sello 18", "libro 16") for i, x in enumerate(v) for s in x])
    # El pasaje mudo acaba la línea 1 por la izquierda y sigue en la 2 por la derecha: lo dudoso de ese extremo se cuenta; lo dudoso de la línea 1, aparte
    sigue = [sum(tipo_en(A, "línea 2", s["x"]) == "dudoso" and s["x"] > MITAD for s in lei["libro 16", "línea 2"][i]) for i in range(len(LECTORES))]
    solo_muda = [len(x) for x in lei["libro 16, por partes", "muda"]]
    cuenta = [a + b for a, b in zip(solo_muda, sigue)]
    otros = [a - b for a, b in zip(dudosos, sigue)]
    p = p_exacta(S["sello 18"], S["legible"])
    ps = float(np.mean([par[k] for k in par if k[0] == "sello 18"]))
    muda, legi = (float(T["libro 16, por partes", t][2]) for t in ("muda", "legible"))
    ver = {"prueba": 94, "sorpresa_media": {c: round(float(np.mean(v)), 3) for c, v in S.items()}, "parecido_del_sello": round(ps, 3), "p_sello_menos_que_legible": round(p, 4),
           "p_sello_mas_que_mudo": round(p_exacta(S["mudo"], S["sello 18"]), 4),
           "cuerpos_con_barra": {c: round(float(np.mean([v[4] for k, v in T.items() if k[0] == c])), 3) for c in S}, "signos_del_sello": [sum(len(v[i]) for k, v in lei.items() if k[0] == "sello 18") for i in range(4)],
           "libro_16": {"sorpresa_escritura_muda": round(muda, 3), "sorpresa_letra_legible": round(legi, 3), "parecido_muda": round(par["libro 16, por partes", "muda"], 3), "barra_muda": round(float(T["libro 16, por partes", "muda"][4]), 3), "barra_legible": round(float(T["libro 16, por partes", "legible"][4]), 3),
                        "signos_del_pasaje_por_lector": cuenta, "de_ellos_en_partes_mudas_segun_la_mayoria": solo_muda, "otros_signos_dudosos_por_lector": otros},
           "P1": bool(ps > .5 and p < .05), "P2": bool(muda < legi), "P3": bool(DICHO - MARGEN <= np.median(cuenta) <= DICHO + MARGEN)}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(ver, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    {"preparar": preparar, "calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
