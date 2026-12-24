"""Prueba 44: ¿tiene cada cara su propio vocabulario, o cambia poco a poco?

Uso:
  python3 -I analisis/prueba_vocabulario.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_vocabulario.py . comprobar

Se mira qué parte de las secuencias de tres signos comparten dos trozos de texto, según dónde estén: en la misma mitad de una cara, en las dos mitades de la misma cara o
en las dos caras de una misma lámina. Todo se divide por lo que comparten caras de láminas distintas. El orden de las láminas no está comprobado, pero qué
dos caras van juntas sí se sabe. Controles: receta que mezcla palabras de todo el libro con otras
propias de cada cara, receta que las olvida poco a poco sin notar el cambio de cara, un texto
real seguido y un libro real distinto en cada cara.
"""
import csv
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270044
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_receta as pr  # noqa: E402
import receta  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from secuencias import CARAS, cadenas, como_el_trazado, con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS, VECES = ROOT / "resultados", "prueba_vocabulario", 150, 2000
CASOS = ("palabras propias de cada cara", "cambio poco a poco", "un texto real seguido", "un libro real en cada cara")
MEDIDAS = ("misma mitad", "la otra mitad de la cara", "la otra cara de la lámina")
ORDEN = ("3b", "4a", "4b", "5a", "5b", "6a", "6b", "7a", "7b", "8a", "8b")      # solo para los controles: las dos caras de una lámina, seguidas


def ternas(rs):
    return [tuple(r[i:i + 3]) for r in rs for i in range(len(r) - 2) if None not in r[i:i + 3]]


def comparten(A, B):
    a, b = Counter(A), Counter(B)
    return sum(n * b[k] for k, n in a.items()), len(A) * len(B)


