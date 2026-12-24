"""Prueba 79: ¿distingue palabras la cola?

Uso:
  python3 -I analisis/prueba_cola_distingue.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_cola_distingue.py . comprobar

La cola es parte de los trozos que se repiten (prueba 74). Eso puede pasar por dos motivos. Si un cuerpo con cola y sin ella son dos signos distintos, cada uno tendrá sus vecinos, también en trozos que no se repiten.
Si la cola es una costumbre de cada palabra, que no añade nada, los dos tendrán los mismos vecinos en cuanto se cuente una sola vez cada trozo. Se toma cada trío de cuerpos una sola vez por cola, y se mide cuánto
informa la cola sobre el cuerpo anterior y sobre el siguiente, frente a barajar las colas entre signos del mismo cuerpo. Controles: textos de los dos modelos, donde cuerpo y cola juntos son el signo; los
mismos con las colas puestas al azar pero siempre iguales en cada trío; y con las colas según un solo vecino.
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270079
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_que_lleva_cola as que  # noqa: E402
import textos_renglones as tr  # noqa: E402
from prueba_cola import mi_condicional  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS, VECES = ROOT / "resultados", "prueba_cola_distingue", 100, 300
CASOS = ("la cola hace otro signo", "la cola es costumbre de cada palabra", "la cola depende de un vecino")
MEDIDAS = ("cuerpo anterior", "cuerpo siguiente", "segundo cuerpo anterior", "segundo cuerpo siguiente")


def medir(caras, rng, veces=VECES):
    """z de la información entre la cola y cada vecino, a cuerpo igual, contando cada trozo una vez."""
    S = defaultdict(set)
    for rs in caras:
        for r in rs:
            r = [que.partir(s) for s in r]
            for i, s in enumerate(r):
                if s is None:
                    continue
                v = [r[i + q][0] if 0 <= i + q < len(r) and r[i + q] else None for q in (-1, 1, -2, 2)]
                if v[0] and v[1]:
                    S["cerca"].add((s[0], s[1], v[0], v[1]))
                    # Los segundos vecinos, a trozo de cuatro cuerpos distinto
                    for q, n in ((2, "antes"), (3, "después")):
                        if v[q]:
                            S[n].add((s[0], s[1], v[0], v[1], v[q]))
    out = []
    for n, col in (("cerca", 2), ("cerca", 3), ("antes", 4), ("después", 4)):
        F = sorted(S[n])
        cu, co, ve = (np.unique([f[q] for f in F], return_inverse=True)[1] for q in (0, 1, col))
        o = np.argsort(cu, kind="stable")
        C = np.empty((veces + 1, len(F)), int)
        C[0] = co
        C[1:, o] = co[np.argsort(rng.random((veces, len(F))) + cu, axis=1)]
        m = mi_condicional(C, ve, cu)
        out.append(float((m[0] - m[1:].mean()) / (m[1:].std() + 1e-9)))
    return out


def costumbre(caras, L, rng):
    """Colas al azar con las frecuencias del libro, siempre la misma para el mismo trío de cuerpos."""
    Q, fijo, out = defaultdict(list), {}, []
    for rs in L:
        for r in rs:
            for s in r:
                if s:
                    Q[s[0]].append(s[1])
    for rs in caras:
        out.append([])
        for r in rs:
            r = [que.partir(s) for s in r]
            f = []
            for i, s in enumerate(r):
                if s is not None:
                    k = tuple(r[q][0] if 0 <= q < len(r) and r[q] else "" for q in (i - 1, i, i + 1))
                    if k not in fijo:
                        op = Q.get(s[0]) or ["0"]
                        fijo[k] = op[int(rng.integers(len(op)))]
                    s = (s[0], fijo[k])
                f.append(s)
            out[-1].append(f)
    return out


def control(t):
    L, d, par, modelo, i, caso = t
    rng = np.random.default_rng([SEED, 9, caso, modelo, i])
    x = tr.texto((L, d, par, modelo, i), SEED)
    x = x if caso == 0 else costumbre(x, L, rng) if caso == 1 else que.poner(x, 1 + i % 2, L, rng)
    return medir(x, rng)


def calibrar():
    T = [(*t, c) for c in range(3) for t in tr.tareas(tr.libro(), TEXTOS)]
    with ProcessPoolExecutor(5) as ex:
        X = np.array(list(ex.map(control, T, chunksize=5)))
    g, k5, voto = np.array([t[5] for t in T]), np.array([t[4] % 5 for t in T]), np.zeros(len(T), int)
    for k in range(5):
        voto[k5 == k] = regla(X[k5 != k], g[k5 != k])(X[k5 == k]).argmax(1)
    guardar(RES / f"{BASE}_controles.csv", ["modelo", "control", *MEDIDAS], [[tr.CASOS[t[3]], CASOS[t[5]], *(round(v, 3) for v in x)] for t, x in zip(T, X.tolist())])
    filas = [[c, 2 * TEXTOS, *(" a ".join(f"{u:.1f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for q in range(4)), *(round(float((voto[g == j] == h).mean()), 2) for h in range(3))] for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "textos", *(f"z: {m}" for m in MEDIDAS), *(f"asignado a: {c}" for c in CASOS)], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 79, "semilla": SEED,
        "medida_principal": "voto de una regla entre las tres maneras, con cuatro z de la información entre la cola y sus vecinos, contando cada trozo una vez",
        "acierto_en_controles": {c: filas[j][6 + j] for j, c in enumerate(CASOS)},
        "predicciones": {
            "P1": "la regla da más voto a que la cola haga otro signo",
            "P2": "la suma de las cuatro z supera la del 95 % de los textos en que la cola es costumbre de cada palabra",
            "P3": "sin la cara 3b, la regla también da más voto a que la cola haga otro signo",
        },
        "que_la_refutaria": "que, contando cada trozo una vez, la cola no diga nada de sus vecinos",
        "cambio_antes_de_sellar": "las predicciones P2 y P3 pedían z de 3 y de 2; los controles mostraron que ni los textos en que la cola hace otro signo suelen llegar",
        "limite_conocido": "que la cola haga otro signo no dice qué valor tiene; en una escritura inventada también puede haber signos distintos",
        "ya_visto": "las pruebas 20, 42 y 74, que cuentan también los trozos repetidos",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    X, g, L, filas = np.array([[float(v) for v in f[2:]] for f in F]), np.array([CASOS.index(f[1]) for f in F]), tr.libro(), []
    for n, x in (("once caras", L), ("sin 3b", L[1:])):
        z = np.array(medir(x, np.random.default_rng(SEED), 5000))
        filas.append([n, *(round(float(v), 2) for v in z)])
        if n == "once caras":
            r = z
    voto, lejos = regla(X, g)(r)[0], tr.mod.ren.lejos
    votos = [[c, round(float(v), 3), round(float((lejos(X[g == j], X[g == j]) >= lejos(X[g == j], r)[0]).mean()), 3)] for j, (c, v) in enumerate(zip(CASOS, voto))]
    # Por cuerpo: cuántas veces sale con cada cola
    n = Counter(s for rs in L for q in rs for s in q if s)
    guardar(RES / f"{BASE}_cuerpos.csv", ["cuerpo", "cola", "veces"], [[a, b, v] for (a, b), v in sorted(n.items())])
    guardar(RES / f"{BASE}.csv", ["caras", *(f"z: {m}" for m in MEDIDAS)], filas)
    guardar(RES / f"{BASE}_votos.csv", ["qué hace la cola", "voto", "textos tan raros como el libro"], votos)
    ver = {"P1": int(voto.argmax()) == 0, "P2": bool(r.sum() > np.percentile(X[g == 1].sum(1), 95)), "P3": int(regla(X, g)(z)[0].argmax()) == 0}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas + votos:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
