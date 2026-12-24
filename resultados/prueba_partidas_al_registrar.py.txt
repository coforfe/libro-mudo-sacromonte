"""Prueba 62: ¿qué parte de los renglones parte una palabra?

Uso:
  python3 -I analisis/prueba_partidas.py . calibrar     # solo textos de los dos modelos
  python3 -I analisis/prueba_partidas.py . comprobar

La prueba 47 dice que los renglones acaban en final de palabra; la 61, que al final sobra menos sitio del que dejarían palabras enteras. Se escriben textos de los dos modelos ajustados al
libro (receta y textos reales) en renglones con el sitio de los del libro. Se copian palabras mientras caben; cuando una no cabe, con probabilidad q se parte y si no se deja el hueco.
En cada texto se miden las dos cosas a la vez, y se busca qué q da lo que se ve en el libro.
"""
import csv
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270062
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_ajuste_espacio as aju  # noqa: E402
import prueba_mas_alla as mas  # noqa: E402
import prueba_modelos_renglones as mod  # noqa: E402
import prueba_sentido_union as uni  # noqa: E402
from secuencias import con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

pr, RES, BASE, TEXTOS, SORTEOS = mod.pr, ROOT / "resultados", "prueba_partidas", 320, 40
CASOS = ("receta que repite sin cambiar", "texto real con frases repetidas")
MEDIDAS = ("corte en la unión, el menor de los dos sentidos", "pareja de la unión, la mejor de los dos sentidos", "desviación del sitio sobrante")
BANDAS = ((0, .2), (.2, .4), (.4, .6), (.6, .8), (.8, 1))


def colocar(palabras, rs, resto, q, rng):
    """(renglones, sitio sobrante, palabra partida al final) de una cara."""
    w, pend, filas, s, partidos = iter(palabras), None, [], [], []
    ancho = lambda n: np.exp(resto[rng.integers(0, len(resto), n)])  # noqa: E731
    for r in rs:
        libre, f, partido = len(r) + 1.0, [], False
        while True:
            u = pend if pend is not None else list(next(w))
            pend, a = None, ancho(len(u))
            if a.sum() <= libre:
                f += u
                libre -= a.sum()
                continue
            k = int((np.cumsum(a) <= libre).sum())
            if k and (rng.random() < q or not f):
                f += u[:k]
                libre -= a[:k].sum()
                pend, partido = u[k:], True
            else:
                pend = u
            break
        filas.append(f), s.append(libre), partidos.append(partido)
    return filas, s, partidos


def poner_signos(caras, par, d, rng):
    """Letras a signos del libro, con el reparto de prueba_modelos_renglones.escribir_real."""
    v = [s[0] for rs in d.values() for r in rs for s in r if s]
    signos, n = np.unique(v, return_counts=True)
    u, m = np.unique([c for rs in caras for r in rs for c in r], return_counts=True)
    falta, de = m / m.sum(), {c: [] for c in u}
    for q in np.argsort(-n * np.exp(0.3 * rng.normal(size=len(n)))):
        vacias = [j for j, c in enumerate(u) if not de[c]]
        j = max(vacias, key=lambda a: falta[a]) if vacias and rng.random() < 0.5 else int(np.argmax(falta))
        de[u[j]].append(q)
        falta[j] -= n[q] / n.sum()
    peso = {}
    for c in u:
        de[c] = de[c] or [int(np.argmax(n))]
        peso[c] = n[de[c]] / n[de[c]].sum()
    fijo, out = {}, []
    for rs in caras:
        antes, cara = "", []
        for r in rs:
            f = []
            for c in r:
                nuevo = lambda: de[c][int(rng.choice(len(de[c]), p=peso[c]))]  # noqa: B023, E731
                f.append(str(signos[fijo.setdefault((antes, c), nuevo()) if rng.random() < par[2] else nuevo()]))
                antes = c
            cara.append(f)
        out.append(cara)
    return out


