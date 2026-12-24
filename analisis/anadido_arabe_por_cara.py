"""Añadido a la prueba 27, después de verla: ¿aguantan las tres combinaciones en árabe que pasaron el umbral?

Uso: python3 -I analisis/anadido_arabe_por_cara.py .     # después de la prueba 29

Regla fijada antes de ejecutarlo. Una combinación se sostiene solo si cumple las dos condiciones:
1. con otros tres repartos de renglones, su ventaja supera a la de todos los controles negativos nuevos (120), que incluyen textos de la receta de la prueba 29
   ajustada al libro;
2. las claves halladas en cada cara con distintos renglones coinciden al menos tanto como en el 5 % más bajo de los textos árabes con clave.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_clave_por_cara as p  # noqa: E402
import prueba_receta as pr  # noqa: E402
import receta  # noqa: E402
from orden import codificar  # noqa: E402
from secuencias import como_el_trazado, con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

SEED, REPARTOS, CADA = 20270127, 3, 30
CASOS = (("forma", "izquierda a derecha"), ("forma y puntos", "izquierda a derecha"), ("forma y puntos", "derecha a izquierda"))
TIPOS = (*p.NEGATIVOS, "receta de la prueba 29")


def medir(d, tablas, i):
    """Ventaja por signo con otros repartos de renglones, y coincidencia entre las claves de una misma cara."""
    g = n = 0
    igual, peso = 0.0, 0.0
    for c, rs in enumerate(d.values()):
        for k in range(REPARTOS):
            o, claves = np.random.default_rng([SEED, 7, k, c]).permutation(len(rs)), []
            for f in range(3):
                a, b = [rs[q] for u, q in enumerate(o) if u % 3 != f], [rs[q] for u, q in enumerate(o) if u % 3 == f]
                tipos = sorted({s for r in a for s in r if s is not None}, key=str)
                t = {s: q for q, s in enumerate(tipos)}
                (xa, ia), (xb, ib) = p.pc.numeros(a, t), p.pc.numeros(b, t)
                if not len(xb):
                    continue
                v = np.bincount(xa).astype(float)
                clave = p.buscar(xa, ia, v, *tablas, p.VUELTAS, p.INTENTOS, 10000 * i + 100 * c + 10 * k + f)[1]
                frec = float(np.log((v + 0.5) / (v.sum() + 0.5 * len(v)))[xb].sum())
                g += p.nota(xb, ib, clave, v, *tablas) - max(frec, p.pc.sin_clave(xa, ia, xb, ib, v))
                n += len(xb)
                claves.append(({s: int(clave[q]) for s, q in t.items()}, {s: v[q] for s, q in t.items()}))
            for x in range(len(claves)):
                for y in range(x):
                    for s in claves[x][0].keys() & claves[y][0].keys():
                        w = claves[x][1][s]
                        igual += w * (claves[x][0][s] == claves[y][0][s])
                        peso += w
    return g / n, igual / peso


def tarea(t):
    d, tipo, cuenta, par, i = t
    rng, (alf, tablas, ctl) = np.random.default_rng([SEED, i]), p.po.lenguas()["árabe"]
    if tipo == "libro":
        return medir(d, tablas, i)
    if tipo == TIPOS[3]:
        libro = pr.libro()
        formas, q, puntos = pr.datos(libro)
        e, out = receta.escribir(par, [sum(map(len, rs)) for rs in d.values()], q, puntos, rng), {}
        for (c, rs), x in zip(d.items(), e):
            s = [f"{f}" if cuenta == "forma" else f"{f}|{u}" for f, u in x]
            out[c] = como_el_trazado(con_errores(codificar(s)[0], rng, p.ERROR), rs)
        return medir(out, tablas, i)
    # Los demás se hacen como en la prueba 27, con semillas nuevas
    out = {}
    guardado, p.medir = p.medir, lambda a, *_: out.update(a) or [0]
    try:
        p.control((d, "árabe", tipo, 1, i))
    finally:
        p.medir = guardado
    return medir(out, tablas, i)


def main():
    D = {c: p.libro(c) for c in ("forma", "forma y puntos")}
    z = np.load(pr.BANCO_NPZ)
    v = np.array(pr.medir(pr.libro(), np.random.default_rng(pr.SEED)))
    ajustes = pr.elegir(v, z["P"].tolist(), z["X"], np.random.default_rng(SEED), "receta completa")
    t = [(D[c], tipo, c, ajustes[i], 50000 + 1000 * a + 100 * b + i) for a, c in enumerate(D) for b, tipo in enumerate((*TIPOS, "clave")) for i in range(CADA)]
    libro = [({k: p.pc.reves(r) if s.startswith("derecha") else r for k, r in D[c].items()}, "libro", c, None, 90000 + q) for q, (c, s) in enumerate(CASOS)]
    with ProcessPoolExecutor(8) as ex:
        r = np.array(list(ex.map(tarea, t + libro, chunksize=2)))
    filas, lim = [], {}
    for a, c in enumerate(D):
        for b, tipo in enumerate((*TIPOS, "clave")):
            w = r[(a * 5 + b) * CADA:(a * 5 + b + 1) * CADA]
            filas.append([c, "", tipo, CADA, *(round(float(q), 3) for q in (np.median(w[:, 0]), w[:, 0].max(), np.percentile(w[:, 1], 5), np.median(w[:, 1]), np.percentile(w[:, 1], 95))), ""])
        neg, pos = r[a * 5 * CADA:(a * 5 + 4) * CADA], r[(a * 5 + 4) * CADA:(a * 5 + 5) * CADA]
        lim[c] = (neg[:, 0].max(), float(np.percentile(pos[:, 1], 5)), pos)
        filas[-1][-1] = f"{float(((pos[:, 0] > lim[c][0]) & (pos[:, 1] >= lim[c][1])).mean()):.2f} detectados"
    for (c, s), (g, e) in zip(CASOS, r[len(t):]):
        filas.append([c, s, "libro", 1, round(float(g), 3), "", "", round(float(e), 3), "", "se sostiene" if g > lim[c][0] and e >= lim[c][1] else "no se sostiene"])
    guardar(p.RES / "prueba_clave_por_cara_arabe.csv", ["cuenta", "sentido", "texto", "textos", "ventaja_mediana", "ventaja_maxima", "coincidencia_5", "coincidencia_mediana", "coincidencia_95", "resultado"], filas)
    for f in filas:
        print(*f, sep=" | ")


if __name__ == "__main__":
    main()
