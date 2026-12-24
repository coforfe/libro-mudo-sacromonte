"""Prueba 69: ¿hay orden más allá de la palabra?

Uso:
  python3 -I analisis/prueba_otra_palabra.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_otra_palabra.py . comprobar

En una lengua unas palabras van delante de otras: el artículo, del nombre. Al inventar, el orden entre palabras no importa. Se toman las parejas de signos del mismo renglón separadas por 6 a 14 sitios, que ya
son de palabras distintas, y se mira si A sale antes que B más veces que B antes que A. El azar se hace dando la vuelta a renglones enteros, que conserva qué signos van juntos y a qué
distancia. Se mide con signos sueltos y con parejas de signos seguidos. Controles: textos reales con frases que se repiten y
sin ellas, los mismos con las palabras en otro orden, y la receta.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270069
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import textos_renglones as tr  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS, VECES = ROOT / "resultados", "prueba_otra_palabra", 150, 1000
CASOS = ("receta que repite sin cambiar", "texto real con las palabras en otro orden", "texto real con frases repetidas", "texto real sin frases repetidas")
MEDIDAS = ("signos sueltos", "parejas de signos")
CERCA, LEJOS = 6, 14


def medir(caras, rng, veces=VECES):
    """[(z, p)] por medida."""
    rs, out = [r for c in caras for r in c], []
    for n in (1, 2):
        g = [[None if None in r[i:i + n] else tuple(r[i:i + n]) for i in range(len(r) - n + 1)] for r in rs]
        tabla = {s: i for i, s in enumerate(sorted({s for r in g for s in r if s is not None}, key=str))}
        k = len(tabla)
        a, b, de = np.array([(tabla[r[i]], tabla[r[j]], q) for q, r in enumerate(g) for i in range(len(r)) if r[i] is not None for j in range(i + CERCA + n - 1, min(len(r), i + LEJOS + n)) if r[j] is not None]).T
        # Por cada pareja sin orden, cuántas veces más sale en un sentido que en el otro, renglón a renglón
        u = np.unique(np.minimum(a, b) * k + np.maximum(a, b), return_inverse=True)[1]
        D = np.zeros((len(rs), u.max() + 1), np.float32)
        np.add.at(D, (de, u), np.sign(b - a))
        peso = 1 / (np.bincount(u) + 2.0)
        real = float((D.sum(0) ** 2 * peso).sum())
        nulo = ((rng.choice([-1, 1], (veces, len(rs))).astype(np.float32) @ D) ** 2 @ peso)
        out.append((float((real - nulo.mean()) / nulo.std()), float((1 + (nulo >= real).sum()) / (veces + 1))))
    return out


def control(t):
    if t[3] == 3:
        t = (*t[:2], [*t[2][:4], 0.0, *t[2][5:]], *t[3:])      # nunca una frase de las que se repiten
    return medir(tr.texto(t, SEED, barajar=t[3] == 1), np.random.default_rng([SEED, 9, t[3], t[4]]), 300)


def calibrar():
    with ProcessPoolExecutor(6) as ex:
        X = np.array(list(ex.map(control, tr.tareas(tr.libro(), TEXTOS, (0, 1, 2, 3)), chunksize=5))).reshape(4, TEXTOS, 2, 2)
    guardar(RES / f"{BASE}_controles.csv", ["control", *(f"z: {m}" for m in MEDIDAS)], [[CASOS[j], *(round(float(v), 3) for v in f[:, 0])] for j in range(4) for f in X[j]])
    filas = [[c, m, TEXTOS, " a ".join(f"{u:.2f}" for u in np.percentile(X[j, :, q, 0], [5, 50, 95])), round(float((X[j, :, q, 1] <= .05).mean()), 2)] for j, c in enumerate(CASOS) for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "medida", "textos", "z", "p de 0.05 o menos"], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 69, "semilla": SEED,
        "medida_principal": "si los signos separados por 6 a 14 sitios tienen un orden preferido, frente a dar la vuelta a renglones enteros al azar",
        "detectado_en_controles": {f"{f[0]}: {f[1]}": f[4] for f in filas},
        "predicciones": {
            "P1": "con signos sueltos no se ve un orden: p de más de 0.05",
            "P2": "con parejas de signos tampoco: p de más de 0.05",
            "P3": "la z de las parejas de signos es menor que la de la mitad de los textos reales sin barajar, con frases repetidas y sin ellas",
        },
        "que_la_refutaria": "que se vea un orden entre signos que están en palabras distintas",
        "limite_conocido": "los controles dicen que con este tamaño solo se ven frases que se repiten; el orden normal entre palabras de una lengua se escapa casi siempre, así que no ver nada no va contra una lengua",
        "ya_visto": "las pruebas 4, 28 y 41, sobre signos vecinos y sobre lo que se repite cerca; nunca el orden a esta distancia",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    X, L = {c: np.array([[float(v) for v in f[1:]] for f in F if f[0] == c]) for c in CASOS}, tr.libro()
    filas = []
    for n, x in (("once caras", L), ("sin 3b", L[1:])):
        for q, (m, (z, p)) in enumerate(zip(MEDIDAS, medir(x, np.random.default_rng(SEED), 5000))):
            filas.append([n, m, round(z, 2), round(p, 4), *(round(float((X[c][:, q] >= z).mean()), 3) for c in CASOS)])
            print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}.csv", ["caras", "medida", "z", "p", *(f"textos con z igual o mayor: {c}" for c in CASOS)], filas)
    ver = {"P1": filas[0][3] > .05, "P2": filas[1][3] > .05, "P3": min(filas[1][6:]) > .5}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
