"""Prueba 32: ¿hay textos reales tan repetitivos y cambiantes como el libro?

Uso:
  python3 -I analisis/prueba_reales_ajustados.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_reales_ajustados.py . comprobar

La prueba 29 ajustó la receta al libro, pero no los textos reales. Aquí se hace lo mismo con ellos: se prueban 1.600 trozos de diez libros en cinco lenguas,
con varias maneras de escribirlos, se eligen los 40 que más se parecen al libro y se hacen 160 textos nuevos cerca de ellos. Hay dos versiones: el texto tal
cual, y el texto con fórmulas, es decir, con frases del propio libro real que se repiten muchas veces, como en rezos o listas.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270032
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_receta as pr  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS = ROOT / "resultados", "prueba_reales_ajustados", 10
BANCO_NPZ = ROOT / "datos/derivados/prueba_reales_ajustados_banco.npz"      # intermedio, fuera de git
# Libro, lugar, parte de los signos que dependen de la letra anterior, saltos entre caras, parte del texto que son fórmulas y cuántas fórmulas hay
AJUSTES = ("libro", "lugar", "fijeza", "salto", "formulas", "cuantas")
VERSIONES = ("sin fórmulas", "con fórmulas")
_L = []


def libros():
    if not _L:
        T = pr.pi.libros()
        _L.extend((f"{l} {i + 1}", s) for l in sorted(T) for i, s in enumerate(T[l]))
    return _L


def sortear(rng, version):
    q = [float(rng.random()) for _ in AJUSTES]
    return q if version == VERSIONES[1] else [*q[:4], 0.0, 0.0]


def mover(par, rng, version):
    q = [par[0], *(float(np.clip(v + 0.08 * rng.normal(), 0, 0.999)) for v in par[1:])]
    return q if version == VERSIONES[1] else [*q[:4], 0.0, 0.0]


def letras(par, largos, rng):
    """Letras de cada cara."""
    L = libros()
    s = L[int(par[0] * len(L))][1]
    n, sitio = sum(largos), par[1]
    K = int(np.exp(np.log(2) + par[5] * np.log(20)))

    def frases(j):
        out = []
        for _ in range(K):
            a = min(len(s) - 40, max(0, j + int(rng.integers(0, 4 * n))))
            out.append(s[a:a + int(rng.integers(6, 26))])
        return out
    j = int(sitio * (len(s) - 6 * n))
    F, caras = frases(j), []
    for largo in largos:
        if rng.random() < par[3]:
            j = int(rng.integers(0, len(s) - 6 * n))
            F = frases(j)
        cara = []
        while len(cara) < largo:
            # Con fórmulas de unas 15 letras y trozos nuevos también de unas 15, la parte de fórmulas es la pedida
            if rng.random() < 0.8 * par[4]:
                cara += F[int(rng.integers(K))]
            else:
                k = int(rng.integers(6, 26))
                cara += s[j:j + k]
                j += k
        caras.append(cara[:largo])
    return caras


def texto(t):
    """Escribe el texto real con los signos del libro, conservando las frecuencias de los dos, y lo mide."""
    d, par, i = t
    rng = np.random.default_rng([SEED, 1, i])
    caras = letras(par, [sum(map(len, rs)) for rs in d.values()], rng)
    v = [s for rs in d.values() for r in rs for s in r if s]
    signos, n = np.unique(["|".join(s) for s in v], return_counts=True)
    signos = [tuple(str(s).split("|")) for s in signos]
    u, m = np.unique([c for cara in caras for c in cara], return_counts=True)
    falta, de = m / m.sum(), {c: [] for c in u}
    for q in np.argsort(-n * np.exp(0.3 * rng.normal(size=len(n)))):
        vacias = [j for j, c in enumerate(u) if not de[c]]
        j = max(vacias, key=lambda a: falta[a]) if vacias and rng.random() < 0.5 else int(np.argmax(falta))
        de[u[j]].append(q)
        falta[j] -= n[q] / n.sum()
    peso = {}
    for c in u:
        de[c] = de[c] or [int(np.argmax(n))]
        peso[c] = n[de[c]] / n[de[c]].sum()
    fijo, out = {}, []
    for cara in caras:
        fila, antes = [], ""
        for c in cara:
            if rng.random() < par[2]:
                if (antes, c) not in fijo:
                    fijo[antes, c] = de[c][int(rng.choice(len(de[c]), p=peso[c]))]
                q = fijo[antes, c]
            else:
                q = de[c][int(rng.choice(len(de[c]), p=peso[c]))]
            fila.append(signos[q])
            antes = c
        out.append(fila)
    return pr.medir(pr.colocar(d, out, rng), rng)


def elegir(v, P, X, rng, version):
    s = pr.escala(X)[1]
    o = np.argsort((np.clip((X - v) / s, -6, 6) ** 2).sum(1))[:pr.ELEGIDOS]
    return [mover(P[o[int(rng.integers(pr.ELEGIDOS))]], rng, version) for _ in range(pr.NUEVOS)]


def imitar(ex, d, objetivos, P, X, version, i0):
    rng = np.random.default_rng([SEED, 4, i0])
    t = [(d, p, i0 + 1000 * j + q) for j, v in enumerate(objetivos) for q, p in enumerate(elegir(np.array(v), P, X, rng, version))]
    Y = np.array(list(ex.map(texto, t, chunksize=20))).reshape(len(objetivos), pr.NUEVOS, -1)
    return [pr.juzgar(v, y) for v, y in zip(objetivos, Y)], Y, t


def calibrar():
    d, guardado = pr.libro(), {}
    with ProcessPoolExecutor(8) as ex:
        for j, version in enumerate(VERSIONES):
            rng = np.random.default_rng([SEED, 3, j])
            P = [sortear(rng, version) for _ in range(pr.BANCO)]
            guardado[f"P{j}"], guardado[f"X{j}"] = np.array(P), np.array(list(ex.map(texto, [(d, p, 10000 * j + q) for q, p in enumerate(P)], chunksize=20)))
        rng = np.random.default_rng([SEED, 5])
        obj = list(ex.map(texto, [(d, sortear(rng, VERSIONES[1]), 900000 + i) for i in range(TEXTOS)]))
        # Textos de la receta de la prueba 29, con los ajustes que más se parecen al libro
        z = np.load(pr.BANCO_NPZ)
        A = pr.elegir(np.array(pr.medir(d, np.random.default_rng(pr.SEED))), z["P"].tolist(), z["X"], np.random.default_rng(SEED), "receta completa")[:TEXTOS]
        obj += list(ex.map(pr.con_receta, [(d, a, 910000 + i) for i, a in enumerate(A)]))
        r, _, _ = imitar(ex, d, obj, guardado["P1"].tolist(), guardado["X1"], VERSIONES[1], 100000)
    np.savez_compressed(BANCO_NPZ, **guardado)
    tipos = ("texto real con fórmulas", "receta de la prueba 29")
    filas = [[tipos[j // TEXTOS], j % TEXTOS + 1, round(p, 3), len(f), "; ".join(f)] for j, (p, f) in enumerate(r)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "texto", "p_del_conjunto", "medidas_fuera", "cuales"], filas)
    imitados = {a: round(float(np.mean([f[2] > .05 for f in filas if f[0] == a])), 2) for a in tipos}
    for a in tipos:
        print(a, imitados[a], [f[2] for f in filas if f[0] == a], [f[3] for f in filas if f[0] == a])
    pred = {
        "prueba": 32, "semilla": SEED,
        "medida_principal": f"las {len(pr.MEDIDAS)} medidas de la prueba 29 a la vez, frente a {pr.NUEVOS} textos nuevos cercanos a los trozos reales que más se parecen",
        "criterio": "el de la prueba 29: los textos reales imitan al libro si al menos el 5 % de los nuevos son tan raros como él",
        "controles_imitados": imitados,
        "predicciones": {
            "P1": "los textos reales sin fórmulas, aun ajustados, no imitan al libro",
            "P2": "los textos reales con fórmulas sí lo imitan",
            "P3": "con fórmulas, el libro se sale en menos medidas que sin ellas",
        },
        "que_la_refutaria": "que ni con fórmulas se acerquen tanto como la receta de la prueba 29 (entre el 3 y el 7 %)",
        "limite_conocido": "las fórmulas se fabrican con frases de textos reales; no son un texto religioso repetitivo de verdad",
        "ya_visto": "las medidas del libro y el resultado de la prueba 29 con textos reales sin ajustar",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    d, z = pr.libro(), np.load(BANCO_NPZ)
    v, filas, detalle, ajustes = np.array(pr.medir(d, np.random.default_rng(pr.SEED))), [], [], []
    with ProcessPoolExecutor(8) as ex:
        for j, version in enumerate(VERSIONES):
            r, Y, t = imitar(ex, d, [v] * 4, z[f"P{j}"].tolist(), z[f"X{j}"], version, 200000 + 10000 * j)
            filas += [[version, k + 1, round(p, 3), len(f), "; ".join(f)] for k, (p, f) in enumerate(r)]
            q = np.percentile(Y.reshape(-1, Y.shape[-1]), [2.5, 50, 97.5], axis=0)
            detalle += [[version, m, round(float(a), 3), *(round(float(b), 3) for b in q[:, i])] for i, (m, a) in enumerate(zip(pr.MEDIDAS, v))]
            P = np.array([a[1] for a in t])
            ajustes += [[version, k, *(round(float(b), 2) for b in np.percentile(P[:, i], [5, 50, 95]))] for i, k in enumerate(AJUSTES) if i]
            u, n = np.unique((P[:, 0] * len(libros())).astype(int), return_counts=True)
            ajustes += [[version, f"parte de {libros()[a][0]}", "", round(float(b / n.sum()), 2), ""] for a, b in zip(u, n)]
    guardar(RES / f"{BASE}.csv", ["textos_reales", "vez", "p_del_conjunto", "medidas_fuera", "cuales"], filas)
    guardar(RES / f"{BASE}_medidas.csv", ["textos_reales", "medida", "libro", "2.5 %", "mediana", "97.5 %"], detalle)
    guardar(RES / f"{BASE}_ajustes.csv", ["textos_reales", "ajuste", "5 %", "mediana", "95 %"], ajustes)
    p = {a: float(np.median([f[2] for f in filas if f[0] == a])) for a in VERSIONES}
    n = {a: float(np.median([f[3] for f in filas if f[0] == a])) for a in VERSIONES}
    ver = {"p_mediana_de_cuatro": {a: round(b, 3) for a, b in p.items()}, "medidas_fuera": n, "P1": p[VERSIONES[0]] <= .05, "P2": p[VERSIONES[1]] > .05, "P3": n[VERSIONES[1]] < n[VERSIONES[0]]}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas + ajustes:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