def desviacion(s):
    """Como prueba_ajuste_espacio.sobrante: quitando la media de cada cara. Con todos los renglones y sin el primero ni el último de cada cara."""
    return [float(np.concatenate([np.array(v) - np.mean(v) for v in w]).std()) for w in (s, [x[1:-1] for x in s])]


def escrito(caras, rng):
    rs = [r for c in caras for r in c]
    z = uni.parejas(caras, rng)
    return [min(uni.corte(rs, rng), uni.corte([r[::-1] for r in rs], rng)), max(z[0][0], z[1][0])]


def control(t):
    caras_rs, d, resto, par, caso, i = t
    rng = np.random.default_rng([SEED, caso, i])
    q = (i + rng.random()) / TEXTOS
    largos = [sum(map(len, rs)) + 60 for rs in caras_rs]
    if caso == 0:
        formas, p, _ = pr.datos(d)
        ws = mod.ren.receta_enteras.palabras(par, largos, p, rng)
    else:
        ws = mod.reales(par, largos, rng)
    P = [colocar(w, rs, resto, q, rng) for w, rs in zip(ws, caras_rs)]
    caras = [[[formas[a] for a in f] for f in c] for c, _, _ in P] if caso == 0 else poner_signos([c for c, _, _ in P], par, d, rng)
    plano = np.empty(sum(len(f) for c in caras for f in c), dtype=object)
    plano[:] = [s for c in caras for f in c for s in f]
    y, k, hueco, out = con_errores(plano, rng, 0.10), 0, np.mean([s is None for c in caras_rs for r in c for s in r]), []
    for c in caras:
        cara = []
        for f in c:
            g = [None if rng.random() < hueco else y[k + a] for a in range(len(f))]
            k += len(f)
            cara.append(g[::-1] if i % 2 else g)
        out.append(cara)
    return [q, float(np.mean([v for _, _, b in P for v in b])), *escrito(out, rng), *desviacion([s for _, s, _ in P])]


def cercanos(X, v, k=60):
    """Los k textos más parecidos en las dos medidas de la escritura."""
    return np.argsort((((X[:, 2:4] - v) / X[:, 2:4].std(0)) ** 2).sum(1))[:k]


