"""Prueba 63: ¿elegía palabras que cupieran al final del renglón?

Uso:
  python3 -I analisis/prueba_caben.py . calibrar     # solo textos de la receta
  python3 -I analisis/prueba_caben.py . comprobar

Quien copia un texto no puede elegir la palabra que toca; quien inventa, sí. La receta se escribe de tres maneras, en renglones con el sitio de los del libro: palabras enteras sin elegir,
palabras enteras eligiendo entre las recientes una que quepa cuando la que toca no cabe, y partiendo palabras. Se miden el sitio que sobra, los cortes y las parejas en la unión de los renglones
(prueba 62), y si los trozos de los bordes se repiten en la cara más que los de dentro. Una regla vota entre las tres.
"""
import csv
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270063
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_partidas as par62  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from secuencias import con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

aju, mas, mod, pr = par62.aju, par62.mas, par62.mod, par62.pr
RES, BASE, TEXTOS = ROOT / "resultados", "prueba_caben", 120
CASOS = ("palabras enteras, sin elegir", "palabras enteras, eligiendo la que cabe", "partiendo palabras")
MEDIDAS = ("corte en la unión, el menor", "pareja de la unión, la mejor", "desviación del sitio sobrante", *(f"trozos de {n} del borde que se repiten, {q} lado" for n in (2, 3) for q in ("mejor", "peor")))


def eligiendo(palabras, rs, resto, memoria, rng):
    """(renglones, sitio sobrante): si la palabra que toca no cabe, se pone una reciente que quepa, y la que tocaba pasa al renglón siguiente."""
    w, pend, dichas, filas, s = iter(palabras), None, [], [], []
    ancho = lambda n: float(np.exp(resto[rng.integers(0, len(resto), n)]).sum())  # noqa: E731
    for r in rs:
        libre, f = len(r) + 1.0, []
        while True:
            u = pend if pend is not None else list(next(w))
            pend, a = None, ancho(len(u))
            if a > libre:
                pend = u
                while libre > 1:
                    op = [v for v in dichas[-memoria:] if len(v) < libre]
                    if not op:
                        break
                    v = op[int(rng.integers(len(op)))]
                    a = ancho(len(v))
                    if a > libre:
                        break
                    f, libre = f + v, libre - a
                    dichas.append(v)
                break
            f, libre = f + u, libre - a
            dichas.append(u)
        filas.append(f), s.append(libre)
    return filas, s


def bordes(caras):
    """Por largo (2 y 3): parte de los trozos del borde que salen en otro sitio de la cara, menos la de los de dentro; el lado que más y el que menos."""
    out = []
    for n in (2, 3):
        lados, dentro = ([], []), []
        for rs in caras:
            N = Counter(tuple(r[i:i + n]) for r in rs for i in range(len(r) - n + 1) if None not in r[i:i + n])
            for r in rs:
                for i in range(len(r) - n + 1):
                    g = tuple(r[i:i + n])
                    if None not in g:
                        (lados[0] if i == 0 else lados[1] if i == len(r) - n else dentro).append(N[g] > 1)
        v = [float(np.mean(x) - np.mean(dentro)) for x in lados]
        out += [max(v), min(v)]
    return out


def control(t):
    caras_rs, d, resto, par, caso, i = t
    rng = np.random.default_rng([SEED, caso, i])
    formas, p, _ = pr.datos(d)
    ws = mod.ren.receta_enteras.palabras(par, [sum(map(len, rs)) + 60 for rs in caras_rs], p, rng)
    if caso == 1:
        memoria = int(np.exp(dict(zip(mod.ren.receta_enteras.receta.NOMBRES, par))["memoria"]))
        P = [eligiendo(w, rs, resto, memoria, rng) for w, rs in zip(ws, caras_rs)]
    else:
        q = 0 if caso == 0 else float(rng.uniform(.3, 1))
        P = [par62.colocar(w, rs, resto, q, rng)[:2] for w, rs in zip(ws, caras_rs)]
    caras = [[[formas[a] for a in f] for f in c] for c, _ in P]
    # Uno de los bordes se lee peor, como en la prueba 60
    plano = np.empty(sum(len(f) for c in caras for f in c), dtype=object)
    plano[:] = [s for c in caras for f in c for s in f]
    mal = [a >= len(f) - 2 if i % 4 < 2 else a < 2 for c in caras for f in c for a in range(len(f))]
    y, peor, k, hueco, out = con_errores(plano, rng, 0.10), con_errores(plano, rng, 0.20), 0, np.mean([s is None for c in caras_rs for r in c for s in r]), []
    for c in caras:
        cara = []
        for f in c:
            g = [None if rng.random() < hueco * (1 + mal[k + a]) else (peor if mal[k + a] else y)[k + a] for a in range(len(f))]
            k += len(f)
            cara.append(g[::-1] if i % 2 else g)
        out.append(cara)
    # Colocar los renglones a ojo hace variar algo más el sobrante
    s = float(np.hypot(par62.desviacion([s for _, s in P])[0], rng.uniform(0, 0.5)))
    return [*par62.escrito(out, rng), s, *bordes(out)]


