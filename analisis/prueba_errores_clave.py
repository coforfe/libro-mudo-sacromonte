"""Prueba 17: ¿cuántos errores de lectura aguanta la prueba de la clave (la 16)?

Uso:
  python3 -I analisis/prueba_errores_clave.py . calibrar     # predicción, sin medir nada
  python3 -I analisis/prueba_errores_clave.py . comprobar

Escribe textos reales con una clave sencilla, les mete cada vez más errores y cuenta cuántos siguen pasando el umbral de la prueba 16. Los
errores son de dos clases: al azar, o siempre entre las mismas parejas de signos. Después estima cuántos errores hay en los signos usados del
libro: en qué parte de ellos lee otra cosa un lector de otro modelo.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270017
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_clave as pc  # noqa: E402
from orden import codificar  # noqa: E402
from secuencias import como_el_trazado  # noqa: E402
from transcripcion import CUERPOS, FORMA, MEDIDAS, guardar, leer, pares_por_renglon  # noqa: E402

RES = ROOT / "resultados"
TASAS, CLASES, MODOS, TEXTOS = (0.0, 0.1, 0.2, 0.3, 0.4), ("al azar", "entre las mismas parejas"), ("un signo por letra", "dos signos por letra"), 16


def umbrales():
    with (RES / "prueba_clave_controles.csv").open(encoding="utf-8") as h:
        return {f["lengua"]: float(f["ventaja_maxima"]) for f in csv.DictReader(h) if f["texto"] == "negativos"}


def errar(x, tasa, clase, rng):
    """Cambia una parte de los signos: por otro cualquiera del texto, o por la pareja fija de cada signo."""
    malo = rng.random(len(x)) < tasa
    if clase == "al azar":
        return np.where(malo, rng.permutation(x), x)
    k = x.max() + 1
    n, pareja = np.bincount(x, minlength=k), np.arange(k)
    o = np.argsort(-n + rng.random(k) * 0.5 * n)      # parejas de frecuencia parecida
    for a, b in zip(o[::2], o[1::2]):
        pareja[a], pareja[b] = b, a
    return np.where(malo, pareja[x], x)


def uno(t):
    r1, r2, l, texto, modo, tasa, clase, i = t
    rng, s = np.random.default_rng([SEED, i]), pc.lenguas()[l][2][texto]
    n1, n2 = sum(map(len, r1)), sum(map(len, r2))
    j = int(rng.integers(0, len(s) - n1 - n2))
    x = codificar([(c, int(rng.integers(2)) if modo.startswith("dos") else 0) for c in s[j:j + n1 + n2]])[0]
    y = errar(x, tasa, clase, rng)
    return pc.ajustar(como_el_trazado(y[:n1], r1), como_el_trazado(y[n1:], r2), l, i)[0][0]


def calibrar():
    pred = {
        "prueba": 17, "semilla": SEED,
        "medida_principal": "parte de los textos con clave que pasan el umbral de la prueba 16, según los errores de lectura",
        "predicciones": {
            "P1": "con un signo por letra y un 10 % de errores al azar se detecta el 90 % o más, en las cuatro lenguas y en todos los textos",
            "P2": "con un 20 % al azar, todavía el 80 % o más",
            "P3": "los errores entre las mismas parejas hacen menos daño que los errores al azar con la misma tasa",
            "P4": "en los signos usados del libro, el lector de otro modelo lee otra forma en menos del 15 %",
        },
        "que_la_refutaria": "que la detección caiga por debajo del 80 % con los errores que se estiman en el libro: la prueba 16 no serviría",
        "limite_conocido": "un error que cometan todos los lectores de los dos modelos no se ve en esta estimación",
        "ya_visto": "la detección con un 5 % de errores al azar (prueba 16) y el acuerdo del otro modelo: 79 % en todos los signos, 92 % en los que nadie duda (prueba 2)",
    }
    (RES / "prueba_errores_clave_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def error_del_libro():
    """En los signos en que coinciden las dos lecturas de 3b y 8a, parte en que el otro modelo lee otra cosa, y parte que no ve."""
    f, filas = MEDIDAS[FORMA], []
    for c, archivos in (("3b", ["prueba_otros_lectores_3b_sonnet1.csv"]), ("8a", ["prueba_otros_lectores_8a_sonnet1.csv", "prueba_otros_lectores_8a_sonnet2.csv"])):
        a, b = (leer(RES / f"prueba_acuerdo_transcripcion_{c}_pasada{p}.csv", c) for p in (1, 2))
        usados = {r: [x for x, y in ps if x and y and f(x) == f(y)] for r, ps in pares_por_renglon(a, b).items()}
        for g in archivos:
            pares = [p for ps in pares_por_renglon(usados, leer(RES / g, c)).values() for p in ps if p[0]]
            ve = [(x, y) for x, y in pares if y]
            filas.append([c, g.split("_")[-1][:-4], len(pares), len(pares) - len(ve), round(sum(f(x) != f(y) for x, y in ve) / len(ve), 3)])
    return filas


def comprobar():
    libro = error_del_libro()
    guardar(RES / "prueba_errores_clave_libro.csv", ["cara", "lector", "signos_usados", "no_vistos_por_el_otro_modelo", "leidos_de_otra_forma"], libro)
    r1, r2 = (pc.renglones(c, "forma") for c in (pc.BUSCA, pc.MIDE))
    casos = [(l, x, m, e, c) for l in pc.LENGUAS for x in pc.lenguas()[l][2] for m in MODOS for c in CLASES for e in TASAS]
    t = [(r1, r2, *q, 100 * k + i) for k, q in enumerate(casos) for i in range(TEXTOS)]
    with ProcessPoolExecutor(8) as ex:
        v = np.array(list(ex.map(uno, t, chunksize=8))).reshape(len(casos), TEXTOS)
    u, filas, d = umbrales(), [], {}
    for q, g in zip(casos, v):
        d[q] = float((g > u[q[0]]).mean())
        filas.append([*q, TEXTOS, round(float(np.median(g)), 3), round(d[q], 3)])
    guardar(RES / "prueba_errores_clave.csv", ["lengua", "texto", "modo", "errores", "clase_de_error", "textos", "ventaja_mediana", "detectados"], filas)
    m = {(o, c, e): (min(w), float(np.mean(w))) for o in MODOS for c in CLASES for e in TASAS for w in [[d[q] for q in casos if q[2:] == (o, e, c)]]}
    un, az, pa = MODOS[0], *CLASES
    peor = max(f[4] for f in libro)
    ver = {"P1": m[un, az, 0.1][0] >= 0.9, "P2": m[un, az, 0.2][0] >= 0.8, "P3": sum(m[un, pa, e][1] for e in TASAS) > sum(m[un, az, e][1] for e in TASAS), "P4": peor < 0.15, "error_estimado_maximo": peor}
    (RES / "prueba_errores_clave_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for k, w in m.items():
        print(*k, "| mínimo", round(w[0], 2), "| media", round(w[1], 2))
    print(*libro, ver, sep="\n")


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
