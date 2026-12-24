"""Prueba 76: ¿es la misma mano en todas las láminas?

Uso:
  python3 -I analisis/prueba_misma_mano.py . calibrar     # solo las medidas del libro barajadas y con una segunda mano fingida
  python3 -I analisis/prueba_misma_mano.py . comprobar

Cada persona da más o menos sitio a cada forma. Para no depender del tamaño de la foto ni de la lámina, se mide cuánto sitio ocupa cada cuerpo en relación con la media de su cara: el espacio hasta el signo
anterior y hasta el siguiente. Si hubo más de una mano, ese reparto cambiará de una lámina a otra más que entre los renglones de una misma cara. El azar reparte los renglones entre las
caras. Como segunda medida, cuánto varía el espacio dentro de cada renglón.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270076
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_ajuste_espacio as aju  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, VECES, ENSAYOS = ROOT / "resultados", "prueba_misma_mano", 2000, 200
MINIMO = 60      # veces que tiene que salir un cuerpo para contarlo
CAMBIOS = (0, .05, .10, .15, .20)


def datos():
    """Por espacio entre vecinos: renglón, cuerpo de la izquierda y de la derecha, y logaritmo del espacio menos la media de su cara."""
    rs, i, a, b, y = aju.renglones(), [], [], [], []
    for q, r in enumerate(rs):
        for j in range(r["n"] - 1):
            if r["x"][j] is not None and r["x"][j + 1] is not None and r["x"][j + 1] - r["x"][j] >= 0.004:
                i.append(q), a.append(r["cod"][j]), b.append(r["cod"][j + 1]), y.append(np.log(r["x"][j + 1] - r["x"][j]))
    cods, n = np.unique(a + b, return_counts=True)
    ok = {c: k for k, c in enumerate(cods[n >= MINIMO])}
    A, B = (np.array([ok.get(c, len(ok)) for c in v]) for v in (a, b))
    return [r["cara"] for r in rs], np.array(i), A, B, np.array(y), list(ok)


def medir(cara, i, A, B, y, k, rng, veces=VECES, grupo=None):
    """[(real, medio, z, p)]: reparto del sitio entre formas, y variación dentro del renglón. grupo: cara o lámina de cada renglón."""
    g0 = np.unique(cara if grupo is None else grupo, return_inverse=True)[1]
    nr = len(g0)
    # Cada renglón se compara con su propia media: quita el tamaño
    n = np.bincount(i, minlength=nr)
    m = np.bincount(i, y, nr) / np.maximum(n, 1)
    e = y - m[i]
    D = np.zeros((len(y), 2 * k))
    for q, v in enumerate((A, B)):
        d = v < k
        D[d, q * k + v[d]] = 1
    D -= D.mean(0)
    coef = np.linalg.solve(D.T @ D + 2 * np.eye(2 * k), D.T @ e)
    e = e - D @ coef
    # Por renglón, suma de restos y veces de cada forma a cada lado
    S, N = np.zeros((nr, 2 * k)), np.zeros((nr, 2 * k))
    for q, v in enumerate((A, B)):
        d = v < k
        np.add.at(S, (i[d], q * k + v[d]), e[d])
        np.add.at(N, (i[d], q * k + v[d]), 1)
    var = np.log(np.bincount(i, e ** 2, nr) / np.maximum(n - 1, 1) + 1e-4)

    def nota(g):
        G = np.eye(g0.max() + 1)[g].T
        s, c = G @ S, G @ N
        t = G.sum(1)
        return float((s ** 2 / (c + 3)).sum()), float((t * ((G @ var) / t - var.mean()) ** 2).sum())
    real, nulo = nota(g0), np.array([nota(rng.permutation(g0)) for _ in range(veces)])
    return [(real[q], float(nulo[:, q].mean()), float((real[q] - nulo[:, q].mean()) / nulo[:, q].std()), float((1 + (nulo[:, q] >= real[q]).sum()) / (veces + 1))) for q in range(2)]


def control(t):
    """Restos barajados entre renglones, y en la mitad de las láminas otra mano que da más o menos sitio a cada forma."""
    (cara, i, A, B, y, cods), cambio, v = t
    rng, k = np.random.default_rng([SEED, int(100 * cambio), v]), len(cods)
    pasa = rng.permutation(len(cara))      # los renglones se reparten al azar entre las caras: una sola mano
    otra = set(rng.permutation(list("345678"))[:3].tolist())
    nueva = [cara[q] for q in pasa]
    f = np.r_[rng.normal(0, cambio, k), 0], np.r_[rng.normal(0, cambio, k), 0]
    es = np.array([nueva[q][0] in otra for q in i])
    z = y + es * (f[0][A] + f[1][B])
    return [r[3] for r in medir(nueva, i, A, B, z, k, rng, 200)]


def calibrar():
    d = datos()
    with ProcessPoolExecutor(6) as ex:
        X = np.array(list(ex.map(control, [(d, c, v) for c in CAMBIOS for v in range(ENSAYOS)], chunksize=10))).reshape(len(CAMBIOS), ENSAYOS, 2)
    filas = [["una sola mano" if c == 0 else f"otra mano en tres láminas, con un {round(100 * c)} % de diferencia en el sitio de cada forma", ENSAYOS, *(round(float((X[j, :, q] <= .05).mean()), 2) for q in range(2))] for j, c in enumerate(CAMBIOS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "ensayos", "se detecta en el reparto del sitio", "se detecta en la variación del espacio"], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 76, "semilla": SEED, "cuerpos": d[5],
        "medida_principal": "cuánto cambia de una cara a otra el sitio que ocupa cada forma, frente a repartir los renglones al azar entre las caras",
        "detectado_en_controles": {f[0]: f[2] for f in filas},
        "predicciones": {
            "P1": "el reparto del sitio entre formas no cambia de una cara a otra más que al azar: p de más de 0.05",
            "P2": "tampoco de una lámina a otra: p de más de 0.05",
            "P3": "lo irregular del espacio sí cambia de una cara a otra: p de 0.05 o menos",
        },
        "que_la_refutaria": "que el sitio de cada forma cambie de una lámina a otra",
        "limite_conocido": "solo mide el espacio, no el trazo; dos personas que imiten el mismo modelo podrían dar el mismo reparto, y una sola puede cambiar por cansancio, por la herramienta o por la forma de la lámina",
        "ya_visto": "la prueba 61: el espacio medio no cambia de un renglón a otro dentro de una cara; no el reparto entre formas",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    cara, i, A, B, y, cods = datos()
    filas = []
    for n, g in (("caras", None), ("láminas", [c[0] for c in cara]), ("láminas 3, 4 y 5 frente a 6, 7 y 8", [c[0] in "345" for c in cara])):
        for m, r in zip(("reparto del sitio entre formas", "variación del espacio"), medir(cara, i, A, B, y, len(cods), np.random.default_rng(SEED), 5000, g)):
            filas.append([n, m, *(round(v, q) for v, q in zip(r, (3, 3, 2, 4)))])
            print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}.csv", ["se comparan", "medida", "real", "al azar", "z", "p"], filas)
    ver = {"P1": filas[0][5] > .05, "P2": filas[2][5] > .05, "P3": filas[1][5] <= .05}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
