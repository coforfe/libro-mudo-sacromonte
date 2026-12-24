"""Prueba 81: ¿aguantan los resultados con los errores que quedan?

Uso:
  python3 -I analisis/prueba_mas_errores.py . calibrar     # solo textos hechos con las parejas del libro, sin nada más
  python3 -I analisis/prueba_mas_errores.py . comprobar

Donde coinciden las dos lecturas quedaría alrededor de un 7 % de errores en el centro del renglón y un 17 % en el borde derecho (prueba 73). No se pueden quitar, pero sí añadir otros tantos y ver qué pasa. Los
errores añadidos cambian un signo por otro de los que las dos lecturas confunden con él. Se repiten tres resultados: los trozos repetidos (prueba 59), el parecido entre láminas seguidas (48) y la cola
como parte de esos trozos (74). Como control, textos sin repeticiones propias con los mismos errores: si los errores crearan repeticiones, saldrían ahí.
"""
import json
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270081
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_laminas as lam  # noqa: E402
import prueba_lectura_borde as bor  # noqa: E402
import prueba_que_lleva_cola as que  # noqa: E402
import textos_renglones as tr  # noqa: E402
from secuencias import CARAS, NUEVOS, markov  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS = ROOT / "resultados", "prueba_mas_errores", 60
# Parte de signos cambiados en el centro y en los dos últimos de la derecha
NIVELES = {"sin errores añadidos": (0, 0), "los que quedarían": (.075, .173), "el doble": (.15, .346), "un tercio de los signos": (.33, .33)}
MEDIDAS = ("ternas: z", "láminas seguidas: correlación", "láminas seguidas: p", "colas en los tríos repetidos: z")


def confusiones():
    """{forma: ([formas], [pesos])}: con qué la confunde la otra lectura."""
    C = defaultdict(Counter)
    for c in CARAS:
        for ps in bor.lecturas(c).values():
            for x, y in ps:
                if x and y and not {x["cuerpo"], y["cuerpo"]} & {*NUEVOS, "XX", "OT"}:
                    a, b = bor.forma(x), bor.forma(y)
                    if a != b:
                        C[a][b] += 1
                        C[b][a] += 1
    todas = Counter(s for rs in tr.libro() for r in rs for s in r if s)
    out = {}
    for f in sorted(todas, key=str):
        q = C[f] or Counter({k: v for k, v in todas.items() if k != f})
        k = sorted(q, key=str)
        out[f] = (k, np.array([q[u] for u in k], float) / sum(q.values()))
    return out


def ensuciar(caras, conf, centro, borde, rng):
    out = []
    for rs in caras:
        out.append([])
        for r in rs:
            f = []
            for i, s in enumerate(r):
                if s is not None and s in conf and rng.random() < (borde if i >= len(r) - 2 else centro):
                    k, p = conf[s]
                    s = k[int(rng.choice(len(k), p=p))]
                f.append(s)
            out[-1].append(f)
    return out


def medir(caras, rng, veces=300):
    v = lam.medir(dict(zip(tr.ORDEN, caras)))
    return [tr.mas.medir(caras, rng, veces)[0][3], max(v[0], v[2]), min(v[1], v[3]), que.medir(caras, rng, veces)[3][2]]


def uno(t):
    L, conf, nivel, i, real = t
    rng = np.random.default_rng([SEED, int(real), list(NIVELES).index(nivel), i])
    if not real:
        caras = []
        for rs in L:
            x, k, c = markov(rs, sum(map(len, rs)), rng), 0, []
            for r in rs:
                c.append([None if s is None else tuple(x[k + a]) for a, s in enumerate(r)])
                k += len(r)
            caras.append(c)
        L = caras
    return medir(ensuciar(L, conf, *NIVELES[nivel], rng), rng)


def tanda(real, n):
    L, conf = tr.libro(), confusiones()
    with ProcessPoolExecutor(6) as ex:
        X = np.array(list(ex.map(uno, [(L, conf, q, i, real) for q in NIVELES for i in range(n)], chunksize=4)))
    return X.reshape(len(NIVELES), n, -1)


def resumen(X):
    return [[q, len(x), *(" a ".join(f"{u:.2f}" for u in np.percentile(x[:, k], [5, 50, 95])) for k in (0, 1, 3)), round(float((x[:, 2] <= .05).mean()), 2)] for q, x in zip(NIVELES, X)]


CAB = ["errores añadidos", "textos", "z de las ternas", "láminas seguidas: correlación", "z de las colas", "láminas seguidas: p de 0.05 o menos"]


def calibrar():
    X = tanda(False, TEXTOS)
    filas = resumen(X)
    guardar(RES / f"{BASE}_calibracion.csv", CAB, filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 81, "semilla": SEED,
        "medida_principal": "los tres resultados en el libro después de añadirle tantos errores como los que quedarían (prueba 73)",
        "tope_en_controles": {q: [round(float(np.percentile(x[:, k], 95)), 2) for k in (0, 3)] for q, x in zip(NIVELES, X)},
        "predicciones": {
            "P1": "con los errores que quedarían, las ternas repetidas se mantienen en al menos el 95 % de los ensayos: z mayor que la del 95 % de los controles",
            "P2": "la cola sigue siendo parte de los trozos repetidos en al menos el 95 % de los ensayos: z mayor que la del 95 % de los controles",
            "P3": "el parecido entre láminas seguidas se mantiene en al menos el 80 % de los ensayos: p de 0.05 o menos",
        },
        "que_la_refutaria": "que los errores hagan aparecer repeticiones en los controles o las borren en el libro",
        "limite_conocido": "los errores se añaden al azar; si los lectores se equivocaran según los signos de al lado, podrían crear un orden que aquí no se ve. El parecido entre láminas ya sale en el 85 % de los controles, que conservan las parejas de signos de cada cara: para ese resultado no sirven de control, y solo se mira si los errores lo borran",
        "ya_visto": "los tres resultados sin errores añadidos, y la prueba 73",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    X = tanda(True, TEXTOS)
    tope = json.loads((RES / f"{BASE}_prediccion.json").read_text(encoding="utf-8"))["tope_en_controles"]
    filas = [[*f, *(round(float((x[:, k] > tope[q][j]).mean()), 2) for j, k in enumerate((0, 3)))] for f, q, x in zip(resumen(X), NIVELES, X)]
    guardar(RES / f"{BASE}.csv", [*CAB, "ensayos con las ternas por encima de los controles", "ensayos con las colas por encima de los controles"], filas)
    for f in filas:
        print(*f, sep=" | ")
    f = filas[1]
    ver = {"P1": f[6] >= .95, "P2": f[7] >= .95, "P3": f[5] >= .8}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