def calibrar():
    caras_rs, d, A, rs = mas.libro(), pr.libro(), mod.ren.ajustados.ajustes()[0], aju.renglones()
    resto = aju.espacios(rs)[2]
    with ProcessPoolExecutor(10) as ex:
        X = np.array(list(ex.map(control, [(caras_rs, d, resto, A[i], c, i) for c in range(3) for i in range(TEXTOS)], chunksize=2)))
    g = np.repeat(range(3), TEXTOS)
    guardar(RES / f"{BASE}_controles.csv", ["control", *MEDIDAS], [[CASOS[j], *(round(float(v), 4) for v in x)] for j, x in zip(g, X)])
    votos = {}
    for n, col in (("todas", list(range(7))), ("sin el sobrante", [0, 1, 3, 4, 5, 6])):
        v = np.zeros(len(X), int)
        for k in range(5):
            dentro = np.tile(np.arange(TEXTOS) % 5 != k, 3)
            v[~dentro] = regla(X[dentro][:, col], g[dentro])(X[~dentro][:, col]).argmax(1)
        votos[n] = v
    filas = [[c, TEXTOS, *(" a ".join(f"{u:.2f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for q in range(7)), *(round(float((votos[n][g == j] == j).mean()), 2) for n in votos)] for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "textos", *MEDIDAS, "la regla acierta", "acierta sin el sobrante"], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 63, "semilla": SEED,
        "medida_principal": "voto de una regla entre las tres maneras de acabar el renglón, con siete medidas",
        "acierto_en_controles": {f[0]: f[9] for f in filas}, "acierto_sin_el_sobrante": {f[0]: f[10] for f in filas},
        "predicciones": {
            "P1": "la regla da más voto a elegir la que cabe que a las otras dos",
            "P2": "sin mirar el sobrante, da menos voto a partir palabras que a las palabras enteras sin elegir",
            "P3": "en alguno de los dos bordes, los trozos de dos signos se repiten más que dentro: la medida del lado mejor es mayor que 0",
        },
        "que_la_refutaria": "que los trozos de los bordes sean como los de dentro y gane partir palabras",
        "limite_conocido": "solo se prueba con la receta; quien copia un texto real no puede elegir la palabra, pero sí abreviarla o apretar los signos",
        "ya_visto": "del libro, las medidas de las pruebas 47, 50, 61 y 62; no la de los trozos de los bordes",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    X, g = np.array([[float(v) for v in f[1:]] for f in F]), np.array([CASOS.index(f[0]) for f in F])
    with ProcessPoolExecutor(8) as ex:
        V = np.median(np.array(list(ex.map(par62.medir_libro, range(par62.SORTEOS)))), axis=0)
    x = np.array([*V, aju.sobrante(aju.renglones()), *bordes(mas.libro())])
    s = [0, 1, 3, 4, 5, 6]
    voto, sin = regla(X, g)(x)[0], regla(X[:, s], g)(x[s])[0]
    guardar(RES / f"{BASE}.csv", ["medida", "libro", *CASOS], [[m, round(float(x[q]), 3), *(" a ".join(f"{u:.2f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for j in range(3))] for q, m in enumerate(MEDIDAS)])
    lejos = mod.ren.lejos
    cabe = [float((lejos(X[g == j], X[g == j]) >= lejos(X[g == j], x)[0]).mean()) for j in range(3)]
    votos = [[c, *(round(float(v), 3) for v in f)] for c, *f in zip(CASOS, voto, sin, cabe)]
    guardar(RES / f"{BASE}_votos.csv", ["manera", "voto", "voto sin el sobrante", "textos tan raros como el libro"], votos)
    ver = {"P1": int(voto.argmax()) == 1, "P2": bool(sin[2] < sin[0]), "P3": bool(x[3] > 0)}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print((RES / f"{BASE}.csv").read_text())
    for f in votos:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
