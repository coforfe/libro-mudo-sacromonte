"""Repaso de la prueba 76, hecho después de ver su resultado: ¿hay una explicación más sencilla que dos manos?

Uso: python3 -I analisis/prueba_misma_mano_repaso.py .

Se busca si el cambio entre las láminas 3 a 5 y 6 a 8 se debe a unos pocos signos, a una cara, a la tanda en que se leyó cada cara o a que unas láminas estén más apretadas que otras. No lleva predicción sellada.
"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np

SEED = 20270076
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_misma_mano as mano  # noqa: E402
from secuencias import CARAS  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, VECES = ROOT / "resultados", "prueba_misma_mano_repaso", 2000


def quedan(d, caras):
    """Los datos de unas caras, con los renglones numerados de nuevo."""
    cara, i, A, B, y, k = d
    q = [r for r, c in enumerate(cara) if c in caras]
    nuevo = {r: n for n, r in enumerate(q)}
    m = np.isin(i, q)
    return [cara[r] for r in q], np.array([nuevo[r] for r in i[m]]), A[m], B[m], y[m], k


def sin_apretar(d):
    """Quita lo que cada forma cambia según lo apretada que está su cara (interacción de cada forma con el espacio medio de la cara)."""
    cara, i, A, B, y, k = d
    n, c = len(k), np.array(cara)[i]
    u = {q: y[c == q].mean() for q in set(cara)}
    w = np.array([u[q] for q in c]) - y.mean()
    D = np.zeros((len(y), 4 * n))
    for q, v in enumerate((A, B)):
        m = v < n
        D[m, q * n + v[m]], D[m, (q + 2) * n + v[m]] = 1, 10 * w[m]
    e = y - np.array([u[q] for q in c])
    coef = np.linalg.solve(D.T @ D + 2 * np.eye(4 * n), D.T @ e)
    return cara, i, A, B, y - D[:, 2 * n:] @ coef[2 * n:], k


def main():
    d = mano.datos()
    cara, i, A, B, y, cods = d
    n, todas, filas = len(cods), sorted(set(cara)), []

    def z(x, grupo, veces=VECES):
        return mano.medir(*x[:5], n, np.random.default_rng(SEED), veces, grupo(x[0]))[0]

    def mitad(cs):
        return [c[0] in "345" for c in cs]
    # 1. Las diez maneras de partir las seis láminas en tres y tres
    for g in combinations("45678", 2):
        g = "3" + "".join(g)
        r = z(d, lambda cs, g=g: [c[0] in g for c in cs])
        filas.append(["láminas " + ", ".join(g) + " frente a las demás", round(r[2], 2), round(r[3], 4)])
    # 2. Caras leídas en la misma tanda, caras de una misma lámina y sin cada cara
    a_la_vez = {b: [c for c in todas if CARAS[c] == b] for b in sorted(set(CARAS.values()))}
    pares = [("leídas a la vez: ", v) for v in a_la_vez.values() if len(v) == 2] + [("leídas a la vez: ", list(p)) for p in combinations(a_la_vez["prueba_ultimas_caras"], 2)]
    for n0, v in pares:
        r = z(quedan(d, v), lambda cs: cs)
        filas.append([n0 + " y ".join(v), round(r[2], 2), round(r[3], 4)])
    for c in todas:
        r = z(quedan(d, [q for q in todas if q != c]), mitad)
        filas.append([f"3 a 5 frente a 6 a 8, sin la cara {c}", round(r[2], 2), round(r[3], 4)])
    # 3. Quitando el efecto de que unas caras estén más apretadas
    r = z(sin_apretar(d), mitad)
    filas.append(["3 a 5 frente a 6 a 8, descontando lo apretada que está cada cara", round(r[2], 2), round(r[3], 4)])
    for g, t in (("345", "solo láminas 3, 4 y 5, unas frente a otras"), ("678", "solo láminas 6, 7 y 8, unas frente a otras")):
        r = z(quedan(d, [c for c in todas if c[0] in g]), lambda cs: [c[0] for c in cs])
        filas.append([t, round(r[2], 2), round(r[3], 4)])
    guardar(RES / f"{BASE}.csv", ["comparación", "z", "p"], filas)
    # 4. Qué formas cambian: sitio a cada lado, en tanto por ciento, en cada mitad del libro
    m = np.bincount(i, y) / np.bincount(i)
    e, h, formas = y - m[i], np.array(mitad(cara))[i], []
    D = np.zeros((len(y), 4 * n))
    for q, v in enumerate((A, B)):
        k = v < n
        D[k, (2 * q + h[k]) * n + v[k]] = 1
    M = D.T @ D + 2 * np.eye(4 * n)
    coef = np.linalg.solve(M, D.T @ e)
    s2, V = float((e - D @ coef).var()), np.linalg.inv(M)
    for j, c in enumerate(cods):
        for q, lado in enumerate(("hasta el signo de la derecha", "hasta el signo de la izquierda")):
            u, v = (2 * q + 1) * n + j, 2 * q * n + j
            dif = coef[u] - coef[v]
            formas.append([str(c), lado, int((h & ((A, B)[q] == j)).sum()), int((~h & ((A, B)[q] == j)).sum()), round(100 * float(np.expm1(dif)), 1), round(float(dif / np.sqrt(s2 * (V[u, u] + V[v, v] - 2 * V[u, v]))), 2)])
    formas.sort(key=lambda f: -abs(f[5]))
    guardar(RES / f"{BASE}_formas.csv", ["cuerpo", "espacio", "veces en 3 a 5", "veces en 6 a 8", "diferencia en %", "z"], formas)
    # 5. Sin las formas que más cambian
    fuera, extra = [], []
    for c in [f[0] for f in formas]:
        if c not in fuera:
            fuera.append(c)
        if len(fuera) == 3:
            break
    for q in range(1, 4):
        w = [j for j, c in enumerate(cods) if str(c) in fuera[:q]]
        k = ~np.isin(A, w) & ~np.isin(B, w)
        r = mano.medir(cara, i[k], A[k], B[k], y[k], n, np.random.default_rng(SEED), VECES, mitad(cara))[0]
        extra.append(["3 a 5 frente a 6 a 8, sin " + ", ".join(fuera[:q]), round(r[2], 2), round(r[3], 4)])
    guardar(RES / f"{BASE}.csv", ["comparación", "z", "p"], filas + extra)
    dens = [[c, round(float(np.exp(y[np.array(cara)[i] == c].mean())), 4)] for c in todas]
    guardar(RES / f"{BASE}_apretadas.csv", ["cara", "espacio típico entre signos, en anchos de foto"], dens)
    # 6. A qué mitad se parece cada cara, con una regla que no la ha visto; y lo mismo sin el signo que más cambia
    cs, voto = np.array(cara)[i], []
    w = [j for j, c in enumerate(cods) if str(c) == fuera[0]]
    for c in todas:
        f = [c]
        for quita in ([], w):
            k = ~np.isin(A, quita) & ~np.isin(B, quita)
            X = np.zeros((len(y), 2 * n))
            for q, v in enumerate((A, B)):
                X[v < n, q * n + v[v < n]] = 1
            dentro, s = k & (cs != c), np.where(h, 1.0, -1.0)
            X2 = np.hstack([X, X * s[:, None]])
            b = np.linalg.solve(X2[dentro].T @ X2[dentro] + 5 * np.eye(4 * n), X2[dentro].T @ e[dentro])
            t = k & (cs == c)
            a1, a2 = X[t] @ (b[:2 * n] + b[2 * n:]), X[t] @ (b[:2 * n] - b[2 * n:])
            f.append(round(float(((e[t] - a2) ** 2 - (e[t] - a1) ** 2).sum() / (2 * s2)), 2))
        voto.append(f)
    guardar(RES / f"{BASE}_caras.csv", ["cara", "se parece a 3 a 5 (positivo) o a 6 a 8 (negativo)", f"sin {fuera[0]}"], voto)
    for f in filas + extra + formas[:10] + dens + voto:
        print(*f, sep=" | ")


if __name__ == "__main__":
    main()
