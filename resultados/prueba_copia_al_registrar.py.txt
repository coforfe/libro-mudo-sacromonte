"""Prueba 28: ¿se copia lo que se acaba de escribir?

Uso:
  python3 -I analisis/prueba_copia.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_copia.py . comprobar

Quien inventa un texto suele mirar lo que acaba de escribir y repetirlo con cambios. Si es así, los renglones se parecen más cuanto más cerca están. Se
miden los signos y las secuencias de tres que comparten los renglones seguidos y los separados por uno, frente a desordenar los renglones de
cada cara, y a qué distancia vuelven las secuencias. Todo va descontado del largo: la lámina es redonda, y dos renglones seguidos miden casi lo
mismo. También entran las dos medidas de la prueba 26. Se compara con textos reales, con inventos que copian y con inventos que no.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270028
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_caras_iguales as pi  # noqa: E402
from inventos import FAMILIAS  # noqa: E402
from orden import codificar  # noqa: E402
from secuencias import cadenas, con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES = ROOT / "resultados"
MEDIDAS = ("signos, renglón siguiente", "signos, dos renglones después", "secuencias, renglón siguiente", "secuencias, dos renglones después",
           "secuencias a menos de 20 signos", "secuencias a 20-60 signos", "cambio de frecuencias entre caras", "repeticiones en la misma cara")
pi.VECES = 300
GRUPOS = {"texto real": ("árabe", "castellano", "catalán", "italiano", "latín"), "copia lo anterior": ("copia con cambios", "palabras con variaciones"),
          "invento sin copia": ("costumbres con los dos anteriores", "repertorio de palabras inventadas", "repertorio cuidado", "costumbres entre vecinos")}
TIPOS = [(g, t) for g, ts in GRUPOS.items() for t in ts]
VECES, TEXTOS = 1000, {"texto real": 24, "copia lo anterior": 60, "invento sin copia": 30}


def medir(caras_rs, rng):
    """z de cada medida; las de distancia son logaritmos: secuencias que vuelven a esa distancia frente a lo esperado en su cara."""
    rs, cara = [r for v in caras_rs.values() for r in v], np.array([i for i, v in enumerate(caras_rs.values()) for _ in v])
    tabla = {s: i for i, s in enumerate(sorted({s for r in rs for s in r if s is not None}, key=str))}
    n, F, T, k, donde, sitio, u = len(rs), np.zeros((len(rs), len(tabla))), np.zeros((len(rs), len(rs))), np.zeros(len(rs)), {}, [], 0
    for i, r in enumerate(rs):
        for j, s in enumerate(r):
            if s is not None:
                F[i, tabla[s]] += 1
            if j + 2 < len(r) and None not in r[j:j + 3]:
                donde.setdefault(tuple(r[j:j + 3]), []).append((i, u + j))
                sitio.append((i, u + j))
                k[i] += 1
        u += len(r)
    S = np.zeros((n, n))
    for c in range(cara.max() + 1):
        m = cara == c
        p = F[m].sum(0) / F[m].sum()
        f, z = F[m][:, p > 0], F[m].sum(1, keepdims=True)
        r = (f - z * p[p > 0]) / np.sqrt(p[p > 0] * np.maximum(z, 1))
        S[np.ix_(m, m)] = r @ r.T
    for v in donde.values():
        for a, (i, _) in enumerate(v):
            for j, _ in v[a + 1:]:
                T[i, j] += 1
                T[j, i] += i != j
    T = T / np.sqrt(np.maximum(np.outer(k, k), 1))
    out = []
    for M in (S, T):
        for d in (1, 2):
            a = np.where(cara[:-d] == cara[d:])[0]
            nulo = np.empty(VECES)
            for q in range(VECES):
                o = np.lexsort((rng.random(n), cara))
                nulo[q] = M[o[a], o[a + d]].sum()
            out.append(float((M[a, a + d].sum() - nulo.mean()) / (nulo.std() + 1e-9)))
    L, X = np.array(sitio), []
    for v in donde.values():
        X += [abs(b - a) for q, (i, a) in enumerate(v) for j, b in v[q + 1:] if cara[i] == cara[j]]
    X = np.array(X or [0])
    Y = np.concatenate([np.abs(w[:, None] - w[None])[np.triu_indices(len(w), 1)] for c in range(cara.max() + 1) for w in [L[cara[L[:, 0]] == c, 1]]])
    for a, b in ((3, 20), (20, 60)):
        out.append(float(np.log((((X >= a) & (X < b)).mean() + 0.01) / (((Y >= a) & (Y < b)).mean() + 0.01))))
    return out + [z for z, _ in pi.medir(caras_rs, rng)]


def control(t):
    caras_rs, grupo, tipo, i = t
    rng = np.random.default_rng([SEED, i])
    total = sum(len(r) for v in caras_rs.values() for r in v)
    if grupo == "texto real":
        L = pi.libros()[tipo]
        s = L[int(rng.integers(len(L)))]
        j = int(rng.integers(0, len(s) - total))
        x = list(s[j:j + total])
    else:
        c, _ = codificar([s for v in caras_rs.values() for r in v for s in r if s is not None])
        x = FAMILIAS[tipo](np.bincount(c) / len(c), total, rng)
    y, out, k = con_errores([str(a) for a in x], rng, 0.10), {}, 0
    for c, rs in caras_rs.items():
        out[c] = []
        for r in rs:
            out[c].append([None if s is None else y[k + j] for j, s in enumerate(r)])
            k += len(r)
    return medir(out, rng)


def voto(v, X, y, fuera=None):
    m, s = X.mean(0), X.std(0) + 1e-9
    d = (((X - np.array(v)) / s) ** 2).sum(1)
    if fuera is not None:
        d[fuera] = np.inf
    # Cada grupo pesa lo mismo aunque tenga más textos
    peso = {g: 1 / (y == g).sum() for g in GRUPOS}
    w = y[np.argsort(d)[:15]]
    t = sum(peso[g] for g in w)
    return {g: float(sum(peso[a] for a in w if a == g) / t) for g in GRUPOS}


def calibrar():
    caras_rs = cadenas(RES, tuple(pi.CARAS))
    t = [(caras_rs, g, x, 1000 * q + i) for q, (g, x) in enumerate(TIPOS) for i in range(TEXTOS[g])]
    with ProcessPoolExecutor(8) as ex:
        X = np.array(list(ex.map(control, t, chunksize=4)))
    y, tipo = np.array([a[1] for a in t]), np.array([a[2] for a in t])
    bien, filas = np.array([max(v := voto(X[i], X, y, i), key=v.get) == y[i] for i in range(len(y))]), []
    for g, x in TIPOS:
        m = (y == g) & (tipo == x)
        filas.append([g, x, int(m.sum()), *(f"{a:.2f} [{b:.2f}, {c:.2f}]" for b, a, c in np.percentile(X[m], [5, 50, 95], axis=0).T), round(float(bien[m].mean()), 3)])
        print(*filas[-1], sep=" | ")
    guardar(RES / "prueba_copia_calibracion.csv", ["grupo", "tipo", "textos", *MEDIDAS, "bien_clasificados"], filas)
    guardar(RES / "prueba_copia_perfiles.csv", ["grupo", "tipo", *MEDIDAS], [[a, b, *(round(float(q), 4) for q in v)] for a, b, v in zip(y, tipo, X)])
    pred = {
        "prueba": 28, "semilla": SEED,
        "medida_principal": "parecido entre renglones cercanos de la misma cara, en cinco medidas, comparado con textos reales, inventos que copian e inventos que no",
        "acierto_por_grupo": {g: round(float(bien[y == g].mean()), 3) for g in GRUPOS},
        "predicciones": {
            "P1": "los renglones seguidos comparten más secuencias de tres signos de lo esperado: z por encima de 2",
            "P2": "el libro se parece más a los textos reales que a los inventos que copian",
            "P3": "las secuencias no vuelven a menos de 20 signos más que en el 95 % de los textos reales",
        },
        "que_la_refutaria": "que el libro quede entre los inventos que copian",
        "limite_conocido": "el orden de las caras no se sabe, así que solo se compara dentro de cada cara; los inventos son de ordenador",
        "ya_visto": "la prueba 26, de donde salen las dos últimas medidas; su añadido sobre renglones seguidos no vale, porque no descontaba el largo del renglón",
    }
    (RES / "prueba_copia_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(pred["acierto_por_grupo"])


def comprobar():
    import csv
    with (RES / "prueba_copia_perfiles.csv").open(encoding="utf-8") as h:
        P = list(csv.DictReader(h))
    X, y = np.array([[float(f[m]) for m in MEDIDAS] for f in P]), np.array([f["grupo"] for f in P])
    v = medir(cadenas(RES, tuple(pi.CARAS)), np.random.default_rng(SEED))
    w, real = voto(v, X, y), X[y == "texto real"]
    filas = [[m, round(a, 2), *(round(float(q), 2) for g in GRUPOS for q in np.percentile(X[y == g][:, i], [5, 95]))] for i, (m, a) in enumerate(zip(MEDIDAS, v))]
    guardar(RES / "prueba_copia.csv", ["medida", "libro", *(f"{g}, {p} %" for g in GRUPOS for p in (5, 95))], filas)
    ver = {**{g: round(a, 3) for g, a in w.items()}, "P1": v[2] > 2, "P2": w["texto real"] > w["copia lo anterior"], "P3": v[4] <= float(np.percentile(real[:, 4], 95))}
    (RES / "prueba_copia_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
