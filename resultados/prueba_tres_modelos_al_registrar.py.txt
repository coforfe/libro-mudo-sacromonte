"""Prueba 37: ¿a cuál se parece más el libro: a una receta que repite sin cambiar, a otra que cambia lo que repite, o a un texto real con fórmulas?

Uso:
  python3 -I analisis/prueba_tres_modelos.py . calibrar     # solo textos de los tres modelos
  python3 -I analisis/prueba_tres_modelos.py . comprobar

Junta las 25 medidas de la prueba 29 y los nueve recuentos de repeticiones de la 33. Cada modelo se ajusta al libro igual: 1.600 ajustes, los 40 más parecidos y 400
textos nuevos. Una regla aprende a distinguir los tres modelos con esos textos y después se aplica al libro. Además se mira si el libro cabe entre los de cada uno.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270037
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_casi_repeticiones as casi  # noqa: E402
import prueba_reales_ajustados as pra  # noqa: E402
import receta  # noqa: E402
from transcripcion import guardar  # noqa: E402

pr = pra.pr
RES, BASE, BANCO, NUEVOS = ROOT / "resultados", "prueba_tres_modelos", 1600, 400
TEXTOS_NPZ = ROOT / "datos/derivados/prueba_tres_modelos_textos.npz"      # intermedio, fuera de git
MODELOS = ("receta que repite sin cambiar", "receta que cambia lo que repite", "texto real con fórmulas")
MEDIDAS = (*pr.MEDIDAS, *casi.CUENTAS)
_medir = pr.medir


def medir(d, rng):
    F = [[s and s[0] for s in r] for rs in d.values() for r in rs]
    return [*_medir(d, rng), *(float(x) for x in np.log(np.array(casi.contar(F)) + 1))]


pr.medir = medir      # la usan los tres modelos


def sortear(m, rng):
    if m == 2:
        return pra.sortear(rng, pra.VERSIONES[1])
    return con_cambio(m, receta.sortear(rng), rng.uniform(0.4, 0.95))


def con_cambio(m, par, c=None):
    i = receta.NOMBRES.index("cambio")
    par[i] = 0.0 if m == 0 else c if c is not None else max(par[i], 0.4)
    return par


def mover(m, par, rng):
    return pra.mover(par, rng, pra.VERSIONES[1]) if m == 2 else con_cambio(m, receta.mover(par, rng))


def hacer(t):
    d, m, par, i = t
    return pra.texto((d, par, i)) if m == 2 else pr.con_receta((d, par, i))


def regla(Y):
    """Regla lineal entre los tres modelos: probabilidad de cada uno."""
    X = np.vstack(Y)
    m, s = pr.escala(X)
    W = [np.clip((y - m) / s, -6, 6) for y in Y]
    C = np.mean([np.cov(w.T) for w in W], axis=0)
    inv, c = np.linalg.inv(0.9 * C + 0.1 * np.diag(np.diag(C))), np.array([w.mean(0) for w in W])

    def f(V):
        z = np.clip((np.atleast_2d(V) - m) / s, -8, 8)
        g = z @ inv @ c.T - np.einsum("ij,jk,ik->i", c, inv, c) / 2
        g -= g.max(1, keepdims=True)
        return np.exp(g) / np.exp(g).sum(1, keepdims=True)
    return f


def calibrar():
    d = pr.libro()
    v, Y = np.array(medir(d, np.random.default_rng(pr.SEED))), []
    with ProcessPoolExecutor(8) as ex:
        for m in range(3):
            rng = np.random.default_rng([SEED, m])
            P = [sortear(m, rng) for _ in range(BANCO)]
            X = np.array(list(ex.map(hacer, [(d, m, p, 1000000 * (m + 1) + i) for i, p in enumerate(P)], chunksize=20)))
            o = np.argsort((np.clip((X - v) / pr.escala(X)[1], -6, 6) ** 2).sum(1))[:pr.ELEGIDOS]
            A = [mover(m, list(P[o[int(rng.integers(pr.ELEGIDOS))]]), rng) for _ in range(NUEVOS)]
            Y.append(np.array(list(ex.map(hacer, [(d, m, p, 1000000 * (m + 1) + 500000 + i) for i, p in enumerate(A)], chunksize=20))))
    np.savez_compressed(TEXTOS_NPZ, Y=np.array(Y))
    filas, k = [], np.arange(NUEVOS) % 5
    T = np.zeros((3, 3))
    for q in range(5):
        f = regla([y[k != q] for y in Y])
        for m in range(3):
            T[m] += np.bincount(f(Y[m][k == q]).argmax(1), minlength=3)
    for m, a in enumerate(MODELOS):
        filas.append([a, NUEVOS, *(round(float(x / NUEVOS), 3) for x in T[m])])
        print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}_calibracion.csv", ["texto_de", "textos", *(f"asignado a: {a}" for a in MODELOS)], filas)
    pred = {
        "prueba": 37, "semilla": SEED,
        "medida_principal": f"modelo al que la regla asigna el libro, con {len(MEDIDAS)} medidas",
        "acierto_en_controles": {a: f[2 + m] for m, (a, f) in enumerate(zip(MODELOS, filas))},
        "predicciones": {
            "P1": "la regla asigna el libro a la receta que repite sin cambiar",
            "P2": "el libro cabe entre los textos de esa receta: al menos el 5 % son tan raros como él",
            "P3": "y no cabe entre los de los otros dos modelos",
        },
        "que_la_refutaria": "que el libro quede con los textos reales con fórmulas",
        "limite_conocido": "la regla obliga a elegir uno de los tres modelos, aunque ninguno sea bueno; por eso se mira además si cabe",
        "ya_visto": "todas las medidas del libro, en las pruebas 29, 32 y 33; no esta comparación",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    v, Y = np.array(medir(pr.libro(), np.random.default_rng(pr.SEED))), np.load(TEXTOS_NPZ)["Y"]
    voto, filas, detalle = regla(list(Y))(v)[0], [], []
    for m, a in enumerate(MODELOS):
        lo, hi = np.percentile(Y[m], [2.5, 97.5], axis=0)
        fuera = [n for n, x, l, h in zip(MEDIDAS, v, lo, hi) if not l <= x <= h]
        filas.append([a, round(float(voto[m]), 3), round(pr.juzgar(v, Y[m])[0], 3), len(fuera), "; ".join(fuera)])
        detalle += [[a, n, round(float(x), 3), round(float(l), 3), round(float(c), 3), round(float(h), 3)] for n, x, l, c, h in zip(MEDIDAS, v, lo, np.median(Y[m], 0), hi)]
        print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}.csv", ["modelo", "voto", "p_del_conjunto", "medidas_fuera", "cuales"], filas)
    guardar(RES / f"{BASE}_medidas.csv", ["modelo", "medida", "libro", "2.5 %", "mediana", "97.5 %"], detalle)
    ver = {"P1": int(voto.argmax()) == 0, "P2": filas[0][2] > .05, "P3": max(filas[1][2], filas[2][2]) <= .05}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
