"""Añadido a la prueba 20, después de ver el resultado: cómo depende la cola del lugar y del signo siguiente, y si eso indica un sentido.

Uso: python3 -I analisis/anadido_cola_detalle.py .

1. Parte de signos con cada cola al principio, en medio y al final del renglón, en las ocho caras de la prueba y en las tres últimas.
2. Lo mismo a cuerpo igual, con el valor esperado al barajar las colas entre signos del mismo cuerpo.
3. Diferencia entre lo que la cola depende de la cola siguiente y de la anterior, en el libro y en los controles escritos en cada sentido.
"""
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_cola as pc  # noqa: E402
from secuencias import CARAS, cadenas  # noqa: E402
from transcripcion import guardar  # noqa: E402

CARAS.update({c: "prueba_ultimas_caras" for c in ("7a", "7b", "8b")})
SEED, VECES = 20270120, 5000


def lugares(rs):
    return [(s, 0 if i == 0 else 2 if i == len(r) - 1 else 1) for r in rs for i, s in enumerate(r) if s]


def main():
    rng, filas = np.random.default_rng(SEED), []
    grupos = {"ocho caras": pc.OCHO, "7a, 7b y 8b": ("7a", "7b", "8b")}
    for g, caras in grupos.items():
        rs = [r for v in cadenas(pc.RES, caras).values() for r in v]
        v = sorted(lugares(rs), key=lambda t: t[0][0])
        cuerpo = np.unique([t[0][0] for t in v], return_inverse=True)[1]
        cola, lugar = np.array([t[0][1] for t in v]), np.array([t[1] for t in v])
        orden = np.argsort(rng.random((VECES, len(v))) + cuerpo, axis=1)
        for c in ["alguna", *(k for k, n in Counter(cola).most_common() if k != "0" and n >= 20)]:
            x = cola != "0" if c == "alguna" else cola == c
            for q, nom in enumerate(("principio", "medio", "final")):
                m = lugar == q
                real, nulo = x[m].sum(), x[orden][:, m].sum(1)
                p = min(1.0, 2 * min((1 + (nulo >= real).sum()) / (VECES + 1), (1 + (nulo <= real).sum()) / (VECES + 1)))
                filas.append([g, c, nom, int(m.sum()), int(real), round(float(nulo.mean()), 1), round(float(p), 4)])
    guardar(pc.RES / "prueba_cola_lugares.csv", ["caras", "cola", "lugar", "signos", "con_esa_cola", "esperados_a_cuerpo_igual", "p"], filas)
    for f in filas:
        print(*f, sep=" | ")
    rs = [r for v in cadenas(pc.RES, pc.OCHO).values() for r in v]
    t = [(rs, c, 1000 * q + i) for q, c in enumerate(pc.CASOS[:2]) for i in range(pc.TEXTOS)]
    with ProcessPoolExecutor(8) as ex:
        z = np.array([a[0] for a in ex.map(pc.control, t, chunksize=5)])
    s = []
    for g, caras in grupos.items():
        w = pc.perfil([r for v in cadenas(pc.RES, caras).values() for r in v], rng)[0]
        s.append([f"libro, {g}", "", 1, round(w[3], 1), round(w[2], 1), round(w[3] - w[2], 1), "", ""])
    d = z[:, 3] - z[:, 2]
    for q, c in enumerate(pc.CASOS[:2]):
        for inv, nom in ((False, "de izquierda a derecha en la secuencia"), (True, "al revés")):
            m = np.array([(i // pc.TEXTOS == q) and ((i % pc.TEXTOS % 4 > 1) == inv) for i in range(len(d))])
            s.append([c, nom, int(m.sum()), round(float(np.median(z[m, 3])), 1), round(float(np.median(z[m, 2])), 1), round(float(np.median(d[m])), 1), *(round(float(a), 1) for a in np.percentile(d[m], [5, 95]))])
    guardar(pc.RES / "prueba_cola_sentido.csv", ["texto", "sentido", "textos", "z_cola_siguiente", "z_cola_anterior", "diferencia", "diferencia_5", "diferencia_95"], s)
    for f in s:
        print(*f, sep=" | ")


if __name__ == "__main__":
    main()
