"""Prueba 30: ¿cuántas letras habría si los puntos distinguen signos, como en árabe?

Uso:
  python3 -I analisis/prueba_letras_con_puntos.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_letras_con_puntos.py . comprobar

Si dos signos de igual forma y distintos puntos son letras distintas, tendrán vecinos distintos. Se prueba con cuatro maneras de contar los puntos (si los hay,
en qué sitio, cuántos, y todo junto) y después forma a forma. Controles: letras árabes, letras repartidas en los signos del libro y puntos de adorno.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270030
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_puntos as pp  # noqa: E402
from orden import esqueleto, textos  # noqa: E402
from prueba_cola import mi_condicional  # noqa: E402
from secuencias import como_el_trazado, con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES = ROOT / "resultados"
CASOS = ("letras árabes", "letras con los signos del libro", "puntos de adorno")


def sitio(p):
    a, b = (0, 0) if p == "0" else map(int, p.split(","))
    return f"{int(a > 0)}{int(b > 0)}"


def numero(p):
    return "0" if p == "0" else str(sum(map(int, p.split(","))))


MANERAS = {"si hay puntos": lambda p: str(int(p != "0")), "en qué sitio": sitio, "cuántos": numero, "sitio y número": lambda p: p}
TEXTOS, VECES, MINIMO, VARIANTE = 60, 1000, 40, 8


def filas_de(rs):
    """[(forma, puntos, forma anterior, forma siguiente)], con '' donde no hay vecino."""
    return [(s[0], s[1], r[i - 1][0] if i and r[i - 1] else "", r[i + 1][0] if i + 1 < len(r) and r[i + 1] else "") for r in rs for i, s in enumerate(r) if s]


def num(v):
    return np.unique(np.array(v, dtype=str), return_inverse=True)[1]


def informa(v, manera, rng):
    """z y p de lo que dicen los puntos, contados así, sobre los dos vecinos, a forma igual."""
    v = sorted(v, key=lambda s: s[0])
    f, d = num([s[0] for s in v]), num([MANERAS[manera](s[1]) for s in v])
    m = d[np.argsort(rng.random((VECES, len(v))) + f, axis=1)]
    real, nulo = 0.0, np.zeros(VECES)
    for q in (2, 3):
        x, ok = num([s[q] for s in v]), np.array([s[q] != "" for s in v])
        real += mi_condicional(d[None][:, ok], x[ok], f[ok])[0]
        nulo += mi_condicional(m[:, ok], x[ok], f[ok])
    return float((real - nulo.mean()) / (nulo.std() + 1e-12)), float((1 + (nulo >= real - 1e-12).sum()) / (VECES + 1))


def medir(rs, rng):
    v = filas_de(rs)
    todo = [informa(v, m, rng) for m in MANERAS]
    por = []
    for f in sorted({s[0] for s in v}):
        w = [s for s in v if s[0] == f]
        c = {}
        for s in w:
            c[s[1]] = c.get(s[1], 0) + 1
        w = [s for s in w if c[s[1]] >= VARIANTE]
        n = len({s[1] for s in w})
        if len(w) >= MINIMO and n > 1:
            por.append((f, len(w), n, *informa(w, "sitio y número", rng)))
    # Corrección de Benjamini y Hochberg al 5 %
    p, corte = sorted(q[4] for q in por), 0.0
    for i, a in enumerate(p, 1):
        if a <= 0.05 * i / len(p):
            corte = a
    distinguen = [q for q in por if q[4] <= corte]
    frec = lambda k: sum(n > 1 for n in np.unique([str(k(s)) for s in v], return_counts=True)[1])      # noqa: E731
    return {"todo": todo, "por": por, "comprobables": len(por), "distinguen": len(distinguen), "formas": int(frec(lambda s: s[0])), "formas_y_puntos": int(frec(lambda s: s[:2])),
            "letras": int(frec(lambda s: s[0])) + sum(q[2] - 1 for q in distinguen), "corte": corte}


def control(t):
    rs, caso, i = t
    rng, T, n = np.random.default_rng([SEED, i]), textos(ROOT), sum(map(len, rs))
    if caso == CASOS[0]:
        s = T["árabe, formas según posición"]
        j = int(rng.integers(0, len(s) - n))
        v = [(esqueleto(f), pp.PUNTOS.get(f[0], "0")) for f in s[j:j + n]]
    else:
        # Letras con su posición, repartidas entre los signos del libro según lo frecuentes que son
        s = T["árabe, formas según posición"]
        j = int(rng.integers(0, len(s) - n))
        x, usadas = s[j:j + n], [c for r in rs for c in r if c]
        frec = sorted(set(usadas), key=lambda c: (-usadas.count(c), c))
        letras = sorted(set(x), key=lambda c: (-x.count(c), c))
        o = sorted(range(len(frec)), key=lambda q: q + 6 * rng.random())
        a = {c: frec[o[q]] if q < len(o) else (c, "0") for q, c in enumerate(letras)}
        v = [a[c] for c in x]
        if caso == CASOS[2]:
            for b in sorted({c[0] for c in v}):
                w = [q for q, c in enumerate(v) if c[0] == b]
                for q, d in zip(w, [v[u][1] for u in rng.permutation(w)]):
                    v[q] = (b, d)
    if i % 2:
        v = v[::-1]
    y = np.empty(n, dtype=object)
    y[:] = v
    return medir(como_el_trazado(list(con_errores(y, rng, 0.10)), rs), rng)


def calibrar():
    rs = pp.libro()
    t = [(rs, c, 1000 * q + i) for q, c in enumerate(CASOS) for i in range(TEXTOS)]
    with ProcessPoolExecutor(8) as ex:
        V = list(ex.map(control, t, chunksize=3))
    filas = []
    for q, c in enumerate(CASOS):
        w = V[q * TEXTOS:(q + 1) * TEXTOS]
        parte = [a["distinguen"] / max(1, a["comprobables"]) for a in w]
        filas.append([c, TEXTOS, *(round(float(np.median([a["todo"][i][0] for a in w])), 1) for i in range(4)), *(round(float(np.mean([a["todo"][i][1] <= .01 for a in w])), 2) for i in range(4)),
                      round(float(np.median([a["comprobables"] for a in w])), 1), *(round(float(b), 2) for b in np.percentile(parte, [5, 50, 95])),
                      round(float(np.median([a["formas"] for a in w])), 1), round(float(np.median([a["formas_y_puntos"] for a in w])), 1)])
        print(*filas[-1], sep=" | ")
    guardar(RES / "prueba_letras_con_puntos_calibracion.csv", ["control", "textos", *(f"z, {m}" for m in MANERAS), *(f"detectado, {m}" for m in MANERAS), "formas_comprobables",
                                                              "parte_que_distingue_5", "parte_que_distingue_mediana", "parte_que_distingue_95", "formas", "formas_y_puntos"], filas)
    pred = {
        "prueba": 30, "semilla": SEED,
        "medida_principal": "información entre los puntos y los dos signos vecinos a forma igual, y formas en que los puntos cambian los vecinos",
        "predicciones": {
            "P1": "el sitio de los puntos (encima o debajo) informa sobre los vecinos: p de 0.01 o menos",
            "P2": "en tres formas o más, los signos con distintos puntos tienen vecinos distintos (con corrección al 5 %)",
            "P3": "la parte de formas en que distinguen queda por debajo de la mediana de los controles con letras",
        },
        "que_la_refutaria": "que los puntos no digan nada de los vecinos en ninguna forma: serían adorno",
        "limite_conocido": "solo se pueden comprobar formas frecuentes y con al menos dos maneras de llevar puntos",
        "ya_visto": "la prueba 25: a forma igual, los puntos dependen de los vecinos, con menos fuerza que en los controles",
    }
    (RES / "prueba_letras_con_puntos_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    import csv
    with (RES / "prueba_letras_con_puntos_calibracion.csv").open(encoding="utf-8") as h:
        med = {f["control"]: float(f["parte_que_distingue_mediana"]) for f in csv.DictReader(h)}
    r = medir(pp.libro(), np.random.default_rng(SEED))
    guardar(RES / "prueba_letras_con_puntos.csv", ["manera_de_contar", "z", "p"], [[m, round(z, 2), round(p, 4)] for m, (z, p) in zip(MANERAS, r["todo"])])
    guardar(RES / "prueba_letras_con_puntos_por_forma.csv", ["forma", "signos", "variantes", "z", "p", "distingue"],
            [[f, n, k, round(z, 2), round(p, 4), "sí" if p <= r["corte"] else "no"] for f, n, k, z, p in sorted(r["por"], key=lambda q: q[4])])
    parte = r["distinguen"] / max(1, r["comprobables"])
    ver = {k: r[k] for k in ("comprobables", "distinguen", "formas", "formas_y_puntos", "letras")}
    ver |= {"parte_que_distingue": round(parte, 3), "P1": r["todo"][1][1] <= .01, "P2": r["distinguen"] >= 3, "P3": parte < min(med[CASOS[0]], med[CASOS[1]])}
    (RES / "prueba_letras_con_puntos_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for m, q in zip(MANERAS, r["todo"]):
        print(m, *q, sep=" | ")
    for q in r["por"]:
        print(*q, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
