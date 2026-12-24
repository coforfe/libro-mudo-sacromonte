"""Prueba 86: ¿cuánto del cambio de dibujo entre láminas viene de la luz de la foto?

Uso:
  python3 -I analisis/prueba_luz.py . calibrar     # solo dibujos con los renglones barajados y cambios fingidos
  python3 -I analisis/prueba_luz.py . comprobar

El dibujo de los signos cambia de unas láminas a otras (prueba 78), pero cada foto tiene su luz. Dentro de una foto, la luz también cambia de un lado a otro y de arriba abajo, y ahí la mano es la misma. Se
compara cuánto cambia el dibujo de cada forma entre la mitad izquierda y la derecha de una cara, entre la mitad de arriba y la de abajo, entre las dos caras de una lámina (dos fotos) y entre láminas distintas.
La diferencia se calcula descontando el azar, así que vale cero si no hay cambio.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270086
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_dibujo as dib  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, VECES, ENSAYOS = ROOT / "resultados", "prueba_luz", 2000, 100
TIPOS = ("izquierda y derecha de una cara", "arriba y abajo de una cara", "las dos caras de una lámina", "láminas distintas")
USA = (0, 1)      # alto y ancho: el grueso se mide mal y la inclinación, a medias (prueba 78)


def datos():
    """Por signo: cara, renglón, mitad del renglón, mitad de la cara, forma y restos del alto y del ancho."""
    cara, i, A, Y, ok = dib.datos()
    E, _ = dib.restos(i, A, Y, len(ok))
    c = np.array(cara)[i]
    lado, alto = np.zeros(len(i), int), np.zeros(len(i), int)
    for r in np.unique(i):
        q = np.where(i == r)[0]                 # vienen en orden de izquierda a derecha
        lado[q[len(q) // 2:]] = 1
    for k in sorted(set(cara)):
        rs = [r for r, v in enumerate(cara) if v == k]
        alto[np.isin(i, rs[len(rs) // 2:])] = 1
    return cara, i, c, lado, alto, A, E[:, USA], len(ok)


def diferencia(S, N, Q, a, b):
    """Media, por formas, de la diferencia al cuadrado entre dos grupos, sin la parte que pone el azar. S, N, Q: suma, veces y suma de cuadrados por grupo y forma."""
    v = (N[a] >= 3) & (N[b] >= 3)
    if v.sum() < 3:
        return 0.0, 0.0
    na, nb = N[a][v][:, None], N[b][v][:, None]
    d2 = (S[a][v] / na - S[b][v] / nb) ** 2
    s2 = ((Q[a][v] - S[a][v] ** 2 / na) + (Q[b][v] - S[b][v] ** 2 / nb)) / (na + nb - 2)
    w = na * nb / (na + nb)
    return float(((d2 - s2 * (1 / na + 1 / nb)) * w).sum()), float(2 * w.sum())


def medir(d, renglones=None):
    """Cambio medio de cada tipo, en desviaciones típicas al cuadrado."""
    cara, i, c, lado, alto, A, E, k = d
    caras = sorted(set(cara))
    if renglones is not None:
        # Remuestreo de renglones dentro de cada cara
        peso = np.bincount(renglones, minlength=len(cara))[i]
    else:
        peso = np.ones(len(i))
    ci = np.array([caras.index(x) for x in c])

    def suma(g, m):
        S, N, Q = np.zeros((m, k, E.shape[1])), np.zeros((m, k)), np.zeros((m, k, E.shape[1]))
        np.add.at(S, (g, A), E * peso[:, None]), np.add.at(N, (g, A), peso), np.add.at(Q, (g, A), E ** 2 * peso[:, None])
        return S, N, Q
    n = len(caras)
    L, H, T = suma(ci * 2 + lado, 2 * n), suma(ci * 2 + alto, 2 * n), suma(ci, n)
    out = []
    # Las mitades y las caras tienen distinto tamaño, pero la diferencia ya no lleva el azar
    for pares, X in (([(2 * q, 2 * q + 1) for q in range(n)], L), ([(2 * q, 2 * q + 1) for q in range(n)], H),
                     ([(p, q) for p in range(n) for q in range(p) if caras[p][0] == caras[q][0]], T), ([(p, q) for p in range(n) for q in range(p) if caras[p][0] != caras[q][0]], T)):
        v = np.array([diferencia(*X, a, b) for a, b in pares])
        out.append(float(v[:, 0].sum() / v[:, 1].sum()))
    return out


def control(t):
    """Renglones repartidos al azar entre las caras. Con «cambio», cada lámina (o cada foto, o cada lado de la foto) hace unas formas mayores que otras."""
    d, tipo, cambio, v = t
    cara, i, _, lado, alto, A, E, k = d
    rng = np.random.default_rng([SEED, tipo, v])
    nueva = [cara[q] for q in rng.permutation(len(cara))]
    c = np.array(nueva)[i]
    alto = np.zeros(len(i), int)
    for x in sorted(set(nueva)):
        rs = [r for r, u in enumerate(nueva) if u == x]
        alto[np.isin(i, rs[len(rs) // 2:])] = 1
    E = E.copy()
    clave = [(x[0] if tipo == 1 else x if tipo == 2 else (x, l)) if tipo else "" for x, l in zip(c, lado)]
    for g in sorted(set(clave), key=str):
        E[[q == g for q in clave]] += (rng.normal(0, cambio, (k, E.shape[1])))[A[[q == g for q in clave]]]
    return medir((nueva, i, c, lado, alto, A, E, k))


CASOS = ("sin cambios", "cambia la mano en cada lámina", "cambia la luz en cada foto", "cambia la luz en cada lado de cada foto")


def calibrar():
    d = datos()
    with ProcessPoolExecutor(4) as ex:
        X = np.array(list(ex.map(control, [(d, t, 0.3 if t else 0, v) for t in range(4) for v in range(ENSAYOS)], chunksize=10))).reshape(4, ENSAYOS, 4)
    filas = [[c, ENSAYOS, *(" a ".join(f"{u:.3f}" for u in np.percentile(x[:, q], [5, 50, 95])) for q in range(4))] for c, x in zip(CASOS, X)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "ensayos", *TIPOS], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 86, "semilla": SEED,
        "medida_principal": "cambio del alto y el ancho de cada forma, sin la parte del azar, dentro de una foto, entre las dos fotos de una lámina y entre láminas",
        "controles": {f[0]: f[2:] for f in filas},
        "tope_sin_cambios": [round(float(v), 4) for v in np.percentile(X[0], 95, axis=0)],
        "predicciones": {
            "P1": "entre láminas distintas el dibujo cambia más que en el 95 % de los controles sin cambios",
            "P2": "entre los dos lados de una misma foto cambia menos de la mitad que entre láminas distintas",
            "P3": "entre las dos caras de una lámina cambia menos que entre láminas distintas",
        },
        "que_la_refutaria": "que dentro de una foto el dibujo cambie tanto como entre láminas",
        "limite_conocido": "la luz puede cambiar más de una foto a otra que de un lado a otro de la misma; y si las dos caras de una lámina se parecen, puede ser por la mano, por el plomo o porque se fotografiaron seguidas",
        "ya_visto": "la prueba 78: el dibujo cambia entre láminas, y no entre las caras a y las caras b; no los cambios dentro de una foto",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    d, rng = datos(), np.random.default_rng(SEED)
    v, cara = medir(d), np.array(d[0])
    tope = json.loads((RES / f"{BASE}_prediccion.json").read_text(encoding="utf-8"))["tope_sin_cambios"]
    # Margen: quitando una cara cada vez
    caras, fuera = sorted(set(d[0])), []
    for x in caras:
        fuera.append(medir(d, np.where(cara != x)[0]))
    fuera = np.array(fuera)
    filas = [[t, round(v[q], 4), f"{fuera[:, q].min():.4f} a {fuera[:, q].max():.4f}", tope[q]] for q, t in enumerate(TIPOS)]
    guardar(RES / f"{BASE}.csv", ["se comparan", "cambio, en desviaciones típicas al cuadrado", "al quitar una cara cada vez", "tope del 95 % sin cambios"], filas)
    ver = {"P1": v[3] > tope[3], "P2": max(v[0], 0) < v[3] / 2, "P3": v[2] < v[3]}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
