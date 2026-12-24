"""Prueba 58: ¿se leen peor los bordes de los renglones?

Uso:
  python3 -I analisis/prueba_lectura_borde.py . calibrar     # bordes estropeados a propósito y renglones dibujados de la prueba 22
  python3 -I analisis/prueba_lectura_borde.py . comprobar

El borde derecho tiene signos preferidos (prueba 50). Podría venir de que allí se lea peor y los errores vayan siempre a los mismos signos. Se mira si las dos lecturas
coinciden menos, o dudan más, en los dos primeros y en los dos últimos signos de cada renglón que en el resto, frente a barajar el sitio dentro del renglón. Y si, quitando
los signos dudosos, el borde derecho sigue marcado.
"""
import json
import sys
from pathlib import Path

import numpy as np

SEED = 20270058
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_extremos as ext  # noqa: E402
from secuencias import CARAS, NUEVOS  # noqa: E402
from transcripcion import CUERPOS, guardar, leer, pares_por_renglon  # noqa: E402

RES, BASE, VECES, ENSAYOS, ANCHO = ROOT / "resultados", "prueba_lectura_borde", 5000, 400, 2
LADOS = ("izquierda", "derecha")
MEDIDAS = ("no coinciden", "alguna duda")


def forma(s):
    return s["cuerpo"], s["cola"]


def lecturas(c):
    return pares_por_renglon(*(leer(RES / f"{CARAS[c]}_{c}_pasada{p}.csv", c, CUERPOS + NUEVOS) for p in (1, 2)))


def renglones():
    """Por renglón, matriz (signos, 2): 1 si las lecturas no coinciden en la forma, 1 si alguna duda."""
    return [np.array([[not (x and y and forma(x) == forma(y)), any(q and q["duda"] for q in (x, y))] for x, y in ps], float) for c in CARAS for ps in lecturas(c).values()]


def medir(rs, rng, veces=VECES):
    """[lado][medida]: (parte en el borde, parte en el resto, p de una cola: más en el borde)."""
    rs = [r for r in rs if len(r) >= 4 * ANCHO]
    out = []
    for lado in (slice(0, ANCHO), slice(-ANCHO, None)):
        fila = []
        for q in range(rs[0].shape[1]):
            v = [r[:, q] for r in rs]
            b = sum(x[lado].sum() for x in v)
            nulo = sum(rng.hypergeometric(int(x.sum()), int(len(x) - x.sum()), ANCHO, veces) for x in v)
            n, k = ANCHO * len(v), sum(map(len, v))
            fila.append((float(b / n), float((sum(x.sum() for x in v) - b) / (k - n)), float((1 + (nulo >= b).sum()) / (veces + 1))))
        out.append(fila)
    return out


def dibujados():
    """En los nueve renglones de la prueba 22, si cada lectura falla o no, por signo de la solución."""
    import prueba_lectores as pl
    sol = leer(RES / "prueba_lectores_solucion.csv", "z1")
    out = []
    for p in (1, 2):
        lec = leer(RES / f"prueba_lectores_z1_pasada{p}.csv", "z1", pl.TODOS)
        out += [np.array([[not (i is not None and forma(lec[r][i]) == forma(sol[r][j]))] for i, j in pl.emparejar(lec.get(r, []), sol[r]) if j is not None], float) for r in sorted(sol)]
    return out


def calibrar():
    rng, rs, filas = np.random.default_rng(SEED), renglones(), []
    for extra in (0, 0.05, 0.10, 0.15):
        P = []
        for _ in range(ENSAYOS):
            w = []
            for r in rs:
                x = r[rng.permutation(len(r))]
                x[-ANCHO:, 0] = np.maximum(x[-ANCHO:, 0], rng.random(ANCHO) < extra)
                w.append(x)
            P.append(medir(w, rng, 500)[1][0][2] <= .05)
        filas.append([f"un {round(100 * extra)} % más de signos sin coincidir en el borde derecho", ENSAYOS, round(float(np.mean(P)), 2)])
        print(*filas[-1], sep=" | ")
    for l, (f,) in zip(LADOS, medir(dibujados(), rng)):
        filas.append([f"renglones dibujados, {l}: fallos en el borde {f[0]:.2f}, en el resto {f[1]:.2f}", 18, round(f[2], 3)])
        print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "casos", "se detecta (o p)"], filas)
    pred = {
        "prueba": 58, "semilla": SEED,
        "medida_principal": "parte de los signos en que no coinciden las dos lecturas, en los dos últimos de cada lado frente al resto del renglón",
        "controles": {f[0]: f[2] for f in filas},
        "predicciones": {
            "P1": "en el borde derecho las lecturas coinciden menos que en el resto: p de 0.05 o menos",
            "P2": "en el izquierdo no: p de más de 0.05",
            "P3": "sin los signos con alguna duda, el borde derecho sigue teniendo signos preferidos: p de 0.05 o menos con la medida de la prueba 50",
        },
        "que_la_refutaria": "que las lecturas coincidan igual en los bordes que en el centro: el borde marcado no vendría de leer peor",
        "limite_conocido": "los dos lectores pueden fallar juntos (prueba 22), y eso no se ve aquí",
        "ya_visto": "en la prueba 54, que cinco de los siete signos ilegibles caen en el borde derecho",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    v = medir(renglones(), np.random.default_rng(SEED))
    filas = [[l, m, *(round(x, 4) for x in v[i][j])] for i, l in enumerate(LADOS) for j, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}.csv", ["borde", "medida", "en los dos signos del borde", "en el resto", "p"], filas)
    seguro = [[forma(x) if x and y and forma(x) == forma(y) and not (x["duda"] or y["duda"]) and x["cuerpo"] not in (*NUEVOS, "XX", "OT") else None for x, y in ps] for c in CARAS for ps in lecturas(c).values()]
    todos = [[forma(x) if x and y and forma(x) == forma(y) and x["cuerpo"] not in (*NUEVOS, "XX", "OT") else None for x, y in ps] for c in CARAS for ps in lecturas(c).values()]
    marca = []
    for n, rs in (("coinciden en la forma", todos), ("coinciden y nadie duda", seguro)):
        m = ext.medir(rs, np.random.default_rng(ext.SEED))
        marca += [[n, sum(s is not None for r in rs for s in r), l, round(m[q][0], 2), round(m[q][1], 4)] for l, q in zip(LADOS, (0, 2))]
    guardar(RES / f"{BASE}_marca.csv", ["signos", "cuantos", "borde", "z", "p"], marca)
    ver = {"P1": v[1][0][2] <= .05, "P2": v[0][0][2] > .05, "P3": marca[3][4] <= .05}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas + marca:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