def calibrar():
    t0 = time.time()
    caras_rs, d, A, rs = mas.libro(), pr.libro(), mod.ren.ajustados.ajustes(), aju.renglones()
    resto = aju.espacios(rs)[2]
    with ProcessPoolExecutor(10) as ex:
        X = np.array(list(ex.map(control, [(caras_rs, d, resto, A[2 * c][i % len(A[0])], c, i) for c in range(2) for i in range(TEXTOS)], chunksize=2))).reshape(2, TEXTOS, 6)
    guardar(RES / f"{BASE}_controles.csv", ["modelo", "q", "renglones partidos", *MEDIDAS, "la misma sin el primer y el último renglón"], [[CASOS[c], *(round(float(v), 4) for v in f)] for c in range(2) for f in X[c]])
    filas = []
    for c in range(2):
        for a, b in BANDAS:
            m = (X[c][:, 0] >= a) & (X[c][:, 0] < b)
            filas.append([CASOS[c], f"{a} a {b}", int(m.sum()), *(" a ".join(f"{u:.2f}" for u in np.percentile(X[c][m][:, q], [5, 50, 95])) for q in range(1, 6))])
            print(*filas[-1], sep=" | ")
    # Recuperación: con un texto como si fuera el libro, ¿acierta la mediana de los más parecidos?
    Y, err, dentro = np.concatenate(X), [], []
    for i in range(0, len(Y), 4):
        o = np.delete(Y, i, 0)
        z = o[cercanos(o, Y[i, 2:4])][:, 1]
        lo, md, hi = np.percentile(z, [5, 50, 95])
        err.append(abs(md - Y[i, 1])), dentro.append(lo <= Y[i, 1] <= hi)
    filas.append(["error al recuperar la parte de renglones partidos", "", len(err), round(float(np.mean(err)), 3), f"dentro del 90 %: {np.mean(dentro):.2f}", "", "", ""])
    print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}_calibracion.csv", ["modelo", "q", "textos", "renglones partidos", *MEDIDAS, "la misma sin el primer y el último renglón"], filas)
    pred = {
        "prueba": 62, "semilla": SEED,
        "medida_principal": "parte de los renglones que parte una palabra, estimada con los 60 textos más parecidos al libro en las dos medidas de la escritura",
        "error_al_recuperarla": filas[-1][3],
        "predicciones": {
            "P1": "según la escritura, menos de la mitad de los renglones parte una palabra: mediana menor de 0.5, juntando los dos modelos",
            "P2": "de esos 60 textos, menos del 5 % tiene un sitio sobrante que varíe tan poco como el del libro: las dos pruebas no casan con una sola q",
            "P3": "en la receta es mayor que en los textos reales la parte de textos que casan las dos cosas",
        },
        "que_la_refutaria": "que ninguna proporción dé a la vez los cortes de la 47 y el sobrante de la 61, o que la escritura diga que se parten casi todos",
        "limite_conocido": "el sobrante del libro incluye lo que varía por colocar los renglones a ojo, así que es un máximo; los largos de palabra son los de los modelos, y si las palabras del libro son más cortas sobraría menos sin partir ninguna",
        "ya_visto": "las medidas del libro en las pruebas 47, 57 y 61; no con estos textos de comparación",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(round(time.time() - t0), "s")


def medir_libro(i):
    return escrito(mas.libro(), np.random.default_rng([SEED, 9, i]))


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    X, g = np.array([[float(v) for v in f[1:]] for f in F]), np.array([CASOS.index(f[0]) for f in F])
    rs = aju.renglones()
    ext = {c: (min(r["renglon"] for r in rs if r["cara"] == c), max(r["renglon"] for r in rs if r["cara"] == c)) for c in {r["cara"] for r in rs}}
    s = [aju.sobrante(rs), aju.sobrante([r for r in rs if r["renglon"] not in ext[r["cara"]]])]
    with ProcessPoolExecutor(10) as ex:
        V = np.array(list(ex.map(medir_libro, range(SORTEOS))))
    v = np.median(V, axis=0)
    filas = [["corte en la unión del libro, el menor", " a ".join(f"{u:.2f}" for u in np.percentile(V[:, 0], [5, 50, 95]))], ["pareja de la unión del libro, la mejor", " a ".join(f"{u:.2f}" for u in np.percentile(V[:, 1], [5, 50, 95]))],
             ["desviación del sobrante del libro", round(s[0], 2)], ["la misma sin el primer y el último renglón", round(s[1], 2)]]
    casan = []
    for n, m in (("los dos modelos", g >= 0), *((c, g == j) for j, c in enumerate(CASOS))):
        o = X[m][cercanos(X[m], v)]
        w = np.concatenate([X[m][cercanos(X[m], u)][:, 1] for u in V])
        casan.append(float((o[:, 4] <= s[0]).mean()))
        filas += [[f"{n}: renglones partidos según la escritura", " a ".join(f"{u:.2f}" for u in np.percentile(o[:, 1], [5, 50, 95]))], [f"{n}: lo mismo, con los {SORTEOS} sorteos del método", " a ".join(f"{u:.2f}" for u in np.percentile(w, [5, 50, 95]))],
                  [f"{n}: de ellos, con el sobrante del libro o menos", round(casan[-1], 3)], [f"{n}: lo mismo, sin el primer y el último renglón", round(float((o[:, 5] <= s[1]).mean()), 3)]]
        e = X[m][(X[m][:, 4] <= s[0])]
        filas.append([f"{n}: renglones partidos en los textos con ese sobrante", " a ".join(f"{u:.2f}" for u in np.percentile(e[:, 1], [5, 50, 95])) if len(e) > 10 else f"solo {len(e)} textos"])
    guardar(RES / f"{BASE}.csv", ["medida", "valor"], filas)
    o = X[cercanos(X, v)]
    ver = {"P1": float(np.median(o[:, 1])) < .5, "P2": casan[0] < .05, "P3": casan[1] > casan[2]}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
