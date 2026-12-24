"""Prueba 29: ¿puede una receta inventada imitar a la vez todo lo medido en el libro?

Uso:
  python3 -I analisis/prueba_receta.py . calibrar     # receta y textos de control
  python3 -I analisis/prueba_receta.py . comprobar

Se miden 25 cosas del texto: orden, repeticiones, parecido entre renglones, cambios entre caras, colas y puntos. Se sortean miles de ajustes de la receta, se
eligen los que más se parecen a un texto y se hacen textos nuevos con ellos. La receta lo imita si ese texto no destaca entre los nuevos en el conjunto de las
medidas. Controles: textos hechos con la receta, que debe imitar, y textos reales escritos con los signos del libro. Al final se hace la comparación
contraria: el libro frente a textos reales.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270029
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_cola as cola  # noqa: E402
import prueba_copia as copia  # noqa: E402
import prueba_puntos as pp  # noqa: E402
import prueba_repertorio as rep  # noqa: E402
import receta  # noqa: E402
from secuencias import con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

pi = copia.pi
RES, BASE = ROOT / "resultados", "prueba_receta"
VECES, BANCO, ELEGIDOS, NUEVOS, TEXTOS = 60, 1600, 40, 160, 10
cola.VECES = pp.VECES = copia.VECES = pi.VECES = VECES
MEDIDAS = (*rep.MEDIDAS, *copia.MEDIDAS, *(f"puntos: {r}" for r in pp.RASGOS), *(f"cola: {r}" for r in cola.RASGOS[:4]))
_D = []
BANCO_NPZ = ROOT / "datos/derivados/prueba_receta_banco.npz"      # intermedio, fuera de git; «calibrar» lo rehace igual
REALES = ("un solo texto seguido", "un libro distinto en cada cara")


def libro():
    return {c: pp.libro((c,)) for c in pi.CARAS}


def medir(d, rng):
    """d: {cara: renglones de (forma, puntos)}."""
    F = {c: [[s and s[0] for s in r] for r in rs] for c, rs in d.items()}
    todo = [r for rs in F.values() for r in rs]
    v = [*rep.medidas(todo, rng, VECES), *copia.medir(F, rng), *pp.perfil([r for rs in d.values() for r in rs], rng)[0]]
    return v + cola.perfil([[s and tuple(s.split(".")) for s in r] for r in todo], rng)[0][:4]


def datos(d):
    """Frecuencia de cada forma y de sus puntos en el libro."""
    v = [s for rs in d.values() for r in rs for s in r if s]
    formas = sorted({s[0] for s in v})
    p, puntos = np.array([sum(s[0] == f for s in v) for f in formas], float), []
    for f in formas:
        m, n = np.unique([s[1] for s in v if s[0] == f], return_counts=True)
        puntos.append(([str(a) for a in m], n / n.sum()))
    return formas, p / p.sum(), puntos


def colocar(d, caras, rng):
    """Reparte lo escrito en los renglones del libro, con un 10 % de errores de lectura y los mismos cortes."""
    plano = [s for c in caras for s in c]
    a = np.empty(len(plano), dtype=object)
    a[:] = plano
    y, out, k = con_errores(a, rng, 0.10), {}, 0
    for c, rs in d.items():
        out[c] = []
        for r in rs:
            out[c].append([None if s is None else y[k + j] for j, s in enumerate(r)])
            k += len(r)
    return out


def con_receta(t):
    d, par, i = t
    rng = np.random.default_rng([SEED, 1, i])
    if not _D:
        _D.append(datos(d))      # siempre es el mismo libro
    formas, p, puntos = _D[0]
    e = receta.escribir(par, [sum(map(len, rs)) for rs in d.values()], p, puntos, rng)
    return medir(colocar(d, [[(formas[f], q) for f, q in c] for c in e], rng), rng)


def real(t):
    """Texto real: cada letra se escribe con varios signos del libro, repartidos para conservar las frecuencias de los dos."""
    d, tipo, i = t
    rng, T = np.random.default_rng([SEED, 2, i]), pi.libros()
    l, n = ("árabe", "italiano", "catalán", "latín", "castellano")[i % 5], [sum(map(len, rs)) for rs in d.values()]

    def trozo(s, k):
        j = int(rng.integers(0, len(s) - k))
        return list(s[j:j + k])
    if tipo == REALES[0]:
        x, k = trozo(T[l][int(rng.integers(len(T[l])))], sum(n)), 0
        caras = []
        for q in n:
            caras.append(x[k:k + q])
            k += q
    else:
        caras = [trozo(T[l][q % len(T[l])], k) for q, k in enumerate(n)]
    v = [s for rs in d.values() for r in rs for s in r if s]
    signos, s_n = np.unique(["|".join(s) for s in v], return_counts=True)
    letras, l_n = np.unique([c for cara in caras for c in cara], return_counts=True)
    falta, de = l_n / l_n.sum(), {c: [] for c in letras}
    for q in np.argsort(-s_n * np.exp(0.3 * rng.normal(size=len(s_n)))):
        vacias = [j for j, c in enumerate(letras) if not de[c]]
        j = max(vacias, key=lambda a: falta[a]) if len(vacias) and rng.random() < 0.5 else int(np.argmax(falta))
        de[letras[j]].append(q)
        falta[j] -= s_n[q] / s_n.sum()
    for c in letras:
        de[c] = de[c] or [int(np.argmax(s_n))]
    w = {c: (q, s_n[q] / s_n[q].sum()) for c, q in de.items()}
    return medir(colocar(d, [[tuple(str(signos[rng.choice(w[c][0], p=w[c][1])]).split("|")) for c in cara] for cara in caras], rng), rng)


def escala(X):
    a, b, c = np.percentile(X, [16, 50, 84], axis=0)
    return b, (c - a) / 2 + 1e-9


def elegir(v, P, X, rng, version):
    s = escala(X)[1]
    o = np.argsort((np.clip((X - v) / s, -6, 6) ** 2).sum(1))[:ELEGIDOS]
    return [receta.mover(P[o[int(rng.integers(ELEGIDOS))]], rng, version) for _ in range(NUEVOS)]


def rareza(Y):
    """Distancia al centro de los textos Y, contando con que unas medidas van unidas a otras."""
    m, s = escala(Y)
    W = np.clip((Y - m) / s, -6, 6)
    C = np.cov(W.T)
    inv, centro = np.linalg.inv(0.9 * C + 0.1 * np.diag(np.diag(C))), W.mean(0)

    def f(z):
        q = np.clip((z - m) / s, -8, 8) - centro
        return np.einsum("ij,jk,ik->i", q, inv, q)
    return f


def juzgar(v, Y):
    """Parte de los textos nuevos tan raros como v en el conjunto, y medidas de v fuera del 95 % central. El centro se aprende con una mitad y se compara con la otra."""
    v, p = np.array(v), []
    for i in (0, 1):
        f, otra = rareza(Y[i::2]), Y[1 - i::2]
        p.append((1 + (f(otra) >= f(v[None])[0]).sum()) / (len(otra) + 1))
    a, b = np.percentile(Y, [2.5, 97.5], axis=0)
    return float(np.mean(p)), [n for n, x, l, u in zip(MEDIDAS, v, a, b) if not l <= x <= u]


def banco(ex, d, version, i0):
    rng = np.random.default_rng([SEED, 3, i0])
    P = [receta.sortear(rng, version) for _ in range(BANCO)]
    return P, np.array(list(ex.map(con_receta, [(d, p, i0 + q) for q, p in enumerate(P)], chunksize=25)))


def imitar(ex, d, objetivos, P, X, version, i0):
    rng = np.random.default_rng([SEED, 4, i0])
    t = [(d, p, i0 + 1000 * j + q) for j, v in enumerate(objetivos) for q, p in enumerate(elegir(np.array(v), P, X, rng, version))]
    Y = np.array(list(ex.map(con_receta, t, chunksize=25))).reshape(len(objetivos), NUEVOS, -1)
    return [juzgar(v, y) for v, y in zip(objetivos, Y)], Y, t


def calibrar():
    d = libro()
    with ProcessPoolExecutor(8) as ex:
        P, X = banco(ex, d, "receta completa", 0)
        rng = np.random.default_rng([SEED, 5])
        obj = list(ex.map(con_receta, [(d, receta.sortear(rng), 900000 + i) for i in range(TEXTOS)]))
        for q, tipo in enumerate(REALES):
            obj += list(ex.map(real, [(d, tipo, 100 * q + i) for i in range(TEXTOS)]))
        r, _, _ = imitar(ex, d, obj, P, X, "receta completa", 100000)
    np.savez_compressed(BANCO_NPZ, P=np.array(P), X=X)
    filas = []
    for j, (p, fuera) in enumerate(r):
        filas.append([("hecho con la receta", *REALES)[j // TEXTOS], j % TEXTOS, round(p, 3), len(fuera), "; ".join(fuera)])
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "texto", "p_del_conjunto", "medidas_fuera", "cuales"], filas)
    for a in ("hecho con la receta", *REALES):
        w = [f for f in filas if f[0] == a]
        print(a, "imitados", np.mean([f[2] > .05 for f in w]), "fuera (mediana)", np.median([f[3] for f in w]), [f[2] for f in w])
    pred = {
        "prueba": 29, "semilla": SEED,
        "medida_principal": f"{len(MEDIDAS)} medidas del texto a la vez, frente a {NUEVOS} textos nuevos hechos con los ajustes de la receta que más se parecen",
        "criterio": "la receta imita un texto si al menos el 5 % de los textos nuevos son tan raros como él en el conjunto de las medidas",
        "controles_imitados": {a: round(float(np.mean([f[2] > .05 for f in filas if f[0] == a])), 2) for a in ("hecho con la receta", *REALES)},
        "predicciones": {
            "P1": "la receta completa imita al libro",
            "P2": "sin cambiar de cara a cara, no lo imita",
            "P3": "sin copiar palabras, no lo imita",
        },
        "que_la_refutaria": "que el libro destaque entre los textos de la receta completa: haría falta otro tipo de invento, o una lengua",
        "limite_conocido": "la receta también imita casi todos los textos reales de control: que imite al libro no diría que sea inventado, solo que estas medidas no lo descartan",
        "ya_visto": "los valores del libro en casi todas las medidas, en las pruebas 12, 20, 25, 26 y 28; la receta se escribió sabiéndolos",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    d = libro()
    v, filas, ver, detalle, ajustes = medir(d, np.random.default_rng(SEED)), [], {}, [], []
    z = np.load(BANCO_NPZ)
    with ProcessPoolExecutor(8) as ex:
        for j, version in enumerate(receta.FIJOS):
            P, X = (z["P"].tolist(), z["X"]) if j == 0 else banco(ex, d, version, 10000 * j)
            r, Y, t = imitar(ex, d, [v], P, X, version, 200000 + 10000 * j)
            p, fuera = r[0]
            filas.append([version, round(p, 3), "sí" if p > .05 else "no", len(fuera), "; ".join(fuera)])
            q = np.percentile(Y[0], [2.5, 50, 97.5], axis=0)
            detalle += [[version, m, round(float(a), 3), *(round(float(b), 3) for b in q[:, i])] for i, (m, a) in enumerate(zip(MEDIDAS, v))]
            w = np.percentile([a[1] for a in t], [5, 50, 95], axis=0)
            ajustes += [[version, k, *(round(float(b), 2) for b in w[:, i])] for i, k in enumerate(receta.NOMBRES)]
            print(*filas[-1], sep=" | ")
        for q, tipo in enumerate(REALES):
            Y = np.array(list(ex.map(real, [(d, tipo, 5000 + 1000 * q + i) for i in range(NUEVOS)], chunksize=5)))
            p, fuera = juzgar(v, Y)
            filas.append([f"textos reales: {tipo}", round(p, 3), "sí" if p > .05 else "no", len(fuera), "; ".join(fuera)])
            c = np.percentile(Y, [2.5, 50, 97.5], axis=0)
            detalle += [[f"textos reales: {tipo}", m, round(float(a), 3), *(round(float(b), 3) for b in c[:, i])] for i, (m, a) in enumerate(zip(MEDIDAS, v))]
            print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}.csv", ["receta", "p_del_conjunto", "imita_al_libro", "medidas_fuera", "cuales"], filas)
    guardar(RES / f"{BASE}_medidas.csv", ["receta", "medida", "libro", "2.5 %", "mediana", "97.5 %"], detalle)
    guardar(RES / f"{BASE}_ajustes.csv", ["receta", "ajuste", "5 %", "mediana", "95 %"], ajustes)
    p = {f[0]: f[1] for f in filas}
    ver = {"p": p, "P1": p["receta completa"] > .05, "P2": p["sin cambiar de cara a cara"] <= .05, "P3": p["sin copiar palabras"] <= .05}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in detalle[:len(MEDIDAS)] + ajustes[:len(receta.NOMBRES)]:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
