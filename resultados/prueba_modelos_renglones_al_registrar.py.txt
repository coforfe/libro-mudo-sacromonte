"""Prueba 60: ¿distinguen los renglones entre receta y textos reales, si los dos están ajustados al libro?

Uso:
  python3 -I analisis/prueba_modelos_renglones.py . calibrar     # solo textos de los dos modelos
  python3 -I analisis/prueba_modelos_renglones.py . comprobar

Repite la prueba 54 con dos arreglos: no se cuentan los signos ilegibles, y los textos reales son los de la prueba 37, ajustados al libro y con frases que se repiten. Los dos modelos se
escriben en renglones que no parten palabras. En los reales, las frases repetidas empiezan y acaban con palabra entera. En los dos se imita que uno de los bordes se lee peor (prueba 58): en sus
dos últimos signos, el doble de huecos y de errores.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270060
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_receta_renglones as ren  # noqa: E402
import prueba_mas_alla as mas  # noqa: E402
from claves import _arabe, _latin  # noqa: E402
from mas_lenguas import _romance  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from secuencias import con_errores  # noqa: E402
from transcripcion import guardar, palabras_castellano  # noqa: E402

pr, pra, RES, BASE, TEXTOS = ren.pr, ren.ajustados.tres.pra, ren.RES, "prueba_modelos_renglones", 200
CASOS = ("receta que repite sin cambiar", "texto real con frases repetidas")
MEDIDAS = ren.MEDIDAS
_P = {}


def libros():
    """Los mismos libros y en el mismo orden que en la prueba 32, por palabras."""
    if not _P:
        es, ri = palabras_castellano(ROOT), _arabe(ROOT, "openiti_ar_ibnbattuta_rihla.txt")
        W = [es[:int(0.7 * len(es))], ri[int(0.7 * len(ri)):], _arabe(ROOT, "openiti_ar_ibnbaytar_jami.txt"), _latin(ROOT, "pg23306_latin_descartes.txt"),
             _romance(ROOT, "pg1012_it_dante_commedia.txt"), _romance(ROOT, "pg21424_it_boccaccio_comento1.txt"), _romance(ROOT, "ca_curial_texto.txt"), _romance(ROOT, "ca_muntaner_texto.txt")]
        porletras = {"".join(w[:300]): w for w in W}
        for n, (nombre, s) in enumerate(pra.libros()):
            w = next(v for k, v in porletras.items() if "".join(s[:len(k)]) == k)
            ini = np.cumsum([0, *map(len, w)])
            if ini[-1] != len(s):
                sys.exit(f"No casan las palabras de {nombre}")
            _P[n] = (w, ini)
    return _P


def reales(par, largos, rng):
    """Palabras de cada cara: como prueba_reales_ajustados.letras, sin partir ninguna."""
    L = pra.libros()
    w, ini = libros()[int(par[0] * len(L))]
    total, n, K = int(ini[-1]), sum(largos), int(np.exp(np.log(2) + par[5] * np.log(20)))

    def trozo(j, k):
        a = int(np.searchsorted(ini, j, side="right") - 1)
        b = max(a + 1, int(np.searchsorted(ini, j + k)))
        return w[a:b], int(ini[min(b, len(ini) - 1)])

    def frases(j):
        return [trozo(min(total - 60, max(0, j + int(rng.integers(0, 4 * n)))), int(rng.integers(6, 26)))[0] for _ in range(K)]
    j = int(par[1] * (total - 6 * n))
    F, caras = frases(j), []
    for largo in largos:
        if rng.random() < par[3]:
            j = int(rng.integers(0, total - 6 * n))
            F = frases(j)
        cara = []
        while sum(map(len, cara)) < largo + 60:
            if rng.random() < 0.8 * par[4]:
                cara += F[int(rng.integers(K))]
            else:
                t, j = trozo(j, int(rng.integers(6, 26)))
                cara += t
        caras.append(cara)
    return caras


def escribir_real(par, caras_rs, d, rng):
    """Renglones con los signos del libro; el reparto de signos entre letras es el de la prueba 32."""
    caras = []
    for rs, ws in zip(caras_rs, reales(par, [sum(map(len, rs)) for rs in caras_rs], rng)):
        w, filas = iter(ws), []
        for r in rs:
            f = []
            while len(f) < len(r) - 2:
                f += next(w)
            filas.append(f)
        caras.append(filas)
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
                if rng.random() < par[2]:
                    q = fijo.setdefault((antes, c), de[c][int(rng.choice(len(de[c]), p=peso[c]))])
                else:
                    q = de[c][int(rng.choice(len(de[c]), p=peso[c]))]
                f.append(str(signos[q]))
                antes = c
            cara.append(f)
        out.append(cara)
    return out


def control(t):
    caras_rs, d, par, caso, i = t
    rng = np.random.default_rng([SEED, caso, i])
    if caso == 0:
        formas, p, _ = pr.datos(d)
        caras = [f for f, _ in ren.receta_enteras.renglones(par, caras_rs, formas, p, rng)]
    else:
        caras = escribir_real(par, caras_rs, d, rng)
    # Uno de los dos bordes se lee peor: el del final en los textos pares, el del principio en los impares
    plano, mal = [s for c in caras for f in c for s in f], [a >= len(f) - 2 if i % 2 == 0 else a < 2 for c in caras for f in c for a in range(len(f))]
    y, peor, k, hueco, out = con_errores(plano, rng, 0.10), con_errores(plano, rng, 0.20), 0, np.mean([s is None for c in caras_rs for r in c for s in r]), []
    for c in caras:
        cara = []
        for f in c:
            cara.append([None if rng.random() < hueco * (1 + mal[k + a]) else (peor if mal[k + a] else y)[k + a] for a in range(len(f))])
            k += len(f)
        out.append(cara)
    return ren.todas(out, np.random.default_rng([SEED, 9, caso, i]))


def calibrar():
    caras_rs, d, A = mas.libro(), pr.libro(), ren.ajustados.ajustes()
    with ProcessPoolExecutor(6) as ex:
        X = np.array(list(ex.map(control, [(caras_rs, d, A[2 * c][i], c, i) for c in range(2) for i in range(TEXTOS)], chunksize=2)))
    g, voto = np.repeat(range(2), TEXTOS), np.zeros(len(X), int)
    for k in range(5):
        dentro = np.tile(np.arange(TEXTOS) % 5 != k, 2)
        voto[~dentro] = regla(X[dentro], g[dentro])(X[~dentro]).argmax(1)
    guardar(RES / f"{BASE}_controles.csv", ["modelo", *MEDIDAS], [[CASOS[j], *(round(q, 4) for q in x)] for j, x in zip(g, X.tolist())])
    filas = [[m, *(" a ".join(f"{u:.2f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for j in range(2))] for q, m in enumerate(MEDIDAS)]
    acierto = [round(float((voto[g == j] == j).mean()), 2) for j in range(2)]
    filas.append(["la regla acierta", *acierto])
    for k in range(5):
        dentro = np.tile(np.arange(TEXTOS) % 5 != k, 2)
        voto[~dentro] = regla(X[dentro][:, :6], g[dentro])(X[~dentro][:, :6]).argmax(1)
    filas.append(["la regla acierta sin las medidas de los bordes", *(round(float((voto[g == j] == j).mean()), 2) for j in range(2))])
    guardar(RES / f"{BASE}_calibracion.csv", ["medida", *CASOS], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 60, "semilla": SEED,
        "medida_principal": "voto de una regla entre los dos modelos, con las diez medidas de los renglones",
        "acierto_en_controles": dict(zip(CASOS, acierto)),
        "predicciones": {
            "P1": "la regla asigna el libro a la receta: más del 80 % de los votos",
            "P2": "el libro cabe en la receta y no en los textos reales: al menos el 5 % de los textos de una, y menos del 5 % de los otros, son tan raros como él",
            "P3": "sin las cuatro medidas de los bordes, la regla sigue dando más a la receta",
        },
        "que_la_refutaria": "que el libro caiga entre los textos reales",
        "limite_conocido": "el ajuste se hizo en la prueba 37, sin mirar los renglones; un texto real con otra manera de repartir los signos entre las letras podría marcar menos los bordes",
        "ya_visto": "las medidas del libro, en las pruebas 54 y 58: la suma de los bordes, 3.4, queda por debajo de casi todos los textos reales de una primera calibración, así que P1 y P2 no son a ciegas. Aquella calibración no imitaba que un borde se lee peor",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.DictReader(h))
    X, g = np.array([[float(f[m]) for m in MEDIDAS] for f in F]), np.array([CASOS.index(f["modelo"]) for f in F])
    x = np.array(ren.todas(mas.libro(), np.random.default_rng(SEED)))
    voto = regla(X, g)(x)[0]
    filas = [[m, round(float(x[q]), 2), *(" a ".join(f"{u:.2f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for j in range(2))] for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}.csv", ["medida", "libro", *CASOS], filas)
    cabe = [float((ren.lejos(X[g == j], X[g == j]) >= ren.lejos(X[g == j], x)[0]).mean()) for j in range(2)]
    borde = [float((X[g == j][:, 7] >= x[7]).mean()) for j in range(2)]
    guardar(RES / f"{BASE}_votos.csv", ["modelo", "voto", "textos tan raros como el libro", "textos con los bordes tan desiguales"], [[c, *(round(float(q), 3) for q in f)] for c, *f in zip(CASOS, voto, cabe, borde)])
    sin = regla(X[:, :6], g)(x[:6])[0]
    guardar(RES / f"{BASE}_sin_bordes.csv", ["modelo", "voto sin las medidas de los bordes"], [[c, round(float(q), 3)] for c, q in zip(CASOS, sin)])
    print("sin bordes", sin.round(3).tolist())
    ver = {"P1": bool(voto[0] > .8), "P2": cabe[0] >= .05 > cabe[1], "P3": bool(sin[0] > sin[1])}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(voto.round(3).tolist(), "cabe", cabe, "bordes", borde, ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
