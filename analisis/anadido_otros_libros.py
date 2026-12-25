"""Añadido a la prueba 94, hecho después de comprobarla y sin predicción: ¿en qué se apartan del Libro Mudo los signos del sello y del libro 16?

Uso:
  python3 -I analisis/anadido_otros_libros.py .

Con las mismas lecturas: sorpresa contando cuerpo y cola, solo el cuerpo, o quitando los pares de marcas sueltas (SP y OB); parte de cada clase
de cuerpo; y colas. Las formas que más separan van en otra tabla.
"""
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_letra_legible as leg  # noqa: E402
import prueba_otros_libros as p94  # noqa: E402


def sorpresa_cuerpo(sig, u):
    c = Counter()
    for (cu, co), v in u.items():
        c[cu] += v
    n = sum(c.values()) + .5 * len(leg.TODOS)
    return float(np.mean([-math.log2((c[s["cuerpo"]] + .5) / n) for s in sig]))


def main():
    lei, A = p94.leidas(("mudo", "legible", "sello 18", "libro 16")), p94.tramos()
    grupos = {"tramos del Libro Mudo": [[s for k, v in sorted(lei.items()) if k[0] == "mudo" for s in v[i]] for i in range(4)],
              "sello del libro 18": [[s for k, v in sorted(lei.items()) if k[0] == "sello 18" for s in v[i]] for i in range(4)],
              "pasaje mudo del libro 16": [[s for t in ("línea 1", "línea 2") for s in lei["libro 16", t][i] if p94.tipo_en(A, t, s["x"]) == "muda" or (t == "línea 2" and s["x"] > p94.MITAD and p94.tipo_en(A, t, s["x"]) == "dudoso")] for i in range(4)],
              "letra legible del libro 16": [[s for k, v in sorted(lei.items()) if k[0] == "legible" for s in v[i]] for i in range(4)]}
    u, sueltos = leg.referencia()[0], ("SP", "OB")
    N = sum(u.values())
    filas, cu = [], {}
    for g, v in grupos.items():
        sin = [[s for s in x if s["cuerpo"] not in sueltos] for x in v]
        m = lambda f, w: round(float(np.mean([f(x) for x in w])), 3)
        filas.append([g, m(len, v), m(lambda x: leg.medidas(x)[2], v), m(lambda x: leg.medidas(x)[2], sin), m(lambda x: sorpresa_cuerpo(x, u), sin), m(lambda x: np.mean([s["cuerpo"] in sueltos for s in x]), v),
                      m(lambda x: np.mean([s["cuerpo"] in leg.CON_BARRA for s in x]), sin), m(lambda x: np.mean([s["cola"] != "0" for s in x]), sin), m(lambda x: np.mean([s["arriba"] for s in x]), sin), m(lambda x: np.mean([s["abajo"] for s in x]), sin)])
        c = Counter(s["cuerpo"] for x in v for s in x)
        cu[g] = {k: c[k] / sum(c.values()) for k in leg.TODOS}
    cab = ["qué se lee", "signos por lector", "sorpresa", "sorpresa sin marcas sueltas", "sorpresa solo del cuerpo, sin marcas sueltas", "parte de pares de marcas sueltas", "con barra, sin marcas sueltas", "con cola", "puntos encima", "puntos debajo"]
    leg.guardar(leg.RES / "prueba_otros_libros_comparacion.csv", cab, filas)
    for f in filas:
        print(*f, sep=" | ")
    # ¿Cuántos trozos del Libro Mudo con el largo del pasaje del libro 16 (en dos partes) tienen de 20 a 24 signos?
    L = leg.lineas()
    partes = [(1480 - 85) / 3288 * 1500, (3490 - 3150) / 3288 * 1500]      # en píxeles de la foto a 1.500, ya al tamaño del Libro Mudo
    rng, n = np.random.default_rng(p94.SEED), []
    cara = {c: p94.escala_x(c) for c in sorted(leg.CARAS)}
    ren = [(c, r, [s["x"] / cara[c] for s in v], L[c, r][2] - L[c, r][0]) for c in sorted(leg.CARAS) for r, v in sorted(leg.lecturas(c, 1).items()) if len(v) >= 25 and L[c, r][2] - L[c, r][0] >= 900]
    for _ in range(10000):
        t = 0
        for largo in partes:
            c, r, xs, w = ren[rng.integers(len(ren))]
            x0 = rng.uniform(20, w - largo - 20)
            t += sum(x0 <= x <= x0 + largo for x in xs)
        n.append(t)
    n = np.array(n)
    azar = [[round(float(np.mean(n)), 1), int(np.percentile(n, 5)), int(np.percentile(n, 95)), round(float(np.mean((n >= 20) & (n <= 24))), 3), round(float(np.mean(n == 22)), 3)]]
    leg.guardar(leg.RES / "prueba_otros_libros_azar22.csv", ["media de signos en trozos del Libro Mudo de ese largo", "percentil 5", "percentil 95", "parte con 20 a 24", "parte con 22 justos"], azar)
    print("trozos de ese largo:", azar)
    # Las marcas sueltas del sello: cuántos signos hay entre una y la siguiente
    g = Counter()
    for k, v in sorted(lei.items()):
        if k[0] == "sello 18":
            for x in v:
                m = [i for i, s in enumerate(x) if s["cuerpo"] in sueltos]
                g.update(b - a - 1 for a, b in zip(m, m[1:]))
    leg.guardar(leg.RES / "prueba_otros_libros_marcas.csv", ["signos entre dos marcas sueltas seguidas del sello", "veces, cuatro lectores"], sorted(g.items()))
    print("signos entre marcas:", sorted(g.items()))
    libro = Counter()
    for (a, b), v in u.items():
        libro[a] += v / N
    tabla = [[k, *(round(q, 3) for q in (libro[k], *(cu[g][k] for g in grupos)))] for k in leg.TODOS]
    leg.guardar(leg.RES / "prueba_otros_libros_cuerpos.csv", ["cuerpo", "en todo el Libro Mudo", *grupos], tabla)
    for f in tabla:
        print(*f, sep=" | ")


if __name__ == "__main__":
    main()
