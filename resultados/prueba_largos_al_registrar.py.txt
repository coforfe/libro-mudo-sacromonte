"""Prueba 67: ¿cómo de largas serían las palabras?

Uso:
  python3 -I analisis/prueba_largos.py . calibrar     # solo textos de los dos modelos
  python3 -I analisis/prueba_largos.py . comprobar

Si las palabras fueran cortas, los renglones acabarían en final de palabra dejando poco sitio, sin elegir ni partir ninguna (pruebas 61 a 63). Se escriben textos de los dos modelos en renglones que nunca
parten una palabra, con largos medios de 1,5 a 7 signos. En la receta se cambia el largo de las palabras que inventa. En los textos reales se parten o se juntan palabras seguidas hasta ese
largo: es la unidad que no se corta. Se busca qué largo da a la vez los cortes, el sitio que sobra y las repeticiones del libro.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270067
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_partidas as par62  # noqa: E402
from secuencias import con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

aju, mas, mod, pr, receta = par62.aju, par62.mas, par62.mod, par62.pr, par62.mod.ren.receta_enteras.receta
RES, BASE, TEXTOS, K = ROOT / "resultados", "prueba_largos", 150, 30
CASOS = par62.CASOS
MEDIDAS = ("corte en la unión, el menor", "pareja de la unión, la mejor", "desviación del sitio sobrante", "ternas: veces más que por las parejas", "cuaternas: veces más que por las ternas")
LARGOS = (1.5, 7.0)


def inventadas(par, largos, p, m, rng):
    """receta_enteras.palabras con palabras de m signos de media."""
    c, k = dict(zip(receta.NOMBRES, par)), len(p)
    M = c["costumbre"] * rng.normal(size=(k, k))
    M[np.diag_indices(k)] -= c["evita_repetir"]
    memoria, dichas, caras = int(np.exp(c["memoria"])), [], []
    for n in largos:
        pc = p * np.exp(c["deriva"] * rng.normal(size=k))
        pc /= pc.sum()
        A = np.cumsum(pc * np.exp(M), axis=1)
        dichas, cara = [w for w in dichas if rng.random() > c["olvido"]], []
        while sum(map(len, cara)) < n:
            if not dichas or rng.random() < c["nueva"]:
                w, largo = [int(rng.choice(k, p=pc))], min(12, 1 + rng.poisson(m - 1))
                while len(w) < largo:
                    w.append(int(np.searchsorted(A[w[-1]], rng.random() * A[w[-1], -1])))
            else:
                w = dichas[int(rng.integers(max(0, len(dichas) - memoria), len(dichas)))]
            dichas.append(w)
            cara.append(w)
        caras.append(cara)
    return caras


def ajustar(ws, m, rng):
    """Parte o junta palabras seguidas para que midan m de media. Cada palabra distinta se parte siempre igual."""
    media = float(np.mean([len(w) for w in ws]))
    if m >= media:
        out, p = [], media / m
        for w in ws:
            if out and rng.random() > p:
                out[-1] = [*out[-1], *w]
            else:
                out.append(list(w))
        return out
    corte, fijo, out = (len(ws) * (media / m - 1)) / max(1, sum(len(w) - 1 for w in ws)), {}, []
    for w in ws:
        g = tuple(w)
        if g not in fijo:
            i = [0, *(1 + np.flatnonzero(rng.random(len(g) - 1) < corte)).tolist(), len(g)]
            fijo[g] = [list(g[a:b]) for a, b in zip(i, i[1:])]
        out += fijo[g]
    return out


def medidas(caras, rng, veces=100):
    v = mas.medir(caras, rng, veces)
    return [*par62.escrito(caras, rng), v[0][2], v[1][2]]


def control(t):
    caras_rs, d, resto, par, caso, i = t
    rng = np.random.default_rng([SEED, caso, i])
    m = LARGOS[0] + (LARGOS[1] - LARGOS[0]) * (i + rng.random()) / TEXTOS
    largos = [sum(map(len, rs)) + 60 for rs in caras_rs]
    if caso == 0:
        formas, p, _ = pr.datos(d)
        ws = inventadas(par, largos, p, m, rng)
    else:
        ws = [ajustar(w, m, rng) for w in mod.reales(par, largos, rng)]
    P = [par62.colocar(w, rs, resto, 0, rng) for w, rs in zip(ws, caras_rs)]
    caras = [[[formas[a] for a in f] for f in c] for c, _, _ in P] if caso == 0 else par62.poner_signos([c for c, _, _ in P], par, d, rng)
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
    a, b, e, f = medidas(out, rng)
    s = float(np.hypot(par62.desviacion([s for _, s, _ in P])[0], rng.uniform(0, 0.5)))      # colocar los renglones a ojo
    return [float(np.mean([len(w) for c in ws for w in c])), a, b, s, e, f]


def cercanos(X, v, k=K):
    return np.argsort((((X[:, 1:] - v) / X[:, 1:].std(0)) ** 2).sum(1))[:k]


def calibrar():
    caras_rs, d, A, rs = mas.libro(), pr.libro(), mod.ren.ajustados.ajustes(), aju.renglones()
    resto = aju.espacios(rs)[2]
    with ProcessPoolExecutor(10) as ex:
        X = np.array(list(ex.map(control, [(caras_rs, d, resto, A[2 * c][i], c, i) for c in range(2) for i in range(TEXTOS)], chunksize=2))).reshape(2, TEXTOS, 6)
    guardar(RES / f"{BASE}_controles.csv", ["modelo", "largo medio", *MEDIDAS], [[CASOS[c], *(round(float(v), 4) for v in f)] for c in range(2) for f in X[c]])
    filas, acierto = [], {}
    for c in range(2):
        for a, b in ((0, 2.5), (2.5, 3.5), (3.5, 4.5), (4.5, 5.5), (5.5, 9)):
            m = (X[c][:, 0] >= a) & (X[c][:, 0] < b)
            filas.append([CASOS[c], f"{a} a {b}", int(m.sum()), *(" a ".join(f"{u:.2f}" for u in np.percentile(X[c][m][:, q], [5, 50, 95])) for q in range(1, 6))])
        err, dentro = [], []
        for i in range(TEXTOS):
            o = np.delete(X[c], i, 0)
            lo, md, hi = np.percentile(o[cercanos(o, X[c][i, 1:])][:, 0], [5, 50, 95])
            err.append(abs(md - X[c][i, 0])), dentro.append(lo <= X[c][i, 0] <= hi)
        acierto[CASOS[c]] = [round(float(np.mean(err)), 2), round(float(np.mean(dentro)), 2)]
        filas.append([CASOS[c], "error medio al recuperar el largo", TEXTOS, acierto[CASOS[c]][0], f"dentro del 90 %: {acierto[CASOS[c]][1]}", "", "", ""])
    guardar(RES / f"{BASE}_calibracion.csv", ["modelo", "largo medio", "textos", *MEDIDAS], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 67, "semilla": SEED,
        "medida_principal": "largo medio de las palabras en los 30 textos de cada modelo más parecidos al libro en cinco medidas, con renglones que nunca parten una palabra",
        "error_medio_y_cobertura": acierto,
        "predicciones": {
            "P1": "en la receta, el largo medio estimado (mediana) está entre 2 y 4 signos",
            "P2": "en los textos reales también es menor de 4",
            "P3": "con ese largo el libro cabe entre los textos de la receta: al menos el 5 % de los 60 textos de largo más cercano está tan lejos de su centro como el libro",
        },
        "que_la_refutaria": "que ningún largo dé a la vez los cortes, el sobrante y las repeticiones",
        "limite_conocido": "supone que ninguna palabra se parte ni se elige para que quepa; si se hacía, las palabras podrían ser más largas. En los textos reales la unidad corta es un trozo de palabra",
        "ya_visto": "las cinco medidas del libro (pruebas 59, 61 y 62); no estos textos",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    X = [np.array([[float(v) for v in f[1:]] for f in F if f[0] == c]) for c in CASOS]
    with ProcessPoolExecutor(8) as ex:
        V = np.median(np.array(list(ex.map(par62.medir_libro, range(par62.SORTEOS)))), axis=0)
    r = mas.medir(mas.libro(), np.random.default_rng(SEED), 2000)
    x = np.array([*V, aju.sobrante(aju.renglones()), r[0][2], r[1][2]])
    filas, largo, cabe = [[f"libro: {m}", round(float(v), 2)] for m, v in zip(MEDIDAS, x)], [], []
    for c, y in zip(CASOS, X):
        o = y[cercanos(y, x), 0]
        largo.append(float(np.median(o)))
        z = y[np.argsort(np.abs(y[:, 0] - largo[-1]))[:60], 1:]
        cabe.append(float((mod.ren.lejos(z, z) >= mod.ren.lejos(z, x)[0]).mean()))
        filas += [[f"{c}: largo medio", " a ".join(f"{u:.1f}" for u in np.percentile(o, [5, 50, 95]))], [f"{c}: textos de ese largo tan raros como el libro", round(cabe[-1], 3)],
                  *([f"{c}, textos de ese largo: {m}", " a ".join(f"{u:.2f}" for u in np.percentile(z[:, q], [5, 50, 95]))] for q, m in enumerate(MEDIDAS))]
    guardar(RES / f"{BASE}.csv", ["medida", "valor"], filas)
    ver = {"P1": 2 <= largo[0] <= 4, "P2": largo[1] < 4, "P3": cabe[0] >= .05}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
