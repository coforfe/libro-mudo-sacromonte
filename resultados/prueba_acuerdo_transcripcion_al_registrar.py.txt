"""Prueba 1: ¿coinciden dos transcripciones independientes de las caras 3b y 8a?

Uso:
  python3 -I analisis/prueba_acuerdo_transcripcion.py . calibrar     # controles con renglones inventados y predicción
  python3 -I analisis/prueba_acuerdo_transcripcion.py . comprobar    # compara las dos pasadas reales

Empareja los signos de cada renglón por su posición y mide en cuántos coinciden las dos pasadas. Un signo que solo ve una de ellas
cuenta como desacuerdo. «Forma» es el cuerpo con su cola; los puntos se miden aparte.
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

SEED = 20270001
ROOT = Path(sys.argv[1])
RES = ROOT / "resultados"
CARAS = ("3b", "8a")
MAX_DX, HUECO, DISTINTO = 45, 0.6, 0.3    # emparejar solo a 45 píxeles o menos; coste de dejar un signo solo y de cuerpos distintos
UMBRAL = 0.80                             # fijado en informe_viabilidad.md antes de empezar
N_AZAR = 500
MEDIDAS = {
    "cuerpo": lambda s: s["cuerpo"],
    "forma (cuerpo y cola)": lambda s: (s["cuerpo"], s["cola"]),
    "puntos": lambda s: (s["arriba"], s["abajo"]),
    "todo (forma y puntos)": lambda s: (s["cuerpo"], s["cola"], s["arriba"], s["abajo"]),
}
CUERPOS = "LA LD LK LI HD HI DT DK D1 TE GR PI CR PC UN TR CH CG OK RO NN OT XX".split()
COLAS = "0 P B S I D O".split()


def emparejar(a, b):
    """Alineación de menor coste entre dos renglones ordenados por x. Devuelve pares (i, j), con None si falta uno."""
    n, m = len(a), len(b)
    c = np.zeros((n + 1, m + 1))
    c[:, 0], c[0, :] = np.arange(n + 1) * HUECO, np.arange(m + 1) * HUECO
    paso = np.zeros((n + 1, m + 1), int)
    paso[1:, 0], paso[0, 1:] = 1, 2
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            dx = abs(a[i - 1]["x"] - b[j - 1]["x"])
            par = c[i - 1, j - 1] + dx / MAX_DX + DISTINTO * (a[i - 1]["cuerpo"] != b[j - 1]["cuerpo"]) if dx <= MAX_DX else np.inf
            op = (par, c[i - 1, j] + HUECO, c[i, j - 1] + HUECO)
            paso[i, j] = int(np.argmin(op))
            c[i, j] = op[paso[i, j]]
    pares, i, j = [], n, m
    while i or j:
        p = paso[i, j]
        i, j = i - (p != 2), j - (p != 1)
        pares.append((i if p != 2 else None, j if p != 1 else None))
    return pares[::-1]


def acuerdo(ra, rb):
    """ra y rb: {renglón: [signos]}. Devuelve los pares y, por medida, aciertos / (pares + signos sueltos)."""
    pares = []
    for r in sorted(set(ra) | set(rb)):
        a, b = ra.get(r, []), rb.get(r, [])
        pares += [(a[i] if i is not None else None, b[j] if j is not None else None) for i, j in emparejar(a, b)]
    ambos = [(x, y) for x, y in pares if x and y]
    return pares, {m: sum(f(x) == f(y) for x, y in ambos) / len(pares) for m, f in MEDIDAS.items()}


def barajar(ra, rng):
    """Mismas posiciones, códigos repartidos al azar entre los signos de la cara."""
    todos = [s for r in sorted(ra) for s in ra[r]]
    orden = rng.permutation(len(todos))
    nuevos = iter([{**todos[k], "x": s["x"]} for s, k in zip(todos, orden)])
    return {r: [next(nuevos) for _ in ra[r]] for r in sorted(ra)}


def inventar(rng, renglones=19, por_renglon=33):
    out = {}
    for r in range(renglones):
        xs = np.cumsum(rng.integers(30, 90, por_renglon))
        out[r] = [{"x": int(x), "cuerpo": str(rng.choice(CUERPOS[:-2])), "cola": str(rng.choice(COLAS[:-1], p=[.5, .1, .1, .1, .1, .1])),
                   "arriba": int(rng.choice(4, p=[.6, .2, .1, .1])), "abajo": int(rng.choice(3, p=[.7, .2, .1]))} for x in xs]
    return out


def estropear(ra, rng, cambia, omite):
    """Copia con errores conocidos: cambia el cuerpo, omite signos y mueve la posición (desviación de 8 píxeles)."""
    out, bien, total = {}, 0, 0
    for r, signos in ra.items():
        out[r] = []
        for s in signos:
            total += 1
            if rng.random() < omite:
                continue
            t = {**s, "x": s["x"] + int(round(rng.normal(0, 8)))}
            if rng.random() < cambia:
                t["cuerpo"] = str(rng.choice([c for c in CUERPOS[:-2] if c != s["cuerpo"]]))
            else:
                bien += 1
            out[r].append(t)
        out[r].sort(key=lambda s: s["x"])
    return out, bien / total


def leer(cara, pasada):
    out, ruta = {}, RES / f"prueba_acuerdo_transcripcion_{cara}_pasada{pasada}.csv"
    with ruta.open(newline="", encoding="utf-8") as h:
        for f in csv.DictReader(h):
            if f["cara"] != cara or f["cuerpo"] not in CUERPOS or f["cola"] not in COLAS:
                sys.exit(f"{ruta.name}: fila con códigos fuera del protocolo: {f}")
            s = {"x": int(f["x"]), "cuerpo": f["cuerpo"], "cola": f["cola"], "arriba": int(f["arriba"]),
                 "abajo": int(f["abajo"]), "duda": int(f["duda"])}
            out.setdefault(int(f["renglon"]), []).append(s)
    for r in out:
        out[r].sort(key=lambda s: s["x"])
    return out


def guardar(nombre, cabecera, filas):
    with (RES / nombre).open("w", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        w.writerow(cabecera)
        w.writerows(filas)


def calibrar():
    rng = np.random.default_rng(SEED)
    filas = []
    for cambia, omite in ((0, 0), (0.1, 0.05), (0.2, 0.1), (0.3, 0.1)):
        base = inventar(rng)
        copia, verdad = estropear(base, rng, cambia, omite)
        filas.append([cambia, omite, round(verdad, 3), round(acuerdo(base, copia)[1]["forma (cuerpo y cola)"], 3)])
    base = inventar(rng)
    azar = [acuerdo(base, barajar(base, rng))[1]["forma (cuerpo y cola)"] for _ in range(50)]
    filas.append(["códigos barajados", "", "", round(float(np.mean(azar)), 3)])
    guardar("prueba_acuerdo_transcripcion_calibracion.csv", ["cuerpos_cambiados", "signos_omitidos", "acuerdo_verdadero", "acuerdo_medido"], filas)
    for f in filas:
        print(*f)
    prediccion = {
        "prueba": 1, "semilla": SEED,
        "medida_principal": "acuerdo en la forma (cuerpo y cola), las dos caras juntas, contando como fallo los signos que solo ve una pasada",
        "regla_de_parada": "si es menor que 0.80, no se transcribe el resto con este protocolo",
        "predicciones": {
            "P1": "el acuerdo en la forma queda entre 0.60 y 0.80: no llega al umbral",
            "P2": "el acuerdo en el cuerpo solo es de al menos 0.70",
            "P3": "el acuerdo en los puntos es menor que el acuerdo en el cuerpo",
            "P4": "más de 28 formas distintas (letras del alfabeto árabe) aparecen al menos dos veces con las dos pasadas de acuerdo",
        },
        "que_la_refutaria": "un acuerdo en la forma de 0.80 o más haría utilizable el protocolo; uno menor que 0.60, inservible",
        "ya_visto": "las 30 fotos en pequeño y 12 de los 37 recortes, con los que se hizo la cartilla; ninguna transcripción",
    }
    (RES / "prueba_acuerdo_transcripcion_prediccion.json").write_text(json.dumps(prediccion, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    rng = np.random.default_rng(SEED)
    pas = {(c, p): leer(c, p) for c in CARAS for p in (1, 2)}
    # Las dos caras juntas: la clave del renglón lleva la cara.
    grupos = {c: (pas[c, 1], pas[c, 2]) for c in CARAS}
    grupos["las dos"] = tuple({(c, r): s for c in CARAS for r, s in pas[c, p].items()} for p in (1, 2))
    filas, dudas = [], []
    for g, (a, b) in grupos.items():
        pares, medido = acuerdo(a, b)
        azar = [acuerdo(a, barajar(b, rng))[1] for _ in range(N_AZAR)]
        na, nb = sum(map(len, a.values())), sum(map(len, b.values()))
        ambos = [(x, y) for x, y in pares if x and y]
        for m, f in MEDIDAS.items():
            z = float(np.mean([t[m] for t in azar]))
            filas.append([g, m, na, nb, len(ambos), len(pares) - len(ambos), round(medido[m], 3),
                          round(sum(f(x) == f(y) for x, y in ambos) / len(ambos), 3), round(z, 3), round((medido[m] - z) / (1 - z), 3)])
        seguros = [(x, y) for x, y in ambos if not x["duda"] and not y["duda"]]
        dudas.append([g, len(seguros), len(ambos), round(sum(MEDIDAS["forma (cuerpo y cola)"](x) == MEDIDAS["forma (cuerpo y cola)"](y) for x, y in seguros) / max(len(seguros), 1), 3)])
    guardar("prueba_acuerdo_transcripcion.csv", ["caras", "medida", "signos_pasada1", "signos_pasada2", "emparejados", "sueltos", "acuerdo",
                                                 "acuerdo_solo_emparejados", "azar", "acuerdo_corregido_por_azar"], filas)
    guardar("prueba_acuerdo_transcripcion_seguros.csv", ["caras", "pares_sin_duda", "pares", "acuerdo_forma_en_pares_sin_duda"], dudas)

    pares, medido = acuerdo(*grupos["las dos"])
    ambos = [(x, y) for x, y in pares if x and y]
    conf = Counter(tuple(sorted((x["cuerpo"], y["cuerpo"]))) for x, y in ambos if x["cuerpo"] != y["cuerpo"])
    guardar("prueba_acuerdo_transcripcion_confusiones.csv", ["cuerpo_a", "cuerpo_b", "veces"], [[*k, v] for k, v in sorted(conf.items(), key=lambda t: (-t[1], t[0]))])
    distintos = []
    for m, f in MEDIDAS.items():
        n = Counter(f(x) for x, y in ambos if f(x) == f(y))
        distintos.append([m, sum(n.values()), len(n), sum(v >= 2 for v in n.values()), sum(v >= 5 for v in n.values())])
    guardar("prueba_acuerdo_transcripcion_distintos.csv", ["medida", "signos_en_que_coinciden", "tipos", "tipos_con_2_o_mas", "tipos_con_5_o_mas"], distintos)
    forma, cuerpo, puntos = (medido[m] for m in ("forma (cuerpo y cola)", "cuerpo", "puntos"))
    veredicto = {"P1": 0.60 <= forma < UMBRAL, "P2": cuerpo >= 0.70, "P3": puntos < cuerpo, "P4": distintos[1][3] > 28,
                 "llega_al_umbral": forma >= UMBRAL}
    (RES / "prueba_acuerdo_transcripcion_veredicto.json").write_text(json.dumps(veredicto, indent=1) + "\n", encoding="utf-8")
    for f in filas + dudas + distintos:
        print(*f, sep=" | ")
    print(conf.most_common(12))
    print(veredicto)


{"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
