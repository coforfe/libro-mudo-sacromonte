"""Prueba 43: ¿acierta la receta en medidas que no se usaron para hacerla ni para ajustarla?

Uso:
  python3 -I analisis/prueba_medidas_nuevas.py . calibrar     # solo textos de los tres modelos
  python3 -I analisis/prueba_medidas_nuevas.py . comprobar

Se rehacen los textos de la prueba 37, elegidos con sus 34 medidas, y se comparan con el libro en otras 12: hasta dónde se alargan los trozos repetidos, sus
vecinos, la distancia a la que vuelven y lo distintas que son las caras. Ni la receta ni los ajustes cambian.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270043
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_memoria as mem  # noqa: E402
import prueba_piezas as piezas  # noqa: E402
import prueba_tres_modelos as tres  # noqa: E402
from transcripcion import guardar  # noqa: E402

pr, RES, BASE, CONTROLES = tres.pr, tres.RES, "prueba_medidas_nuevas", 100
NPZ = ROOT / "datos/derivados/prueba_medidas_nuevas_textos.npz"      # intermedio, fuera de git
VIEJAS = len(tres.MEDIDAS)
NUEVAS = (*piezas.MEDIDAS[3:6], *piezas.MEDIDAS[6:], *(f"vuelven a distancia {t}" for t in mem.TRAMOS), "caras distintas: la mediana", "caras distintas: la que más")


def caras_distintas(F):
    """Diferencia de cada cara con las demás en los signos que usa, por grado de libertad: mediana y máximo."""
    tabla = {s: i for i, s in enumerate(sorted({s for rs in F for r in rs for s in r if s}, key=str))}
    N = np.zeros((len(F), len(tabla)))
    for k, rs in enumerate(F):
        for r in rs:
            for s in r:
                if s:
                    N[k, tabla[s]] += 1
    total, g = N.sum(0), []
    for a in N:
        v = 0.0
        for q in (a, total - a):
            e = total * q.sum() / total.sum()
            v += 2 * (q * np.log(np.where(q > 0, q / e, 1))).sum()
        g.append(v / (len(tabla) - 1))
    return [float(np.median(g)), float(max(g))]


def nuevas(d):
    F = [[[s and s[0] for s in r] for r in rs] for rs in d.values()]
    v = piezas.medir([r for rs in F for r in rs])[0]
    return [*v[3:6], *v[6:], *map(float, mem.curva(F)[0]), *caras_distintas(F)]


def medir(d, rng):
    return [*tres.medir(d, rng), *nuevas(d)]


pr.medir = medir


def rareza(v, Y):
    """Parte de los textos Y tan raros como v en las medidas nuevas; el centro se aprende con una mitad y se compara con la otra."""
    p = []
    for i in (0, 1):
        f, otra = pr.rareza(Y[i::2]), Y[1 - i::2]
        p.append((1 + (f(otra) >= f(v[None])[0]).sum()) / (len(otra) + 1))
    return float(np.mean(p))


def calibrar():
    d = pr.libro()
    v, Y = np.array(tres.medir(d, np.random.default_rng(pr.SEED))), []
    with ProcessPoolExecutor(8) as ex:
        for m in range(3):      # mismos sorteos y semillas que en la prueba 37
            rng = np.random.default_rng([tres.SEED, m])
            P = [tres.sortear(m, rng) for _ in range(tres.BANCO)]
            X = np.array(list(ex.map(tres.hacer, [(d, m, p, 1000000 * (m + 1) + i) for i, p in enumerate(P)], chunksize=20)))[:, :VIEJAS]
            o = np.argsort((np.clip((X - v) / pr.escala(X)[1], -6, 6) ** 2).sum(1))[:pr.ELEGIDOS]
            A = [tres.mover(m, list(P[o[int(rng.integers(pr.ELEGIDOS))]]), rng) for _ in range(tres.NUEVOS)]
            Y.append(np.array(list(ex.map(tres.hacer, [(d, m, p, 1000000 * (m + 1) + 500000 + i) for i, p in enumerate(A)], chunksize=20))))
    Y = np.array(Y)
    if tres.TEXTOS_NPZ.exists():
        print("mismos textos que en la prueba 37:", bool(np.allclose(np.load(tres.TEXTOS_NPZ)["Y"], Y[:, :, :VIEJAS])))
    Y = Y[:, :, VIEJAS:]
    np.savez_compressed(NPZ, Y=Y)
    filas = []
    for m, a in enumerate(tres.MODELOS):
        fila = [a, CONTROLES]
        for h in range(3):
            p = [rareza(Y[m][i], np.delete(Y[h], i, 0) if h == m else Y[h]) for i in range(CONTROLES)]
            fila.append(round(float(np.mean(np.array(p) > .05)), 2))
        filas.append(fila)
        print(*fila, sep=" | ")
    guardar(RES / f"{BASE}_calibracion.csv", ["texto_de", "textos", *(f"cabe entre los de: {a}" for a in tres.MODELOS)], filas)
    pred = {
        "prueba": 43, "semilla": SEED,
        "medida_principal": f"{len(NUEVAS)} medidas que no se usaron para escribir ni para ajustar la receta, a la vez",
        "controles": {f[0]: f[2:] for f in filas},
        "predicciones": {
            "P1": "el libro cabe entre los textos de la receta que repite sin cambiar: al menos el 5 % son tan raros como él",
            "P2": "no cabe entre los de los textos reales con fórmulas",
            "P3": "se sale del 95 % central de la receta en una medida nueva como mucho",
        },
        "que_la_refutaria": "que el libro destaque en las medidas nuevas: la receta solo repetiría lo que ya se sabía",
        "limite_conocido": "entre los textos de la receta caben también 97 de cada 100 textos reales con fórmulas: que quepa el libro dirá poco, y que no quepa, mucho. Las medidas nuevas dependen en parte de las viejas",
        "ya_visto": "los valores del libro en casi todas, en las pruebas 38, 39 y 41; no los de estos modelos ajustados. La receta no ha cambiado desde la prueba 37",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    v, Y, filas, det, fuera = np.array(nuevas(pr.libro())), np.load(NPZ)["Y"], [], [], []
    for m, a in enumerate(tres.MODELOS):
        lo, hi = np.percentile(Y[m], [2.5, 97.5], axis=0)
        f = [n for n, x, l, h in zip(NUEVAS, v, lo, hi) if not l <= x <= h]
        fuera.append(len(f))
        filas.append([a, round(rareza(v, Y[m]), 3), len(f), "; ".join(f)])
        det += [[a, n, round(float(x), 3), round(float(l), 3), round(float(c), 3), round(float(h), 3)] for n, x, l, c, h in zip(NUEVAS, v, lo, np.median(Y[m], 0), hi)]
        print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}.csv", ["modelo", "p_del_conjunto", "medidas_fuera", "cuales"], filas)
    guardar(RES / f"{BASE}_medidas.csv", ["modelo", "medida", "libro", "2.5 %", "mediana", "97.5 %"], det)
    ver = {"P1": filas[0][1] > .05, "P2": filas[2][1] <= .05, "P3": fuera[0] <= 1}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in det:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
