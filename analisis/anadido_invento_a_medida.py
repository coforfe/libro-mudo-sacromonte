"""Añadido a la prueba 12, después de verla: ¿hay un invento hecho a medida que se parezca al libro?

Uso: python3 -I analisis/anadido_invento_a_medida.py .
Exploratorio, sin predicción sellada. Inventos que intentan imitar lo que se midió en el libro: (1) costumbres con los dos signos
anteriores que evitan repetir signo; (2) repertorio cuidado con muchas palabras, hasta 5.000. Se clasifican con los textos de la prueba 12.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from inventos import _palabra, _sorteo, _zipf  # noqa: E402
from orden import codificar  # noqa: E402
from prueba_repertorio import LENGUAS, RES, SEED, TANDA, lengua, medidas, muestras, renglones  # noqa: E402
from secuencias import como_el_trazado, con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

TANDAS = 16


def dos_sin_repetir(p, n, rng):
    k, f1, f2, o, filas = len(p), rng.uniform(0.6, 1.4), rng.uniform(0.6, 2.2), [0, 1], {}
    base = f1 * rng.normal(size=(k, k))
    base[np.diag_indices(k)] -= rng.uniform(0.5, 2.5)
    while len(o) < n + 2:
        c = (o[-2], o[-1])
        if c not in filas:
            q = p * np.exp(base[c[1]] + f2 * rng.normal(size=k))
            filas[c] = q / q.sum()
        o.append(int(rng.choice(k, p=filas[c])))
    return o[2:]


def repertorio_grande(p, n, rng):
    w, m = int(np.exp(rng.uniform(np.log(300), np.log(5000)))), _sorteo(p, rng, rng.uniform(0.4, 1.4))
    m[np.diag_indices(len(p))] *= rng.uniform(0, 0.5)
    m /= m.sum(1, keepdims=True)
    lex, q, o = [_palabra(p, rng, m) for _ in range(w)], _zipf(w, rng), []
    while len(o) < n:
        i = int(rng.choice(w, p=q))
        if not (o and lex[i][0] == o[-1] and rng.random() < 0.7):
            o += lex[i]
    return o[:n]


NUEVAS = {"costumbres con los dos anteriores, sin repetir signo": dos_sin_repetir, "repertorio cuidado de 300 a 5.000 palabras": repertorio_grande}


def tanda(t):
    rs, i, nom = t
    rng, n = np.random.default_rng([SEED, 1000 + i]), sum(map(len, rs))
    x, _ = codificar([s for r in rs for s in r if s is not None])
    p = np.bincount(x) / len(x)
    return [medidas(como_el_trazado(con_errores(NUEVAS[nom](p, n, rng), rng, rng.uniform(0.02, 0.1)), rs), rng) for _ in range(TANDA)]


if __name__ == "__main__":
    rs = renglones()
    F, nom = muestras(rs)
    g, m, s = np.isin(nom, LENGUAS), F.mean(0), F.std(0)
    f = np.mean([medidas(rs, np.random.default_rng(SEED)) for _ in range(20)], axis=0)
    radio = json.loads((RES / "prueba_repertorio_veredicto.json").read_text())["radio"]
    tareas = [(rs, i * TANDAS + j, q) for i, q in enumerate(NUEVAS) for j in range(TANDAS)]
    with ProcessPoolExecutor(8) as ex:
        N = np.array([v for o in ex.map(tanda, tareas) for v in o])
    nn, filas = np.array([t[2] for t in tareas for _ in range(TANDA)]), []
    for q in NUEVAS:
        X = N[nn == q]
        d = np.linalg.norm((X - f) / s, axis=1)
        filas.append([q, len(X), round(float((lengua(F, g, X) > 0.5).mean()), 3), round(float((d <= radio).mean()), 4), *(round(float(v), 3) for v in np.median(X, axis=0))])
    # Si estos inventos entran en la comparación, ¿cuántos de los 15 más parecidos al libro son lengua?
    T, tn = np.concatenate([F, N]), np.concatenate([nom, nn])
    d = np.linalg.norm((T - f) / s, axis=1)
    cerca = tn[np.argsort(d, kind="stable")[:15]]
    filas.append(["de los 15 más parecidos al libro, con estos dentro, son lengua", 15, int(np.isin(cerca, LENGUAS).sum()), "", *[""] * 7])
    guardar(RES / "prueba_repertorio_a_medida.csv", ["texto", "textos", "tomados_por_lengua", "parte_cercana_al_libro", "fuerza_vecinos", "fuerza_a_2", "fuerza_a_3",
                                                     "fuerza_a_4", "repetidos_entre_esperados", "ternas_repetidas_de_mas", "cercania_de_las_repeticiones"], filas)
    for x in filas:
        print(*x, sep=" | ")
    print(list(map(str, cerca)))
