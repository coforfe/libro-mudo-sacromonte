"""Prueba 50: ¿hay signos que empiezan o acaban las palabras?

Uso:
  python3 -I analisis/prueba_extremos.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_extremos.py . comprobar

Si los renglones acaban en final de palabra (pruebas 45, 47 y 49), sus dos bordes son principios y finales de palabra. En una lengua, unas letras prefieren esos sitios en todo
el texto. Se aprende qué signos los prefieren de dos maneras independientes: en los bordes de los demás renglones, y en los extremos de los trozos que se repiten dentro
de los renglones. Luego se mira si los signos del borde de cada renglón son de esos, frente a tomar un signo cualquiera del mismo renglón. Controles: textos reales
escritos con los signos del libro, con renglones que no parten palabras y que sí, y palabras inventadas con la receta, sin partirlas.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270050
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_bordes as bor  # noqa: E402
import prueba_receta as pr  # noqa: E402
import receta  # noqa: E402
from secuencias import con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS, VECES, PARTES = ROOT / "resultados", "prueba_extremos", 150, 2000, 11
CASOS = ("texto real, renglones que no parten palabras", "palabras inventadas, sin partirlas", "texto real, renglones cortados en cualquier sitio")
MEDIDAS = ("izquierda, según los demás renglones", "izquierda, según los trozos repetidos", "derecha, según los demás renglones", "derecha, según los trozos repetidos")


def trozos(rs, k):
    """Parejas de apariciones de un mismo trozo de tres signos o más, alargadas todo lo posible: signos de cada extremo que no tocan el borde del renglón."""
    s, borde = [], []
    for q, r in enumerate(rs):
        s += [*r, -1 - q]
        borde += [i == 0 for i in range(len(r))] + [False]
    fin = [i + 1 < len(s) and s[i + 1] < 0 for i in range(len(s))]
    N, donde = len(s), {}
    for i in range(N - 2):
        if min(s[i:i + 3]) >= 0:
            donde.setdefault(tuple(s[i:i + 3]), []).append(i)
    vistos, E = set(), np.zeros((2, k))
    for v in donde.values():
        for a in range(len(v)):
            for b in range(a):
                i, j = v[b], v[a]
                while i > 0 and s[i - 1] >= 0 and s[i - 1] == s[j - 1]:
                    i, j = i - 1, j - 1
                e = 0
                while j + e < N and s[i + e] >= 0 and s[i + e] == s[j + e]:
                    e += 1
                if (i, j) not in vistos:
                    vistos.add((i, j))
                    if not (borde[i] or borde[j]):
                        E[0, s[i]] += 1
                    if not (fin[i + e - 1] or fin[j + e - 1]):
                        E[1, s[i + e - 1]] += 1
    return E


def medir(rs, rng):
    """[(z, p)] de las cuatro medidas. rs: renglones con None donde no coinciden las lecturas."""
    rs = [r for r in rs if sum(s is not None for s in r) >= 5]
    tabla = {s: i for i, s in enumerate(sorted({s for r in rs for s in r if s is not None}, key=str))}
    k, n = len(tabla), 0
    G = []
    for r in rs:
        g = []
        for s in r:
            n += 1
            g.append(tabla[s] if s is not None else -10 ** 6 - n)
        G.append(g)
    T, out = trozos(G, k), []
    todo = np.bincount([s for r in G for s in r if s >= 0], minlength=k).astype(float)
    for lado in (0, -1):
        w = [r for r in G if r[lado] >= 0]
        parte = np.arange(len(w)) * PARTES // len(w)
        # Preferencia de cada signo por ese lado, con los bordes de los demás renglones
        P = []
        for q in range(PARTES):
            b = np.bincount([r[lado] for r, f in zip(w, parte) if f != q], minlength=k)
            P.append(np.log((b + 3 * todo / todo.sum() * 5) / (todo / todo.sum() * (b.sum() + 15))))
        t = T[0 if lado == 0 else 1]
        Q = np.log((t + 15 * todo / todo.sum()) / (todo / todo.sum() * (t.sum() + 15)))
        for V in (P, [Q] * PARTES):
            real, nulo = 0.0, np.zeros(VECES)
            for r, f in zip(w, parte):
                x = V[f][[s for s in r if s >= 0]]
                real += V[f][r[lado]]
                nulo += x[(rng.random(VECES) * len(x)).astype(int)]
            out.append((float((real - nulo.mean()) / (nulo.std() + 1e-9)), float((1 + (nulo >= real - 1e-12).sum()) / (VECES + 1))))
    return out


def inventadas(t):
    """Palabras como las de la receta, copiadas sin cambios, en renglones que no las parten."""
    rs, L, ajustes, i = t
    rng = np.random.default_rng([SEED, 1, i])
    c = dict(zip(receta.NOMBRES, ajustes[int(rng.integers(len(ajustes)))]))
    formas, p, _ = pr.datos(L)
    k, memoria, dichas = len(p), int(np.exp(c["memoria"])), []
    M = c["costumbre"] * rng.normal(size=(k, k))
    M[np.diag_indices(k)] -= c["evita_repetir"]
    A = np.cumsum(p * np.exp(M), axis=1)
    filas = []
    for r in rs:
        f = []
        while len(f) < len(r) - 2:
            if not dichas or rng.random() < c["nueva"]:
                w = [int(rng.choice(k, p=p))]
                while len(w) < min(8, 1 + rng.poisson(3.4)):
                    w.append(int(np.searchsorted(A[w[-1]], rng.random() * A[w[-1], -1])))
            else:
                w = dichas[int(rng.integers(max(0, len(dichas) - memoria), len(dichas)))]
            dichas.append(w)
            f += w
        filas.append([formas[q] for q in f])
    y, q, hueco, out = con_errores([s for f in filas for s in f], rng, 0.10), 0, np.mean([s is None for r in rs for s in r]), []
    for f in filas:
        out.append([None if rng.random() < hueco else y[q + a] for a in range(len(f))])
        q += len(f)
    return medir(out, rng)


def real(t):
    return bor.control(t)


# Los textos reales son los de la prueba 34, con esta otra medida; allí solo se usan los pares, que van de izquierda a derecha
bor.medir = lambda rs, rng: medir([[s and s[0] for s in r] for r in rs], rng)
bor.SEED = SEED


def renglones():
    return [[s and s[0] for s in r] for r in bor.renglones()]


def calibrar():
    rs, L = bor.renglones(), pr.libro()
    Z = np.load(pr.BANCO_NPZ)
    v = np.array(pr.medir(L, np.random.default_rng(pr.SEED)))
    o = np.argsort((np.clip((Z["X"] - v) / pr.escala(Z["X"])[1], -6, 6) ** 2).sum(1))[:pr.ELEGIDOS]
    ajustes = [list(map(float, Z["P"][q])) for q in o]
    with ProcessPoolExecutor(8) as ex:
        V = np.array([list(ex.map(real, [(rs, bor.CASOS[0], 2 * i) for i in range(TEXTOS)], chunksize=5)),
                      list(ex.map(inventadas, [(rs, L, ajustes, i) for i in range(TEXTOS)], chunksize=5)),
                      list(ex.map(real, [(rs, bor.CASOS[1], 100000 + 2 * i) for i in range(TEXTOS)], chunksize=5))])
    filas = [[c, m, TEXTOS, *(round(float(u), 2) for u in np.percentile(V[j, :, q, 0], [5, 50, 95])), round(float((V[j, :, q, 1] <= .05).mean()), 2)] for j, c in enumerate(CASOS) for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "medida", "textos", "z_5", "z_mediana", "z_95", "detectado"], filas)
    for f in filas:
        print(*f, sep=" | ")
    alguna = [round(float((V[j, :, :, 1].min(1) <= .05 / 4).mean()), 2) for j in range(3)]
    print("alguna de las cuatro:", alguna)
    pred = {
        "prueba": 50, "semilla": SEED,
        "medida_principal": "si los signos del borde de cada renglón son los que prefieren los bordes de los demás renglones, o los extremos de los trozos repetidos",
        "alguna_detectada_en_controles": dict(zip(CASOS, alguna)),
        "predicciones": {
            "P1": "hay signos que prefieren algún extremo: p de 0.05/4 o menos en alguna de las cuatro medidas",
            "P2": "en el borde derecho, los demás renglones aciertan qué signos salen: p de 0.05 o menos",
            "P3": "los trozos repetidos también aciertan en algún borde: p de 0.05 o menos",
        },
        "que_la_refutaria": "que los signos de los bordes de unos renglones no sean los de los otros",
        "limite_conocido": "no separa lengua de invento: las palabras inventadas también pueden tenerlos. Y un signo puede evitar el borde por falta de sitio",
        "ya_visto": "las pruebas 34 y 42: en el borde derecho los signos son algo distintos y falta LA; no si se repite de unos renglones a otros. Un primer diseño se descartó con los controles",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    v = medir(renglones(), np.random.default_rng(SEED))
    filas = [[m, round(z, 2), round(p, 4)] for m, (z, p) in zip(MEDIDAS, v)]
    guardar(RES / f"{BASE}.csv", ["medida", "z", "p"], filas)
    p = [f[2] for f in filas]
    ver = {"P1": min(p) <= .05 / 4, "P2": p[2] <= .05, "P3": min(p[1], p[3]) <= .05}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
