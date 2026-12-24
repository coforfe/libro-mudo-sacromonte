"""Prueba 34: ¿qué pasa en los bordes del renglón?

Uso:
  python3 -I analisis/prueba_bordes.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_bordes.py . comprobar

Si los renglones acaban donde acaba una palabra, los signos de los bordes serán distintos de los del centro. Se mide cuánto dicen la forma, la cola y los puntos
sobre si un signo es el primero o el último de su renglón, frente a barajar los signos dentro de cada renglón. Controles: textos reales con renglones que
no parten palabras, y los mismos cortados en cualquier sitio.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270034
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_receta as pr  # noqa: E402
from claves import _arabe, _latin  # noqa: E402
from secuencias import con_errores  # noqa: E402
from transcripcion import guardar, palabras_castellano  # noqa: E402

RES, BASE, VECES, TEXTOS = ROOT / "resultados", "prueba_bordes", 2000, 60
LADOS, RASGOS = ("izquierda", "derecha"), ("forma", "cola", "puntos")
CASOS = ("renglones que no parten palabras", "renglones cortados en cualquier sitio")
_T = {}


def renglones():
    """[[(forma, cola, puntos) o None]] del libro."""
    return [[s and (s[0], s[0].split(".")[1], s[1]) for s in r] for rs in pr.libro().values() for r in rs]


def medir(rs, rng):
    """z y p por lado y rasgo. Los renglones cuyo signo del borde no coincide en las dos lecturas no cuentan en ese lado."""
    out = []
    rs = [r for r in rs if sum(s is not None for s in r) >= 5]
    for lado in (0, -1):
        w = [r for r in rs if r[lado] is not None]
        for q in range(len(RASGOS)):
            cod = {c: i for i, c in enumerate(sorted({s[q] for r in w for s in r if s}))}
            largo = max(map(len, w))
            M = np.full((len(w), largo), -1)
            for i, r in enumerate(w):
                v = [cod[s[q]] for s in r if s]
                M[i, :len(v)] = v
            n, k = (M >= 0).sum(1), len(cod)
            total = np.bincount(M[M >= 0], minlength=k).astype(float)
            borde = np.array([cod[r[lado][q]] for r in w])
            idx = np.vstack([np.zeros(len(w), int)[None], (rng.random((VECES, len(w))) * n).astype(int)])
            X = np.vstack([borde[None], M[np.arange(len(w)), idx[1:]]])
            C = np.zeros((VECES + 1, k))
            np.add.at(C, (np.repeat(np.arange(VECES + 1), len(w)), X.ravel()), 1)
            e = total * len(w) / total.sum()
            ji = ((C - e) ** 2 / e).sum(1)
            nulo = ji[1:]
            out.append((float((ji[0] - nulo.mean()) / (nulo.std() + 1e-9)), float((1 + (nulo >= ji[0] - 1e-9).sum()) / (VECES + 1))))
    return out


def textos():
    if not _T:
        _T.update({"árabe": _arabe(ROOT, "openiti_ar_ibnbattuta_rihla.txt"), "castellano": palabras_castellano(ROOT), "latín": _latin(ROOT, "pg218_latin_caesar.txt")})
    return _T


def control(t):
    rs, caso, i = t
    rng, T = np.random.default_rng([SEED, i]), textos()
    P = T[sorted(T)[i % len(T)]]
    j, largos = int(rng.integers(0, len(P) - 4000)), [len(r) for r in rs]
    signos, n = np.unique(["|".join(s) for r in rs for s in r if s], return_counts=True)
    letras = [c for p in P[j:j + 4000] for c in p]
    u, m = np.unique(letras, return_counts=True)
    # Cada letra se escribe con los signos del libro, repartidos según lo frecuentes que son
    falta, de = m / m.sum(), {c: [] for c in u}
    for q in np.argsort(-n * np.exp(0.3 * rng.normal(size=len(n)))):
        c = int(np.argmax(falta))
        de[u[c]].append(q)
        falta[c] -= n[q] / n.sum()
    for c in u:
        de[c] = de[c] or [int(rng.integers(len(n)))]
    filas, k = [], 0
    if caso == CASOS[0]:
        w = iter(P[j:j + 4000])
        for largo in largos:
            fila = []
            while len(fila) < largo - 2:
                fila += next(w)
            filas.append(fila)
    else:
        for largo in largos:
            filas.append(letras[k:k + largo])
            k += largo
    if i % 2:
        filas = [f[::-1] for f in filas]
    plano = np.empty(sum(map(len, filas)), dtype=object)
    plano[:] = [tuple(str(signos[rng.choice(de[c], p=n[de[c]] / n[de[c]].sum())]).split("|")) for f in filas for c in f]
    y, k, out = con_errores(plano, rng, 0.10), 0, []
    hueco = np.mean([s is None for r in rs for s in r])
    for f in filas:
        out.append([None if rng.random() < hueco else y[k + a] for a in range(len(f))])
        k += len(f)
    v = medir(out, rng)
    return v[3:] + v[:3] if i % 2 else v      # primero, el lado por el que empieza a leerse


def calibrar():
    rs = renglones()
    with ProcessPoolExecutor(8) as ex:
        V = np.array(list(ex.map(control, [(rs, c, 1000 * q + i) for q, c in enumerate(CASOS) for i in range(TEXTOS)], chunksize=5)))
    filas = []
    for q, c in enumerate(CASOS):
        w = V[q * TEXTOS:(q + 1) * TEXTOS]
        for a, lado in enumerate(("principio", "final")):
            for b, r in enumerate(RASGOS):
                z = w[:, 3 * a + b]
                filas.append([c, lado, r, TEXTOS, *(round(float(u), 2) for u in np.percentile(z[:, 0], [5, 50, 95])), round(float((z[:, 1] <= .05 / 6).mean()), 2)])
                print(*filas[-1], sep=" | ")
        print(c, "algún borde detectado:", float((w[:, :, 1].min(1) <= .05 / 6).mean()))
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "lado", "rasgo", "textos", "z_5", "z_mediana", "z_95", "detectado"], filas)
    pred = {
        "prueba": 34, "semilla": SEED,
        "medida_principal": "diferencia entre los signos del borde y los del resto de su renglón, por lado y por rasgo, frente a tomar un signo cualquiera del renglón",
        "algun_borde_detectado": {c: round(float((V[q * TEXTOS:(q + 1) * TEXTOS, :, 1].min(1) <= .05 / 6).mean()), 2) for q, c in enumerate(CASOS)},
        "predicciones": {
            "P1": "algún borde es distinto: p de 0.05/6 o menos en alguno de los seis casos",
            "P2": "la forma del último signo de la izquierda es distinta, como al final de renglón si se lee de derecha a izquierda",
            "P3": "los puntos del borde son distintos en algún lado",
        },
        "que_la_refutaria": "que ningún borde sea distinto",
        "limite_conocido": "los bordes de la lámina pueden leerse peor, y eso también los haría distintos",
        "ya_visto": "las pruebas 10, 20 y 25: colas y puntos dependen algo del lugar en el renglón, sin separar los dos lados",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    rs = renglones()
    v, filas, det = medir(rs, np.random.default_rng(SEED)), [], []
    for a, lado in enumerate(LADOS):
        filas += [[lado, r, round(v[3 * a + b][0], 2), round(v[3 * a + b][1], 4)] for b, r in enumerate(RASGOS)]
        w = [r for r in rs if sum(s is not None for s in r) >= 5 and r[-a] is not None]
        for b, r in enumerate(RASGOS):
            todo = [s[b] for q in w for s in q if s]
            for c in sorted(set(todo)):
                n, e = sum(q[-a][b] == c for q in w), todo.count(c) / len(todo) * len(w)
                if max(n, e) >= 4:
                    det.append([lado, r, c, n, round(e, 1), round((n - e) / e ** .5, 1)])
    guardar(RES / f"{BASE}.csv", ["lado", "rasgo", "z", "p"], filas)
    guardar(RES / f"{BASE}_signos.csv", ["lado", "rasgo", "valor", "en_el_borde", "esperados", "desviacion"], sorted(det, key=lambda f: -abs(f[5])))
    p = [f[3] for f in filas]
    ver = {"P1": min(p) <= .05 / 6, "P2": p[0] <= .05 / 6, "P3": min(p[2], p[5]) <= .05 / 6}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas + sorted(det, key=lambda f: -abs(f[5]))[:14]:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
