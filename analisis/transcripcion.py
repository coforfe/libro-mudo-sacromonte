"""Funciones comunes para trabajar con las transcripciones: leerlas, emparejar dos lecturas y medir su acuerdo.

No se ejecuta solo. Los scripts de las pruebas 2 en adelante lo cargan. `emparejar` y `acuerdo` son las mismas funciones de
`prueba_acuerdo_transcripcion.py`, que no se toca porque está sellado con la prueba 1.
"""
import csv
import sys
import unicodedata

import numpy as np

MAX_DX, HUECO, DISTINTO = 45, 0.6, 0.3
MEDIDAS = {
    "cuerpo": lambda s: s["cuerpo"],
    "forma (cuerpo y cola)": lambda s: (s["cuerpo"], s["cola"]),
    "puntos": lambda s: (s["arriba"], s["abajo"]),
    "todo (forma y puntos)": lambda s: (s["cuerpo"], s["cola"], s["arriba"], s["abajo"]),
}
FORMA = "forma (cuerpo y cola)"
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


def pares_por_renglon(ra, rb):
    """{renglón: [(signo de a, signo de b)]}, con None donde solo lo ve una lectura."""
    return {r: [(ra[r][i] if i is not None else None, rb[r][j] if j is not None else None)
                for i, j in emparejar(ra.get(r, []), rb.get(r, []))] for r in sorted(set(ra) | set(rb))}


def acuerdo(ra, rb):
    """Devuelve los pares y, por medida, aciertos / (pares + signos que solo ve una lectura)."""
    pares = [p for r in pares_por_renglon(ra, rb).values() for p in r]
    ambos = [(x, y) for x, y in pares if x and y]
    return pares, {m: sum(f(x) == f(y) for x, y in ambos) / len(pares) for m, f in MEDIDAS.items()}


def barajar(ra, rng):
    """Mismas posiciones, códigos repartidos al azar entre todos los signos."""
    todos = [s for r in sorted(ra) for s in ra[r]]
    nuevos = iter([{**todos[k], "x": s["x"]} for s, k in zip(todos, rng.permutation(len(todos)))])
    return {r: [next(nuevos) for _ in ra[r]] for r in sorted(ra)}


def leer(ruta, cara, cuerpos=CUERPOS):
    out = {}
    with ruta.open(newline="", encoding="utf-8") as h:
        for f in csv.DictReader(h):
            if f["cara"] != cara or f["cuerpo"] not in cuerpos or f["cola"] not in COLAS:
                sys.exit(f"{ruta.name}: fila con códigos fuera del protocolo: {f}")
            out.setdefault(int(f["renglon"]), []).append(
                {"x": int(f["x"]), "cuerpo": f["cuerpo"], "cola": f["cola"], "arriba": int(f["arriba"]), "abajo": int(f["abajo"]),
                 "duda": int(f["duda"])})
    for r in out:
        out[r].sort(key=lambda s: s["x"])
    return out


def guardar(ruta, cabecera, filas):
    with ruta.open("w", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        w.writerow(cabecera)
        w.writerows(filas)


# ---- Textos de comparación, por palabras ----
def palabras_arabe(raiz):
    """Palabras de la Rihla de Ibn Battuta, solo letras (sin vocales ni alargamiento)."""
    t = (raiz / "datos/referencia/openiti_ar_ibnbattuta_rihla.txt").read_text(encoding="utf-8").split("#META#Header#End#")[-1]
    t = "".join(c for c in t if not unicodedata.combining(c) and c != "\u0640")
    limpias = ("".join(c if "\u0621" <= c <= "\u064a" else " " for c in p).split() for p in t.split())
    return [p for trozos in limpias for p in trozos]


def palabras_castellano(raiz):
    t = (raiz / "datos/referencia/pg2000_es_quijote.txt").read_text(encoding="utf-8")
    t = unicodedata.normalize("NFD", t[t.index("En un lugar de la Mancha"):t.rindex("*** END")].lower())
    return "".join(c if "a" <= c <= "z" else "" if unicodedata.combining(c) else " " for c in t).split()


NO_UNEN = set("اأإآٱدذرزوؤةىء")     # letras que no se unen a la siguiente (ة y ى solo van al final; ء va suelta)


def formas_arabes(palabras):
    """Cada letra con su forma según la posición: a(islada), i(nicial), m(edial), f(inal)."""
    out = []
    for p in palabras:
        for k, c in enumerate(p):
            antes = k > 0 and p[k - 1] not in NO_UNEN and c != "ء"
            despues = k < len(p) - 1 and c not in NO_UNEN and p[k + 1] != "ء"
            out.append(c + ("m" if antes and despues else "f" if antes else "i" if despues else "a"))
    return out
