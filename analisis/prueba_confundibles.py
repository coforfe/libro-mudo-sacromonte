"""Prueba 70: ¿se mantienen los resultados si se juntan los signos que los lectores confunden?

Uso:
  python3 -I analisis/prueba_confundibles.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_confundibles.py . comprobar

Si las repeticiones o el parecido entre láminas vinieran de cómo se confunden unos signos con otros, cambiarían al tratarlos como uno solo. Se juntan las formas que más confunden entre sí las dos lecturas, de
tres maneras: solo las más parecidas, grupos amplios, y sin mirar la cola. Al juntarlas, las lecturas coinciden en más signos. Se repiten tres resultados: los trozos repetidos (prueba 59), el
parecido entre láminas seguidas (48) y el borde derecho marcado (50).
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270070
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_laminas as lam  # noqa: E402
import prueba_lectura_borde as bor  # noqa: E402
import textos_renglones as tr  # noqa: E402
from secuencias import CARAS, NUEVOS, markov  # noqa: E402
from transcripcion import guardar  # noqa: E402

mas, RES, BASE, TEXTOS = tr.mas, ROOT / "resultados", "prueba_confundibles", 60
CORTAN = (*NUEVOS, "XX", "OT")
CERCA = ({"CG", "RO", "OK"}, {"UN", "HI"}, {"GR", "HD"}, {"PI", "PC"}, {"TE", "CR"}, {"LA", "LI"})
LEJOS = ({"CG", "RO", "OK", "CH"}, {"UN", "HI", "PI", "PC", "TR"}, {"GR", "HD", "TE", "CR"}, {"LA", "LI"}, {"D1", "NN"})
COLAS = ({"S", "I"}, {"P", "B"}, {"0", "O"})
MANERAS = {"sin juntar": ((), ()), "las más parecidas": (CERCA, COLAS), "grupos amplios": (LEJOS, COLAS), "sin mirar la cola": (CERCA, None)}


def junta(f, manera):
    """Forma (cuerpo, cola) después de juntar."""
    if f is None:
        return None
    cuerpos, colas = MANERAS[manera]
    a = next((min(g) for g in cuerpos if f[0] in g), f[0])
    return a, "" if colas is None else next((min(g) for g in colas if f[1] in g), f[1])


def libro(manera):
    """{cara: renglones}: signos en que coinciden las dos lecturas después de juntar."""
    out = {}
    for c in CARAS:
        out[c] = []
        for ps in bor.lecturas(c).values():
            r = []
            for x, y in ps:
                a, b = (junta(bor.forma(s), manera) if s and s["cuerpo"] not in CORTAN else None for s in (x, y))
                r.append(a if a is not None and a == b else None)
            out[c].append(r)
    return out


def medir(d, rng, veces=5000):
    m = mas.medir(list(d.values()), rng, veces)
    v = lam.medir(d)
    z, p = bor.ext.medir([r for rs in d.values() for r in rs], np.random.default_rng(bor.ext.SEED))[2]
    return [sum(s is not None for rs in d.values() for r in rs for s in r), len({s for rs in d.values() for r in rs for s in r if s is not None}), m[0][2], m[0][3], m[0][4], max(v[0], v[2]), min(v[1], v[3]), z, p]


def control(t):
    """Texto hecho solo con las parejas de cada cara, y juntado después: ¿aparecen ternas que no hay? p en cada manera."""
    d, i = t
    rng, caras = np.random.default_rng([SEED, i]), []
    for rs in d.values():
        x, k, c = markov(rs, sum(map(len, rs)), rng), 0, []
        for r in rs:
            c.append([None if s is None else x[k + a] for a, s in enumerate(r)])
            k += len(r)
        caras.append(c)
    return [mas.medir([[[junta(s, m) for s in r] for r in rs] for rs in caras], rng, 300)[0][3:] for m in MANERAS]


def calibrar():
    with ProcessPoolExecutor(6) as ex:
        X = np.array(list(ex.map(control, [(libro("sin juntar"), i) for i in range(TEXTOS)], chunksize=3)))
    filas = [[m, TEXTOS, " a ".join(f"{u:.1f}" for u in np.percentile(X[:, j, 0], [5, 50, 95])), round(float((X[:, j, 1] <= .01).mean()), 2)] for j, m in enumerate(MANERAS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["manera de juntar", "textos hechos solo con parejas", "z de las ternas", "falsa alarma: p de 0.01 o menos"], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 70, "semilla": SEED,
        "medida_principal": "z y p de los tres resultados después de juntar los signos que se confunden",
        "falsa_alarma": {f[0]: f[2:] for f in filas},
        "predicciones": {
            "P1": "las ternas repetidas se mantienen de las tres maneras: p de 0.01 o menos, y z mayor que la del 95 % de los textos hechos solo con parejas",
            "P2": "el parecido entre láminas seguidas se mantiene de las tres maneras: p de 0.05 o menos",
            "P3": "el borde derecho marcado se mantiene en al menos dos de las tres: p de 0.05 o menos",
        },
        "que_la_refutaria": "que alguno de los tres resultados desaparezca al juntar",
        "limite_conocido": "los grupos se eligieron a mano mirando qué confunden las dos lecturas; juntar también borra diferencias verdaderas",
        "ya_visto": "los tres resultados sin juntar, y qué formas se confunden; nada con las formas juntas",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def uno(m):
    return [m, *medir(libro(m), np.random.default_rng(SEED))]


def comprobar():
    with ProcessPoolExecutor(4) as ex:
        F = list(ex.map(uno, MANERAS))
    filas = [[f[0], *(round(float(v), q) for v, q in zip(f[1:], (0, 0, 2, 1, 4, 2, 4, 2, 4)))] for f in F]
    guardar(RES / f"{BASE}.csv", ["manera de juntar", "signos en que coinciden", "formas distintas", "ternas: veces más que por las parejas", "z", "p", "láminas seguidas: correlación", "p de las láminas", "borde derecho: z", "p del borde derecho"], filas)
    cal = json.loads((RES / f"{BASE}_prediccion.json").read_text(encoding="utf-8"))["falsa_alarma"]
    ver = {"P1": all(f[5] <= .01 and f[4] > float(cal[f[0]][0].split(" a ")[2]) for f in F[1:]), "P2": all(f[7] <= .05 for f in F[1:]), "P3": sum(f[9] <= .05 for f in F[1:]) >= 2}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
