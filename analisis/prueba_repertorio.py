"""Prueba 12: ¿se distingue una lengua de un repertorio de palabras inventadas que se repiten?

Uso:
  python3 -I analisis/prueba_repertorio.py . calibrar
  python3 -I analisis/prueba_repertorio.py . comprobar

Compara el libro con textos reales y con seis familias de inventos de parámetros sorteados (inventos.py), con siete medidas que no miran
qué signo es cada uno. Clasifica por los textos más parecidos (vecinos más próximos) y cuenta cuántos textos de cada tipo caen tan cerca
del libro como dos textos de una misma lengua entre sí. Repite la clasificación dejando fuera cada familia, para saber si vale contra
inventos que no ha visto.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270012
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from inventos import FAMILIAS  # noqa: E402
from orden import Trazado, codificar, medir, textos  # noqa: E402
from secuencias import cadenas, como_el_trazado, con_errores, prueba_ternas, ternas  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES = ROOT / "resultados"
SEIS = ("3b", "8a", "4a", "5a", "4b", "5b")
LENGUAS = ["castellano, letras", "árabe, letras sin puntos", "árabe, letras", "árabe, formas según posición, sin puntos", "árabe, formas según posición",
           "castellano, letras, dos signos por letra", "árabe, letras, dos signos por letra"]
MEDIDAS = ["fuerza_vecinos", "fuerza_a_2", "fuerza_a_3", "fuerza_a_4", "repetidos_entre_esperados", "ternas_repetidas_de_mas", "cercania_de_las_repeticiones"]
TANDA, TANDAS_LENGUA, TANDAS_INVENTO, VECES, K, PROCESOS = 25, 6, 12, 100, 15, 8


def medidas(rs, rng, veces=VECES):
    """La fuerza es la información entre dos signos a esa distancia, menos la de los signos barajados, partida por la entropía."""
    x, k = codificar([s for r in rs for s in r if s is not None])
    p = np.bincount(x) / len(x)
    h, f = -(p * np.log2(p)).sum(), []
    for d in (1, 2, 3, 4):
        v = medir(x, k, Trazado(rs, d), rng, veces)
        f.append((v[0] - v[1]) / h)
    v = medir(x, k, Trazado(rs), rng, veces, "repetidos")
    f.append(v[0] / max(v[1], 1e-9))
    v, tr = prueba_ternas(ternas(rs), rng, veces), ternas(rs)
    f.append((v[0] - v[1]) / len(tr))
    lugar, todos = {}, []
    for i, r in enumerate(rs):
        for q in ternas([r]):
            lugar.setdefault(q, []).append(i)
            todos.append(i)
    d = [abs(a - b) for w in lugar.values() for j, a in enumerate(w) for b in w[:j]]
    todos = np.array(todos)
    f.append(float(np.mean(d) / np.abs(todos[:, None] - todos[None]).mean()) if d else 1.0)
    return f


def una_tanda(t):
    """TANDA textos de un tipo, con su propia semilla para que el resultado no dependa del reparto en procesos."""
    rs, i, nom = t
    rng, n, T, out = np.random.default_rng([SEED, i]), sum(map(len, rs)), textos(ROOT), []
    x, _ = codificar([s for r in rs for s in r if s is not None])
    frec = [np.bincount(x) / len(x)] + [np.bincount(y) / len(y) for y in (codificar(s[:20000])[0] for s in T.values())]
    for _ in range(TANDA):
        if nom in FAMILIAS:                     # frecuencias del libro o de una lengua, al azar: no deben delatar el grupo
            s = FAMILIAS[nom](frec[rng.integers(len(frec))], n, rng)
        else:
            b = T[nom.replace(", dos signos por letra", "")]
            j = rng.integers(0, len(b) - n)
            s = b[j:j + n]
            if "dos signos" in nom:
                s = [(c, int(rng.integers(2))) for c in s]
            tabla = {c: q for q, c in enumerate(sorted(set(s)))}
            s = [tabla[c] for c in s]
        out.append(medidas(como_el_trazado(con_errores(s, rng, rng.uniform(0.02, 0.1)), rs), rng))
    return out


def muestras(rs):
    tareas, i = [], 0
    for nom in LENGUAS + list(FAMILIAS):
        for _ in range(TANDAS_INVENTO if nom in FAMILIAS else TANDAS_LENGUA):
            tareas.append((rs, i, nom))
            i += 1
    with ProcessPoolExecutor(PROCESOS) as ex:
        F = np.array([f for o in ex.map(una_tanda, tareas) for f in o])
    return F, np.array([t[2] for t in tareas for _ in range(TANDA)])


def lengua(F, g, X, mismo=False):
    """Proporción de lengua entre los K textos más parecidos, con los dos grupos igual de probables."""
    m, s = F.mean(0), F.std(0)
    d = np.linalg.norm(((X - m) / s)[:, None] - ((F - m) / s)[None], axis=2)
    if mismo:
        np.fill_diagonal(d, np.inf)
    v = g[np.argsort(d, axis=1, kind="stable")[:, :K]].sum(1)
    a, b = v / g.sum(), (K - v) / (~g).sum()
    return a / (a + b)


def acierto(F, nom):
    g = np.isin(nom, LENGUAS)
    ok = (lengua(F, g, F, True) > 0.5) == g
    filas = []
    for n in dict.fromkeys(nom):
        q = nom != n
        filas.append([n, round(float(ok[nom == n].mean()), 3), round(float(((lengua(F[q], g[q], F[nom == n]) > 0.5) == g[nom == n]).mean()), 3),
                      *(round(float(v), 3) for v in np.median(F[nom == n], axis=0))])
    return float((ok[g].mean() + ok[~g].mean()) / 2), filas


CAB = ["texto", "bien_clasificado", "bien_clasificado_sin_haber_visto_ese_tipo", *MEDIDAS]


def renglones():
    return [r for v in cadenas(RES, SEIS).values() for r in v]


def calibrar():
    F, nom = muestras(renglones())
    a, filas = acierto(F, nom)
    guardar(RES / "prueba_repertorio_calibracion.csv", CAB, filas)
    for f in filas:
        print(*f, sep=" | ")
    print("acierto medio", round(a, 3))
    pred = {
        "prueba": 12, "semilla": SEED, "acierto_en_calibracion": round(a, 3),
        "medida_principal": "proporción de lengua entre los 15 textos más parecidos al libro, con los dos grupos igual de probables",
        "predicciones": {
            "P1": "el libro queda del lado de la lengua: más de 0.5",
            "P2": "y con claridad: 0.9 o más",
            "P3": "en ninguna familia de inventos llega al 1 % la parte de textos tan cercanos al libro como dos textos de una misma lengua entre sí",
        },
        "que_la_refutaria": "que el libro quede del lado de los inventos, o que alguna familia dé con facilidad textos como él",
        "limite_conocido": "con un tipo de invento que no ha visto acierta entre el 33 y el 100 % de las veces, según el tipo: el resultado solo vale contra estas seis familias",
        "ya_visto": "las medidas del libro en la prueba 11 y que tres repertorios sencillos se repetían de otra manera; no esta comparación",
    }
    (RES / "prueba_repertorio_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    rng, rs = np.random.default_rng(SEED), renglones()
    F, nom = muestras(rs)
    g = np.isin(nom, LENGUAS)
    f = np.mean([medidas(rs, rng) for _ in range(20)], axis=0)
    pl = float(lengua(F, g, f[None])[0])
    m, s = F.mean(0), F.std(0)
    Z, z = (F - m) / s, (f - m) / s
    entre = np.concatenate([np.linalg.norm(A[:, None] - A[None], axis=2)[np.triu_indices(len(A), 1)] for A in (Z[nom == n] for n in LENGUAS)])
    radio, d = float(np.median(entre)), np.linalg.norm(Z - z, axis=1)
    filas = [["Libro Mudo (seis caras)", "", round(pl, 3), "", *(round(float(v), 3) for v in f)]]
    for n in dict.fromkeys(nom):
        q = nom == n
        filas.append([n, int(q.sum()), round(float(np.median(lengua(F, g, F, True)[q])), 3), round(float((d[q] <= radio).mean()), 4),
                      *(round(float(v), 3) for v in np.median(F[q], axis=0))])
    guardar(RES / "prueba_repertorio.csv", ["texto", "textos", "parte_de_lengua", "parte_cercana_al_libro", *MEDIDAS], filas)
    cerca = np.argsort(d, kind="stable")[:K]
    guardar(RES / "prueba_repertorio_mas_parecidos.csv", ["puesto", "texto", "distancia"], [[i + 1, nom[j], round(float(d[j]), 3)] for i, j in enumerate(cerca)])
    peor = max(float((d[nom == n] <= radio).mean()) for n in FAMILIAS)
    ver = {"parte_de_lengua": round(pl, 3), "radio": round(radio, 3), "familia_mas_cercana": round(peor, 4), "P1": pl > 0.5, "P2": pl >= 0.9, "P3": peor < 0.01}
    (RES / "prueba_repertorio_veredicto.json").write_text(json.dumps(ver, indent=1) + "\n", encoding="utf-8")
    for x in filas:
        print(*x, sep=" | ")
    print([nom[j] for j in cerca], ver, sep="\n")


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
