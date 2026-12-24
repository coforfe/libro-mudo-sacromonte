"""Prueba 89: ¿hay orden entre signos separados por otro, más allá de lo que explican las parejas? ¿Es igual hacia los dos lados?

Uso:
  python3 -I analisis/prueba_a_distancia.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_a_distancia.py . comprobar

Se mide la información entre un signo y el que está dos, tres, cuatro o cinco lugares más allá, y se resta la que sale al barajar cada cara conservando exactamente sus parejas de vecinos. En las lenguas que escriben las vocales, vocales y
consonantes se alternan; las que no las escriben tienen otro perfil, y una receta que repite palabras, otro. Como la información entre dos signos es la misma en los dos sentidos, para comparar los lados se separan cuerpo
y cola: cuánto informa la cola de un signo sobre el cuerpo del segundo a su derecha, y cuánto sobre el del segundo a su izquierda.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270089
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_que_lleva_cola as que  # noqa: E402
import textos_renglones as tr  # noqa: E402
from claves import textos_clave  # noqa: E402
from mas_lenguas import textos_mas  # noqa: E402
from orden import informacion  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from secuencias import con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS, VECES, SALTOS = ROOT / "resultados", "prueba_a_distancia", 60, 30, (2, 3, 4, 5)
GRUPOS = {"lengua con vocales": ("castellano", "latín", "italiano", "catalán"), "lengua sin vocales": ("árabe sin puntos", "árabe", "hebreo"), "receta": (), "texto real con los signos del libro": ()}
CASOS = (*GRUPOS, "solo las parejas de cada cara")
MEDIDAS = (*(f"a {s} signos, sobre las parejas" for s in SALTOS), "la cola sobre el segundo cuerpo de la derecha menos el de la izquierda")
_T = {}


def lenguas():
    if not _T:
        for l, (_, ctl) in {**textos_clave(ROOT), **textos_mas(ROOT)}.items():
            _T[l] = list(ctl.values())
    return _T


def solo_parejas(rs, rng):
    """Baraja los signos de una cara conservando exactamente cuántas veces sigue cada signo a cada otro, y los cortes y bordes de renglón, que cuentan como un signo más (None)."""
    x = [None]
    for r in rs:
        x += [*r, None]
    sig = {}
    for a, b in zip(x, x[1:]):
        sig.setdefault(a, []).append(b)
    # Última salida de cada signo: un árbol al azar que lleva al signo final (algoritmo de Wilson)
    dentro, ultima = {None}, {}
    for v in sorted(sig, key=str):
        u = v
        while u not in dentro:
            ultima[u] = sig[u][int(rng.integers(len(sig[u])))]
            u = ultima[u]
        u = v
        while u not in dentro:
            dentro.add(u)
            u = ultima[u]
    for v, s in sig.items():
        s = list(s)
        if v in ultima:
            s.remove(ultima[v])
        s = [s[i] for i in rng.permutation(len(s))]
        sig[v] = (s + [ultima[v]] if v in ultima else s)[::-1]
    out, u = [[]], None
    while sig.get(u):
        u = sig[u].pop()
        if u is None:
            out.append([])
        else:
            out[-1].append(u)
    return [r for r in out if r]


def codigos(caras):
    """Signos seguidos en un vector, con el número de la cadena sin cortes a la que pertenecen."""
    s, c, k = [], [], 0
    for rs in caras:
        for r in rs:
            k += 1
            for q in r:
                if q is None:
                    k += 1
                else:
                    s.append(q)
                    c.append(k)
    return s, np.array(c)


def informes(caras, saltos=SALTOS):
    s, c = codigos(caras)
    x = np.unique([str(q) for q in s], return_inverse=True)[1]
    k, out = int(x.max()) + 1, []
    for d in saltos:
        q = np.where(c[d:] == c[:-d])[0]
        out.append(float(informacion(x[q], x[q + d], k, k)[0]))
    p = [que.partir(q) if isinstance(q, tuple) or "." in str(q) else (str(q), "0") for q in s]
    cu, co = (np.unique([q[n] for q in p], return_inverse=True)[1] for n in (0, 1))
    q = np.where(c[2:] == c[:-2])[0]
    kc, kq = int(cu.max()) + 1, int(co.max()) + 1
    out += [float(informacion(co[q], cu[q + 2], kq, kc)[0]), float(informacion(cu[q], co[q + 2], kc, kq)[0])]
    return np.array(out)


def medir(caras, rng, veces=VECES, crudo=False):
    real = informes(caras)
    azar = np.array([informes([solo_parejas(rs, rng) for rs in caras]) for _ in range(veces)])
    d = real - azar.mean(0)
    v = [*(1000 * d[:4]), 1000 * (d[4] - d[5])]
    if crudo:
        return v, real, azar
    return [float(q) for q in v]


def control(t):
    L, d, A, caso, i = t
    rng, n = np.random.default_rng([SEED, caso, i]), list(CASOS)[caso]
    if caso < 2:
        l = GRUPOS[n][i % len(GRUPOS[n])]
        ctl = lenguas()[l]
        s, N, x, k = ctl[(i // len(GRUPOS[n])) % len(ctl)], sum(len(r) for c in L for r in c), [], 0
        j = int(rng.integers(0, len(s) - N))
        y = con_errores(s[j:j + N], rng, 0.10)
        for c in L:
            x.append([])
            for r in c:
                x[-1].append([None if q is None else y[k + a] for a, q in enumerate(r)])
                k += len(r)
    elif caso < 4:
        x = tr.texto((L, d, A[caso - 2][i], caso - 2, i), SEED)
    else:
        x = [solo_parejas(rs, rng) for rs in L]
    return medir(x, rng)


def calibrar():
    L, d, A = tr.libro(), tr.pr.libro(), tr.mod.ren.ajustados.ajustes()
    A = (A[0], A[2])
    with ProcessPoolExecutor(5) as ex:
        X = np.array(list(ex.map(control, [(L, d, A, c, i) for c in range(5) for i in range(TEXTOS)], chunksize=3)))
    g = np.repeat(range(5), TEXTOS)
    k5, voto = np.arange(len(X)) % 5, np.full(len(X), -1)
    for k in range(5):
        voto[(k5 == k) & (g < 4)] = regla(X[(k5 != k) & (g < 4)][:, :4], g[(k5 != k) & (g < 4)])(X[(k5 == k) & (g < 4)][:, :4]).argmax(1)
    guardar(RES / f"{BASE}_controles.csv", ["texto", *MEDIDAS], [[CASOS[j], *(round(v, 3) for v in x)] for j, x in zip(g, X.tolist())])
    filas = [[c, TEXTOS, *(" a ".join(f"{u:.0f}" for u in np.percentile(X[g == j][:, q], [5, 50, 95])) for q in range(5)), *(round(float((voto[g == j] == h).mean()), 2) if j < 4 else "" for h in range(4))] for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["texto", "textos", *(f"{m} (milésimas de bit)" for m in MEDIDAS), *(f"asignado a: {c}" for c in CASOS[:4])], filas)
    for f in filas:
        print(*f, sep=" | ")
    print("acierto con y sin vocales:", [round(float(np.isin(voto[g == j], (j,)).mean()), 2) for j in range(4)])


def predecir():
    with (RES / f"{BASE}_calibracion.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    pred = {
        "prueba": 89, "semilla": SEED,
        "medida_principal": "información entre signos a dos, tres, cuatro y cinco lugares, menos la de textos hechos con las parejas de cada cara, en milésimas de bit",
        "controles": {f[0]: f[2:7] for f in F},
        "asignados": {f[0]: f[7:] for f in F[:4]},
        "predicciones": {
            "P1": "a dos signos hay más orden que en el 95 % de los textos hechos solo con las parejas",
            "P2": "a cinco signos ya no lo hay",
            "P3": "entre los cuatro casos, la regla no da el mayor voto a una lengua con vocales",
        },
        "que_la_refutaria": "que las parejas expliquen todo el orden a dos signos",
        "limite_conocido": "las lenguas se miden por letras, con menos signos distintos que el libro; una palabra que se repite también crea orden a distancia, y no se puede quitar del todo",
        "ya_visto": "que se repiten ternas más allá de las parejas (59), de modo que P1 es casi segura; y que la cola informa más sobre el segundo signo de la derecha (79 y 84), de modo que la última medida no se predice",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    X, g = np.array([[float(v) for v in f[1:]] for f in F]), np.array([CASOS.index(f[0]) for f in F])
    v, real, azar = medir(tr.libro(), np.random.default_rng(SEED), 1000, True)
    x, lejos = np.array(v), tr.mod.ren.lejos
    p = [*((1 + (azar[:, q] >= real[q]).sum()) / 1001 for q in range(4)), (1 + (np.abs(azar[:, 4] - azar[:, 5] - (azar[:, 4] - azar[:, 5]).mean()) >= abs(x[4]) / 1000).sum()) / 1001]
    filas = [[m, round(float(x[q]), 1), round(float(p[q]), 4), *(round(float((X[g == j][:, q] <= x[q]).mean()), 2) for j in range(5))] for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}.csv", ["medida", "libro, en milésimas de bit", "p frente a solo las parejas", *(f"textos con un valor igual o menor: {c}" for c in CASOS)], filas)
    s = g < 4
    voto = regla(X[s][:, :4], g[s])(x[:4])[0]
    votos = [[CASOS[j], round(float(voto[j]), 3), round(float((lejos(X[g == j][:, :4], X[g == j][:, :4]) >= lejos(X[g == j][:, :4], x[:4])[0]).mean()), 3)] for j in range(4)]
    guardar(RES / f"{BASE}_votos.csv", ["caso", "voto", "textos tan raros como el libro"], votos)
    ver = {"P1": filas[0][-1] >= .95, "P2": filas[3][-1] < .95, "P3": int(voto.argmax()) != 0}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas + votos:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": lambda: (calibrar(), predecir()), "comprobar": comprobar}[sys.argv[2]]()
