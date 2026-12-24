"""Prueba 48: ¿apoya el texto alguno de los dos órdenes de láminas?

Uso:
  python3 -I analisis/prueba_laminas.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_laminas.py . comprobar

Si el vocabulario cambia poco a poco, las láminas grabadas seguidas compartirán más secuencias que las lejanas. Los nombres de las fotos llevan dos numeraciones: la de los
editores (láminas 3 a 8) y otra por folios (7a = 2v, 8 = 3, 6 = 4, 5 = 5, 3b = 7b), que deja las láminas en el orden 7, 8, 6, 5, 4, 3. Se mide si lo que comparten dos láminas
baja con la distancia en cada orden, frente a las 720 maneras de ordenarlas. Los dos órdenes son casi el mismo leído al revés, y eso limita la prueba.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import permutations
from pathlib import Path

import numpy as np

SEED = 20270048
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_vocabulario as voc  # noqa: E402
from secuencias import CARAS, cadenas, como_el_trazado, con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

pr, receta = voc.pr, voc.receta
RES, BASE, TEXTOS = ROOT / "resultados", "prueba_laminas", 200
ORDENES = {"el de los editores": "345678", "el de los folios": "786543"}
CASOS = ("cambia poco a poco, en el orden de los editores", "cambia poco a poco, en el de los folios", "cambia poco a poco, en un orden cualquiera")
PERM = np.array(list(permutations(range(6))))


def laminas(d, sin=()):
    """Parecido entre láminas: secuencias de tres signos en común frente a las esperadas, con su peso."""
    L = [c for c in "345678" if any(k[0] == c and k not in sin for k in d)]
    T = {q: [t for k in sorted(d) if k[0] == q and k not in sin for t in voc.ternas(d[k])] for q in L}
    n = len(L)
    S, P = np.zeros((n, n)), np.zeros((n, n))
    for i in range(n):
        for j in range(i):
            S[i, j], P[i, j] = voc.comparten(T[L[i]], T[L[j]])
    S, P, a = S + S.T, P + P.T, np.ones(n)
    for _ in range(300):
        a = np.sqrt(a * (S.sum(1) + 1) / (P * a).sum(1))
    E = P * np.outer(a, a)
    return L, np.log((S + 3) / (E + 3)), E + 3


def medir(d, sin=()):
    """Por orden: correlación entre parecido y distancia (negativa si las láminas seguidas se parecen más) y p frente a todos los órdenes."""
    L, M, W = laminas(d, sin)
    n = len(L)
    i, j = np.triu_indices(n, 1)
    m, w = M[i, j], W[i, j] / W[i, j].sum()
    m = m - (w * m).sum()

    def r(pos):
        x = np.abs(pos[..., i] - pos[..., j]).astype(float)
        x = x - (w * x).sum(-1, keepdims=True)
        return (w * x * m).sum(-1) / np.sqrt((w * x * x).sum(-1) * (w * m * m).sum() + 1e-12)
    todos = r(PERM if n == 6 else np.array(list(permutations(range(n)))))
    out = []
    for o in ORDENES.values():
        q = [c for c in o if c in L]
        v = float(r(np.array([q.index(c) for c in L])))
        out += [v, float((todos <= v + 1e-12).mean())]
    return out


def control(t):
    L, caras_rs, ajustes, caso, i = t
    rng = np.random.default_rng([SEED, caso, i])
    laminas_ = ORDENES[list(ORDENES)[caso]] if caso < 2 else "".join(rng.permutation(list("345678")))
    orden = [c for q in laminas_ for c in sorted(caras_rs) if c[0] == q]
    largos = [sum(map(len, caras_rs[c])) for c in orden]
    formas, p, puntos = pr.datos(L)
    fijo = {"cambio": 0.0, "olvido": 0.0, "deriva": 0.0, "memoria": float(rng.uniform(np.log(15), np.log(150)))}
    par = [fijo.get(k, v) for k, v in zip(receta.NOMBRES, ajustes[int(rng.integers(len(ajustes)))])]
    caras = [[formas[f] for f, _ in c] for c in receta.escribir(par, largos, p, puntos, rng)]
    y, k, out = con_errores([x for c in caras for x in c], rng, 0.10), 0, {}
    for c, n in zip(orden, largos):
        out[c] = como_el_trazado(list(y[k:k + n]), caras_rs[c])
        k += n
    return medir(out)


def calibrar():
    L, caras_rs = pr.libro(), cadenas(RES, tuple(CARAS))
    Z = np.load(pr.BANCO_NPZ)
    v = np.array(pr.medir(L, np.random.default_rng(pr.SEED)))
    o = np.argsort((np.clip((Z["X"] - v) / pr.escala(Z["X"])[1], -6, 6) ** 2).sum(1))[:pr.ELEGIDOS]
    ajustes = [list(map(float, Z["P"][q])) for q in o]
    with ProcessPoolExecutor(8) as ex:
        X = np.array(list(ex.map(control, [(L, caras_rs, ajustes, c, i) for c in range(3) for i in range(TEXTOS)], chunksize=10))).reshape(3, TEXTOS, 4)
    filas = [[c, TEXTOS, *(round(float((X[j, :, q] <= .05).mean()), 2) for q in (1, 3)), round(float((X[j, :, 0] < X[j, :, 2]).mean()), 2)] for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "textos", *(f"detecta {o}" for o in ORDENES), "prefiere el de los editores"], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 48, "semilla": SEED,
        "medida_principal": "correlación entre lo que comparten dos láminas y su distancia, en cada orden, frente a los 720 órdenes posibles",
        "detectado_en_controles": {f[0]: f[2:] for f in filas},
        "predicciones": {
            "P1": "alguno de los dos órdenes se nota: p de 0.05 o menos",
            "P2": "en los dos órdenes, las láminas seguidas comparten más que las lejanas: las dos correlaciones son negativas",
            "P3": "el resultado de P1 no cambia al quitar 3b",
        },
        "que_la_refutaria": "que las láminas seguidas no se parezcan más en ninguno de los dos",
        "limite_conocido": "son seis láminas, y los dos órdenes comparten cuatro de sus cinco parejas seguidas: los controles dicen que no se puede elegir entre ellos",
        "ya_visto": "la prueba 44: lo que comparten las dos caras de cada lámina; no lo que comparten láminas distintas",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    d = cadenas(RES, tuple(CARAS))
    con, sin = medir(d), medir(d, ("3b",))
    filas = [[n, o, round(v[2 * q], 3), round(v[2 * q + 1], 4)] for n, v in (("once caras", con), ("sin 3b", sin)) for q, o in enumerate(ORDENES)]
    guardar(RES / f"{BASE}.csv", ["caras", "orden", "correlacion", "p"], filas)
    L, M, W = laminas(d)
    par = [[f"{L[i]} y {L[j]}", round(float(np.exp(M[i, j])), 2), round(float(W[i, j] - 3), 1)] for j in range(6) for i in range(j)]
    guardar(RES / f"{BASE}_parejas.csv", ["laminas", "veces_mas_de_lo_esperado", "secuencias_esperadas"], par)
    nota = lambda v: min(v[1], v[3]) <= .05  # noqa: E731
    ver = {"P1": nota(con), "P2": max(con[0], con[2]) < 0, "P3": nota(con) == nota(sin)}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas + par:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
