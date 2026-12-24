"""Prueba 74: ¿qué lleva la cola: parte de las palabras o un adorno?

Uso:
  python3 -I analisis/prueba_que_lleva_cola.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_que_lleva_cola.py . comprobar

Sin mirar la cola, los trozos repetidos dejan de destacar (prueba 70). Si la cola es parte de la palabra, cuando se repiten tres cuerpos se repetirán también sus colas. Si es un adorno que
depende del signo de al lado, bastará con saber los vecinos. Se toman las parejas de tríos con los mismos cuerpos y se cuenta en cuántas coinciden las tres colas, frente a barajar las colas entre signos del
mismo cuerpo, del mismo cuerpo y con el mismo vecino a un lado o al otro, o con los mismos dos vecinos. Controles: la receta, donde la cola es parte de la palabra; la misma con las colas puestas
según el cuerpo siguiente, o según el anterior; y con colas al azar.
"""
import csv
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270074
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import textos_renglones as tr  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS, VECES = ROOT / "resultados", "prueba_que_lleva_cola", 100, 500
CASOS = ("la cola es parte de la palabra", "la cola depende del signo siguiente", "la cola depende del signo anterior", "colas al azar")
BARAJAR = ("mismo cuerpo", "mismo cuerpo y mismo signo siguiente", "mismo cuerpo y mismo signo anterior", "mismo cuerpo y mismos vecinos")


def partir(s):
    return None if s is None else tuple(s.split(".")) if isinstance(s, str) else tuple(s)