def medir(d):
    """d: {cara: renglones}. Logaritmo de lo que comparten, frente a caras de láminas distintas. Dentro de una mitad, solo entre renglones distintos."""
    H = {c: [rs[:len(rs) // 2], rs[len(rs) // 2:]] for c, rs in d.items()}
    T = {c: [ternas(h) for h in q] for c, q in H.items()}
    s = np.zeros((4, 2))
    for c in d:
        for h in H[c]:
            w = [ternas([r]) for r in h]
            for i in range(len(w)):
                for j in range(i):
                    s[0] += comparten(w[i], w[j])
        s[1] += comparten(*T[c])
    for i, a in enumerate(sorted(d)):
        for b in sorted(d)[:i]:
            s[2 if a[0] == b[0] else 3] += comparten(T[a][0] + T[a][1], T[b][0] + T[b][1])
    base = (s[3, 0] + 0.5) / s[3, 1]
    return [float(np.log((s[k, 0] + 0.5) / (s[k, 1] * base + 0.5))) for k in range(3)]


def control(t):
    L, caras_rs, ajustes, caso, i = t
    rng, largos = np.random.default_rng([SEED, caso, i]), [sum(map(len, caras_rs[c])) for c in ORDEN]
    if caso < 2:
        formas, p, puntos = pr.datos(L)
        a, semilla = ajustes[int(rng.integers(len(ajustes)))], int(rng.integers(2 ** 31))

        def con(**fijo):
            # Misma semilla: las mismas costumbres en las dos llamadas
            q = [{"cambio": 0.0, "deriva": 0.0, **fijo}.get(k, v) for k, v in zip(receta.NOMBRES, a)]
            return [[formas[f] for f, _ in c] for c in receta.escribir(q, largos, p, puntos, np.random.default_rng(semilla))]
        if caso == 1:
            caras = con(olvido=0.0, memoria=float(rng.uniform(np.log(15), np.log(150))))
        else:
            # Trozos de una palabra o dos: unos, del vocabulario de todo el libro; otros, del de esa cara
            comun, propio, parte = con(olvido=0.0, memoria=float(np.log(3000))), con(olvido=1.0, memoria=float(np.log(3000))), rng.uniform(0.15, 0.7)
            caras = []
            for u, w in zip(comun, propio):
                c, k = [], 0
                while k < len(u):
                    n = int(rng.integers(4, 11))
                    c += (w if rng.random() < parte else u)[k:k + n]
                    k += n
                caras.append(c)
    else:
        T = pr.pi.libros()
        l = sorted(T)[i % len(T)]
        s, caras = T[l][int(rng.integers(len(T[l])))], []
        j = int(rng.integers(0, len(s) - sum(largos)))
        for q, n in enumerate(largos):
            if caso == 3:
                s = T[l][q % len(T[l])]
                j = int(rng.integers(0, len(s) - n))
            caras.append(list(s[j:j + n]))
            j += n
    y, k, out = con_errores([x for c in caras for x in c], rng, 0.10), 0, {}
    for c, n in zip(ORDEN, largos):
        out[c] = como_el_trazado(list(y[k:k + n]), caras_rs[c])
        k += n
    return medir(out)


def calibrar():
    L, caras_rs = pr.libro(), cadenas(RES, tuple(CARAS))
    Z = np.load(pr.BANCO_NPZ)
    v = np.array(pr.medir(L, np.random.default_rng(pr.SEED)))
    o = np.argsort((np.clip((Z["X"] - v) / pr.escala(Z["X"])[1], -6, 6) ** 2).sum(1))[:pr.ELEGIDOS]
    ajustes = [list(map(float, Z["P"][q])) for q in o]
    with ProcessPoolExecutor(8) as ex:
        X = np.array(list(ex.map(control, [(L, caras_rs, ajustes, c, i) for c in range(4) for i in range(TEXTOS)], chunksize=10)))
    g, voto = np.repeat(range(4), TEXTOS), np.zeros(len(X), int)
    for k in range(5):
        dentro = np.tile(np.arange(TEXTOS) % 5 != k, 4)
        voto[~dentro] = regla(X[dentro], g[dentro])(X[~dentro]).argmax(1)
    guardar(RES / f"{BASE}_controles.csv", ["control", *MEDIDAS], [[CASOS[j], *(round(float(q), 4) for q in x)] for j, x in zip(g, X)])
    filas = [[c, TEXTOS, *(round(float(np.exp(np.median(X[g == j][:, q]))), 2) for q in range(3)), *(round(float((voto[g == j] == h).mean()), 2) for h in range(4))] for j, c in enumerate(CASOS)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "textos", *(f"veces: {m}" for m in MEDIDAS), *(f"asignado a: {c}" for c in CASOS)], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 44, "semilla": SEED,
        "medida_principal": "lo que comparten las dos mitades de una cara y las dos caras de una lámina, frente a caras de láminas distintas",
        "acierto_en_controles": {c: f[5 + j] for j, (c, f) in enumerate(zip(CASOS, filas))},
        "predicciones": {
            "P1": "las dos mitades de una cara comparten más que caras de láminas distintas: por encima del 95 % de un texto real seguido",
            "P2": "la regla asigna el libro a palabras propias de cada cara, y no al cambio poco a poco",
            "P3": "las dos caras de una lámina no comparten más que las de láminas distintas: menos de 1.2 veces",
        },
        "que_la_refutaria": "que las dos mitades de una cara se parezcan tan poco como dos caras de láminas distintas",
        "limite_conocido": "las dos caras de una lámina pudieron escribirse en días distintos; solo hay cinco láminas con las dos caras",
        "ya_visto": "la prueba 41: las secuencias vuelven más dentro de su cara; no por mitades ni por láminas",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.DictReader(h))
    X, g = np.array([[float(f[m]) for m in MEDIDAS] for f in F]), np.array([CASOS.index(f["control"]) for f in F])
    d = cadenas(RES, tuple(CARAS))
    x, sin = medir(d), medir({c: r for c, r in d.items() if c != "3b"})
    voto = regla(X, g)(x)[0]
    filas = [[m, round(float(np.exp(x[q])), 2), round(float(np.exp(sin[q])), 2), *(round(float(np.exp(np.median(X[g == j][:, q]))), 2) for j in range(4)), round(float(np.exp(np.percentile(X[g == 2][:, q], 95))), 2)]
             for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}.csv", ["trozos", "libro", "libro_sin_3b", *CASOS, "texto_real_seguido_95"], filas)
    guardar(RES / f"{BASE}_votos.csv", ["caso", "voto"], [[c, round(float(q), 3)] for c, q in zip(CASOS, voto)])
    ver = {"P1": bool(np.exp(x[1]) > filas[1][-1]), "P2": int(voto.argmax()) == 0, "P3": bool(np.exp(x[2]) < 1.2)}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(dict(zip(CASOS, voto.round(3).tolist())), ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
