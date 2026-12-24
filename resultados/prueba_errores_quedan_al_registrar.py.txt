"""Prueba 73: ¿cuántos errores quedan donde coinciden las dos lecturas?

Uso:
  python3 -I analisis/prueba_errores_quedan.py . calibrar     # solo renglones dibujados, donde se conoce la solución
  python3 -I analisis/prueba_errores_quedan.py . comprobar

Las pruebas usan los signos en que coinciden dos lecturas, pero los lectores pueden equivocarse juntos. Los renglones dibujados de las pruebas 31 y 36 los leyeron cuatro lectores, dos y dos. Ahí se ve
cuántas veces se equivoca una pareja que coincide, y cuántas la contradice otra pareja que también coincide. Con la relación entre las dos cosas, lo que contradicen las lecturas nuevas
de la prueba 64 a las antiguas da una idea de los errores que quedan en el libro.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

SEED = 20270073
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_confundibles as con  # noqa: E402
import prueba_lectores as pl  # noqa: E402
import prueba_releer_bordes as rel  # noqa: E402
from secuencias import CARAS, NUEVOS  # noqa: E402
from transcripcion import CUERPOS, emparejar, guardar, leer  # noqa: E402

RES, BASE, VECES = ROOT / "resultados", "prueba_errores_quedan", 5000
DIBUJOS = {"z2": ("prueba_protocolo", ("v3", "v4")), "z3": ("prueba_protocolo5", ("v3", "v5"))}
forma = rel.forma


def dibujados():
    """[(renglón, coincide A, A acierta, coincide B, A y B dan lo mismo)] por signo dibujado y por cada manera de elegir la primera pareja."""
    out = []
    for z, (base, vs) in DIBUJOS.items():
        sol = leer(RES / f"{base}_solucion.csv", z)
        L = [[leer(RES / f"{base}_{v}_lector{p}.csv", z, pl.TODOS) for p in (1, 2)] for v in vs]
        for r, s in sol.items():
            M = [[{j: forma(lec[r][i]) for i, j in emparejar(lec.get(r, []), s) if i is not None and j is not None} for lec in par] for par in L]
            for a, b in ((0, 1), (1, 0)):
                for j, v in enumerate(s):
                    x, y = ([m.get(j) for m in M[q]] for q in (a, b))
                    ca, cb = (q[0] is not None and q[0] == q[1] for q in (x, y))
                    out.append((f"{z}.{r}", ca, ca and x[0] == forma(v), cb, ca and cb and x[0] == y[0]))
    return out


def tasas(F):
    """(errores donde coincide A, contradicciones donde coinciden A y B)"""
    a = [f for f in F if f[1]]
    d = [f for f in a if f[3]]
    return np.mean([not f[2] for f in a]), np.mean([not f[4] for f in d])


def remuestrear(F, rng):
    g = sorted({f[0] for f in F})
    de = {k: [f for f in F if f[0] == k] for k in g}
    return [f for k in rng.choice(g, len(g)) for f in de[k]]


def razones(F, rng, veces=VECES):
    out = []
    for _ in range(veces):
        e, d = tasas(remuestrear(F, rng))
        out.append(e / max(d, 0.004))
    return np.array(out)


def calibrar():
    F, rng, filas = dibujados(), np.random.default_rng(SEED), []
    for n, q in (("los dos grupos de dibujos", F), ("prueba 31", [f for f in F if f[0][:2] == "z2"]), ("prueba 36", [f for f in F if f[0][:2] == "z3"])):
        e, d = tasas(q)
        r = razones(q, rng, 1000)
        filas.append([n, sum(f[1] for f in q), round(float(e), 3), round(float(d), 3), round(float(e / d), 2), " a ".join(f"{u:.2f}" for u in np.percentile(r, [5, 50, 95]))])
        print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}_calibracion.csv", ["renglones dibujados", "signos en que coincide la pareja (contando las dos parejas)", "errores donde coincide", "la contradice la otra pareja", "errores por contradicción", "del 5 al 95 %"], filas)
    pred = {
        "prueba": 73, "semilla": SEED,
        "medida_principal": "errores que quedan en los signos del centro del renglón en que coinciden las dos lecturas",
        "errores_por_contradiccion_en_los_dibujos": filas[0][4],
        "predicciones": {
            "P1": "en el centro de los renglones quedan entre un 2 y un 10 % de errores (valor central)",
            "P2": "en los dos últimos signos de la derecha quedan al menos el doble que en el centro",
            "P3": "al menos la mitad de las contradicciones son entre formas que ya se sabía que se confunden (los grupos de la prueba 70)",
        },
        "que_la_refutaria": "que las lecturas nuevas contradigan a las antiguas mucho más de lo que dicen los dibujos",
        "limite_conocido": "todos los lectores son el mismo modelo, y supone que se equivocan juntos en las fotos tanto como en los dibujos; una persona podría ver errores que aquí no se notan",
        "ya_visto": "la prueba 64: las lecturas nuevas contradicen a las antiguas en el 3 % de los signos del centro en que coinciden las dos parejas y en el 8 % de los del borde derecho",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def fotos():
    """[(sitio, trozo, forma antigua, forma nueva)] donde coinciden las dos parejas de lecturas."""
    T = {int(f["trozo"]): f for f in csv.DictReader((RES / "prueba_releer_bordes_trozos.csv").open(encoding="utf-8"))}
    L = [leer(RES / f"prueba_releer_bordes_z4_lector{p}.csv", "z4", CUERPOS + NUEVOS) for p in (1, 2)]
    viejas, out = {c: rel.bor.lecturas(c) for c in CARAS}, []
    for n, t in T.items():
        ps, a = viejas[t["cara"]][int(t["renglon"])], float(t["desde"])
        v = [(float(np.mean([q["x"] for q in p if q])) - a, i, p) for i, p in enumerate(ps)]
        v = [q for q in v if rel.MARGEN - 2 <= q[0] <= float(t["hasta"]) - a - rel.MARGEN + 2]
        guia = [{"x": x, "cuerpo": (p[0] or p[1])["cuerpo"]} for x, _, p in v]
        m = []
        for lec in L:
            s = sorted(lec.get(n, []), key=lambda q: q["x"])
            m.append({j: forma(s[i]) for i, j in emparejar(s, guia) if i is not None and j is not None})
        for j, (_, i, p) in enumerate(v):
            if p[0] and p[1] and forma(p[0]) == forma(p[1]) and m[0].get(j) is not None and m[0].get(j) == m[1].get(j):
                sitio = "centro" if t["sitio"] == "centro" else "dos últimos de la derecha" if t["sitio"] == "derecha" and len(ps) - i <= 2 else "dos primeros de la izquierda" if t["sitio"] == "izquierda" and i < 2 else None
                if sitio:
                    out.append((sitio, n, forma(p[0]), m[0][j]))
    return out


def comprobar():
    rng, F, V = np.random.default_rng(SEED), dibujados(), fotos()
    e, d = tasas(F)
    k, filas, val = razones(F, rng), [], {}
    for s in ("centro", "dos primeros de la izquierda", "dos últimos de la derecha"):
        q = [v for v in V if v[0] == s]
        x, tr = np.array([v[2] != v[3] for v in q]), np.array([v[1] for v in q])
        u = np.unique(tr)
        b = np.array([np.concatenate([x[tr == t] for t in rng.choice(u, len(u))]).mean() for _ in range(VECES)])
        val[s] = float(x.mean() * e / d)
        filas.append([s, len(q), int(x.sum()), round(float(x.mean()), 3), round(val[s], 3), " a ".join(f"{w:.3f}" for w in np.percentile(b * k, [5, 95]))])
        print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}.csv", ["sitio", "signos en que coinciden las dos parejas", "contradicciones", "parte", "errores que quedarían", "del 5 al 95 %"], filas)
    mal = [v for v in V if v[2] != v[3]]
    cerca = [con.junta(v[2], "grupos amplios")[0] == con.junta(v[3], "grupos amplios")[0] for v in mal]
    guardar(RES / f"{BASE}_contradicciones.csv", ["sitio", "trozo", "antigua", "nueva", "se sabía que se confunden"], [[v[0], v[1], ".".join(v[2]), ".".join(v[3]), "sí" if c else "no"] for v, c in zip(mal, cerca)])
    ver = {"P1": .02 <= val["centro"] <= .10, "P2": val["dos últimos de la derecha"] >= 2 * val["centro"], "P3": float(np.mean(cerca)) >= .5}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(mal), "contradicciones;", sum(cerca), "entre formas parecidas", ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