def medir(caras, rng, veces=VECES):
    """[(coincidencias, esperadas, z)] en cada manera de barajar."""
    S, T = [], []
    for rs in caras:
        for r in rs:
            r = [partir(s) for s in r]
            for i, s in enumerate(r):
                if s:
                    S.append((s[0], s[1], r[i - 1][0] if i and r[i - 1] else "", r[i + 1][0] if i + 1 < len(r) and r[i + 1] else ""))
                    if i >= 2 and r[i - 1] and r[i - 2]:
                        T.append((len(S) - 3, len(S) - 2, len(S) - 1))
    col = {c: k for k, c in enumerate(sorted({s[1] for s in S}))}
    cola, de = np.array([col[s[1]] for s in S]), defaultdict(list)
    for k, t in enumerate(T):
        de[tuple(S[q][0] for q in t)].append(k)
    T = np.array(T)
    g = np.empty(len(T), int)
    for k, v in enumerate(de.values()):
        g[v] = k

    def cuenta(c):
        cod = np.sort(((g * 8 + c[..., T[:, 0]]) * 8 + c[..., T[:, 1]]) * 8 + c[..., T[:, 2]], axis=-1)
        # Parejas iguales: suma de n(n-1)/2, contada por rachas
        out = np.zeros(cod.shape[0])
        for q, f in enumerate(cod):
            n = np.diff(np.flatnonzero(np.r_[True, f[1:] != f[:-1], True]))
            out[q] = (n * (n - 1) // 2).sum()
        return out
    real, salida = cuenta(cola[None])[0], []
    for clave in (lambda s: s[0], lambda s: (s[0], s[3]), lambda s: (s[0], s[2]), lambda s: (s[0], s[2], s[3])):
        u = {}
        h = np.array([u.setdefault(clave(s), len(u)) for s in S])
        o = np.argsort(h, kind="stable")
        m = np.empty((veces, len(S)), int)
        m[:, o] = cola[np.argsort(rng.random((veces, len(S))) + h, axis=1)]
        n = cuenta(m)
        salida.append((float(real), float(n.mean()), float((real - n.mean()) / (n.std() + 1e-9))))
    return salida


def poner(caras, caso, L, rng):
    """Cambia las colas de un texto por otras sacadas del libro: según el cuerpo y su vecino, o solo según el cuerpo."""
    P, Q = defaultdict(list), defaultdict(list)
    for rs in L:
        for r in rs:
            for i, s in enumerate(r):
                if s:
                    v = r[i + 1] if caso == 1 and i + 1 < len(r) else r[i - 1] if caso == 2 and i else None
                    P[s[0], v[0] if v and caso < 3 else ""].append(s[1]), Q[s[0]].append(s[1])
    out = []
    for rs in caras:
        out.append([])
        for r in rs:
            r, f = [partir(s) for s in r], []
            for i, s in enumerate(r):
                if s is None:
                    f.append(None)
                    continue
                v = r[i + 1] if caso == 1 and i + 1 < len(r) else r[i - 1] if caso == 2 and i else None
                op = P.get((s[0], v[0] if v and caso < 3 else "")) or Q.get(s[0]) or ["0"]
                f.append((s[0], op[int(rng.integers(len(op)))]))
            out[-1].append(f)
    return out


def control(t):
    caras_rs, d, par, caso, i = t
    rng = np.random.default_rng([SEED, 9, caso, i])
    caras = tr.texto((caras_rs, d, par, 0, i), SEED)
    return [v[2] for v in medir(caras if caso == 0 else poner(caras, caso, caras_rs, rng), rng, 200)]


def calibrar():
    L = tr.libro()
    base = tr.tareas(L, TEXTOS, (0,))
    with ProcessPoolExecutor(5) as ex:
        X = np.array(list(ex.map(control, [(*t[:3], c, t[4]) for c in range(4) for t in base], chunksize=5)))
    g, voto = np.repeat(range(4), TEXTOS), np.zeros(len(X), int)
    for k in range(5):
        dentro = np.tile(np.arange(TEXTOS) % 5 != k, 4)
        voto[~dentro] = regla(X[dentro], g[dentro])(X[~dentro]).argmax(1)
    guardar(RES / f"{BASE}_controles.csv", ["control", *BARAJAR], [[CASOS[j], *(round(float(v), 3) for v in x)] for j, x in zip(g, X)])
    filas = [[c, TEXTOS, *(" a ".join(f"{u:.1f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for q in range(4)), *(round(float((voto[g == j] == h).mean()), 2) for h in range(4))] for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "textos", *(f"z al barajar: {b}" for b in BARAJAR), *(f"asignado a: {c}" for c in CASOS)], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 74, "semilla": SEED,
        "medida_principal": "voto de una regla entre las cuatro maneras de poner las colas, con las z de las cuatro maneras de barajarlas",
        "acierto_en_controles": {c: filas[j][6 + j] for j, c in enumerate(CASOS)},
        "predicciones": {
            "P1": "la regla da más voto a que la cola sea parte de la palabra que a las otras tres maneras",
            "P2": "al barajar entre signos con el mismo cuerpo y el mismo signo siguiente, las colas siguen coincidiendo más de lo esperado: z de 2 o más",
            "P3": "también con los mismos dos vecinos: z de 2 o más",
        },
        "que_la_refutaria": "que baste con saber el signo de al lado para explicar las colas",
        "limite_conocido": "que la cola sea parte de la palabra no dice si distingue letras; también lo sería en palabras inventadas",
        "ya_visto": "las pruebas 20, 42 y 70: la cola depende de los vecinos, y sin ella las repeticiones no destacan; no esta cuenta",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    X, g = np.array([[float(v) for v in f[1:]] for f in F]), np.array([CASOS.index(f[0]) for f in F])
    filas, L = [], tr.libro()
    for n, x in (("once caras", L), ("sin 3b", L[1:])):
        v = medir(x, np.random.default_rng(SEED), 5000)
        filas += [[n, b, int(q[0]), round(q[1], 1), round(q[2], 2), *(round(float((X[g == j][:, k] >= q[2]).mean()), 2) for j in range(4))] for k, (b, q) in enumerate(zip(BARAJAR, v))]
        if n == "once caras":
            z = np.array([q[2] for q in v])
    voto = regla(X, g)(z)[0]
    guardar(RES / f"{BASE}.csv", ["caras", "colas barajadas entre signos con el", "parejas de tríos con las mismas colas", "esperadas", "z", *(f"textos con z igual o mayor: {c}" for c in CASOS)], filas)
    lejos = tr.mod.ren.lejos
    votos = [[c, round(float(v), 3), round(float((lejos(X[g == j], X[g == j]) >= lejos(X[g == j], z)[0]).mean()), 3)] for j, (c, v) in enumerate(zip(CASOS, voto))]
    guardar(RES / f"{BASE}_votos.csv", ["manera de poner las colas", "voto", "textos tan raros como el libro"], votos)
    ver = {"P1": int(voto.argmax()) == 0, "P2": bool(z[1] >= 2), "P3": bool(z[3] >= 2)}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas + votos:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
