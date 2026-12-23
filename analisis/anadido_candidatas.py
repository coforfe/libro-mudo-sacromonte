"""Añadido a la prueba 23, después de ver el resultado: ¿se sostienen las tres combinaciones que pasaron el umbral?

Uso: python3 -I analisis/anadido_candidatas.py .

La regla se fijó antes de ejecutarlo. Una candidata se sostiene solo si cumple las dos cosas:
1. su ventaja supera a la de 60 controles negativos hechos con la misma manera de contar signos; 24 imitan el orden de cada cara por separado,
   porque la prueba 26 mostró que las caras difieren y los controles anteriores no lo imitaban;
2. con seis repartos distintos de las caras, la ventaja mediana sigue por encima de ese umbral y las claves coinciden en el 60 % o más de los signos.
Como control positivo, un texto con clave verdadera pasa por los mismos seis repartos. No escribe claves ni lecturas.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import claves_once as co  # noqa: E402
import prueba_clave as pc  # noqa: E402
import prueba_clave_once as p23  # noqa: E402
from inventos import FAMILIAS  # noqa: E402
from orden import codificar  # noqa: E402
from secuencias import como_el_trazado, con_errores, markov  # noqa: E402
from transcripcion import guardar  # noqa: E402

SEED = 20270123
CANDIDATAS = (("cuerpo", "aljamiado", 1), ("cuerpo", "aljamiado sin puntos", 1), ("forma", "árabe", -1))
CARAS = co.BUSCA + co.MIDE


def libro(cuenta, sentido):
    return {c: [r[::sentido] for r in pc.renglones((c,), cuenta)] for c in CARAS}


def junta(d, caras):
    return [r for c in caras for r in d[c]]


def negativo(t):
    k, tipo, i = t
    cuenta, l, sentido = CANDIDATAS[k]
    rng, d, T = np.random.default_rng([SEED, k, i]), libro(cuenta, sentido), p23.lenguas()
    r1, r2 = junta(d, co.BUSCA), junta(d, co.MIDE)
    n = sum(map(len, r1)) + sum(map(len, r2))
    if tipo == "cada cara con su orden":
        s = [x for c in CARAS for x in markov(d[c] if rng.random() < .5 else pc.reves(d[c]), sum(map(len, d[c])), rng)]
        s = codificar([str(x) for x in s])[0]
        y, n1 = con_errores(s, rng, 0.10), sum(map(len, r1))
        return co.medir(como_el_trazado(y[:n1], r1), como_el_trazado(y[n1:], r2), T[l][1], i)[:2]
    otro = next(iter(T[tipo][2].values())) if tipo in T else None
    return co.negativo(r1, r2, T[l][1], tipo, otro, 0.10, i, rng)[:2] if n else None


def reparto(t):
    """Una búsqueda con otras caras. Devuelve ventaja y clave por signo."""
    d, l, q = t
    o = np.random.default_rng([SEED, 9, q]).permutation(len(CARAS))
    r1, r2 = junta(d, [CARAS[j] for j in sorted(o[:7])]), junta(d, [CARAS[j] for j in sorted(o[7:])])
    g, _, clave, tipos, _ = co.medir(r1, r2, p23.lenguas()[l][1], 100 + q)
    return g, dict(zip(tipos, clave.tolist()))


def estable(v, d):
    """Ventaja mediana y parte de los signos del libro con la misma letra en dos repartos, de media."""
    s = [x for r in junta(d, CARAS) for x in r if x is not None]
    return float(np.median([g for g, _ in v])), float(np.mean([np.mean([a.get(x, -1) == b.get(x, -2) for x in s]) for (_, a), (_, b) in combinations(v, 2)]))


def main():
    otras = ("castellano", "latín", "italiano", "catalán", "hebreo")
    tipos = ["cada cara con su orden"] * 24 + [f for f in FAMILIAS for _ in range(5)] + [otras[i % 5] for i in range(36 - 5 * len(FAMILIAS))]
    neg = [(k, t, i) for k in range(3) for i, t in enumerate(tipos)]
    rng, casos = np.random.default_rng(SEED), []
    for cuenta, l, sentido in CANDIDATAS:
        d = libro(cuenta, sentido)
        texto = next(iter(p23.lenguas()[l][2].values()))
        n = [sum(map(len, d[c])) for c in CARAS]
        j = int(rng.integers(0, len(texto) - sum(n)))
        y, cont, k = con_errores(codificar(texto[j:j + sum(n)])[0], rng, 0.10), {}, 0
        for c, m in zip(CARAS, n):
            cont[c] = como_el_trazado(y[k:k + m], d[c])
            k += m
        casos += [(d, l, q) for q in range(6)] + [(cont, l, q) for q in range(6)]
    with ProcessPoolExecutor(8) as ex:
        vn = np.array(list(ex.map(negativo, neg, chunksize=2)))
        vr = list(ex.map(reparto, casos))
    filas = []
    for k, (cuenta, l, sentido) in enumerate(CANDIDATAS):
        w = vn[60 * k:60 * k + 60]
        r1, r2 = (junta(libro(cuenta, sentido), c) for c in (co.BUSCA, co.MIDE))
        g = co.medir(r1, r2, p23.lenguas()[l][1], 1)[0]
        techo = float(w[:, 0].max())
        for q, (nom, d) in enumerate((("libro", casos[12 * k][0]), ("control con clave", casos[12 * k + 6][0]))):
            m, e = estable(vr[12 * k + 6 * q:12 * k + 6 * q + 6], d)
            filas.append([cuenta, l, "izquierda a derecha" if sentido == 1 else "derecha a izquierda", nom, round(g, 3) if q == 0 else "", round(techo, 3),
                          int((w[:, 0] >= g).sum()) if q == 0 else "", round(m, 3), round(e, 3), "sí" if (q or g > techo) and m > techo and e >= .6 else "no"])
    guardar(p23.RES / "prueba_clave_once_candidatas.csv", ["cuenta", "lengua", "sentido", "texto", "ventaja", "umbral_nuevo", "negativos_que_la_igualan", "ventaja_en_seis_repartos",
                                                           "misma_letra_entre_repartos", "se_sostiene"], filas)
    for f in filas:
        print(*f, sep=" | ")


if __name__ == "__main__":
    main()
