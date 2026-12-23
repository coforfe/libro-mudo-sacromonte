"""Añadido a la prueba 26, después de ver el resultado: ¿de dónde viene la diferencia entre caras?

Uso: python3 -I analisis/anadido_caras_detalle.py .

1. Repite la medida juntando los signos que los lectores confunden entre sí: si la diferencia fuera de lectura, debería casi desaparecer.
2. La repite quitando los renglones que comparten secuencias largas, por si todo viniera de unas pocas repeticiones.
3. Mira si dentro de una misma cara se parecen más los renglones seguidos que los separados.
4. Lista los signos que más cambian de una cara a otra y las secuencias más largas repetidas, con sus renglones.
"""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_caras_iguales as pi  # noqa: E402
from secuencias import cadenas, nombre  # noqa: E402
from transcripcion import guardar  # noqa: E402

SEED = 20270126
# Grupos de cuerpos que se confunden en las tablas de confusiones de las pruebas 1, 5, 8, 15 y 21
GRUESO = {**dict.fromkeys(("TE", "GR", "PI", "PC", "CR", "TR", "DT", "D1", "BA"), "barra"), **dict.fromkeys(("CH", "OK", "RO", "CG", "NN"), "ángulo"),
          **dict.fromkeys(("LA", "LD", "LK", "LI", "HD", "HI", "UN", "DK"), "alta")}


def largas(caras_rs, minimo=5):
    """Secuencias repetidas de ese largo o más, sin las contenidas en otra."""
    out = []
    for k in range(20, minimo - 1, -1):
        d = {}
        for c, rs in caras_rs.items():
            for i, r in enumerate(rs, 1):
                for j in range(len(r) - k + 1):
                    if None not in r[j:j + k]:
                        d.setdefault(tuple(r[j:j + k]), []).append((c, i, j))
        for g, v in sorted(d.items(), key=str):
            if len(v) > 1 and not any(set((c, i) for c, i, _ in v) <= s and nombre(g) in t for t, s, _ in out):
                out.append((nombre(g), {(c, i) for c, i, _ in v}, v))
    return out


def main():
    rng, C = np.random.default_rng(SEED), cadenas(pi.RES, tuple(pi.CARAS))
    L = largas(C)
    con = {t for _, s, _ in L for t in s}
    casos = {
        "forma completa": C,
        "solo el cuerpo": {c: [[None if s is None else s[0] for s in r] for r in rs] for c, rs in C.items()},
        "signos confundibles juntos": {c: [[None if s is None else (GRUESO.get(s[0], s[0]), s[1] != "0") for s in r] for r in rs] for c, rs in C.items()},
        "sin renglones con secuencias largas repetidas": {c: [r for i, r in enumerate(rs, 1) if (c, i) not in con] for c, rs in C.items()},
    }
    filas = []
    for k, v in casos.items():
        (zf, pf), (zr, pr) = pi.medir({c: r for c, r in v.items() if r}, rng)
        filas.append([k, sum(map(len, v.values())), round(zf, 1), round(pf, 4), round(zr, 1), round(pr, 4)])
    guardar(pi.RES / "prueba_caras_iguales_causas.csv", ["cuenta", "renglones", "z_frecuencias", "p", "z_repeticiones", "p_repeticiones"], filas)
    # Renglones seguidos frente a separados, dentro de cada cara: signos que comparten
    def parecido(a, b):
        x, y = Counter(s for s in a if s), Counter(s for s in b if s)
        return 2 * sum((x & y).values()) / max(1, sum(x.values()) + sum(y.values()))
    def cerca(caras):
        return float(np.mean([parecido(a, b) for rs in caras.values() for a, b in zip(rs, rs[1:])]))
    real = cerca(C)
    nulo = np.array([cerca({c: [rs[i] for i in rng.permutation(len(rs))] for c, rs in C.items()}) for _ in range(1000)])
    entre = float(np.mean([parecido(a, b) for i, c in enumerate(C) for d in list(C)[i + 1:] for a in C[c] for b in C[d]]))
    f2 = [["renglones seguidos", round(real, 3), ""], ["renglones de la misma cara, en cualquier orden", round(float(nulo.mean()), 3), round(float((1 + (nulo >= real).sum()) / 1001), 4)], ["renglones de caras distintas", round(entre, 3), ""]]
    guardar(pi.RES / "prueba_caras_iguales_cercania.csv", ["renglones", "signos_en_comun", "p"], f2)
    n = {c: Counter(s for r in rs for s in r if s) for c, rs in C.items()}
    tot = sum(n.values(), Counter())
    N, f3 = sum(tot.values()), []
    for s, k in tot.items():
        for c in C:
            m = sum(n[c].values())
            e = k * m / N
            if e >= 4:
                f3.append([nombre([s]), c, n[c][s], round(e, 1), round((n[c][s] - e) / e ** .5, 1)])
    f3.sort(key=lambda f: (-abs(f[4]), f[0], f[1]))
    guardar(pi.RES / "prueba_caras_iguales_signos.csv", ["signo", "cara", "veces", "esperadas", "desvio"], f3[:40])
    f4 = [[g, g.count(" ") + 1, len(v), "; ".join(f"{c} renglón {i}" for c, i, _ in v)] for g, _, v in L]
    guardar(pi.RES / "prueba_caras_iguales_largas.csv", ["secuencia", "signos", "veces", "donde"], f4)
    for f in filas + f2 + f3[:16] + f4[:25]:
        print(*f, sep=" | ")
    print(len(f4), "secuencias largas;", len(con), "renglones con alguna")


if __name__ == "__main__":
    main()
