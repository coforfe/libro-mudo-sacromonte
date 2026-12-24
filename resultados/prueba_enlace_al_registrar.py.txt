"""Prueba 42: ¿sirve la cola P para enlazar con el signo de su derecha?

Uso:
  python3 -I analisis/prueba_enlace.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_enlace.py . comprobar

Si el pie enlaza, saldrá dentro de las palabras y no donde acaban. Dentro de una palabra las parejas de signos son más habituales que entre dos palabras. Se
mide, a cuerpo igual, si los signos con cola P forman con el de su derecha una pareja más habitual que los que no la llevan, y lo mismo con el de su
izquierda. Las parejas se cuentan solo con los cuerpos, sin mirar las colas. Controles: letras árabes, según se unan o no a la siguiente; cola que es parte de
la letra, y cola al azar.
"""
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270042
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_caras_iguales as pi  # noqa: E402
from orden import esqueleto, textos  # noqa: E402
from secuencias import CARAS, cadenas, como_el_trazado, con_errores  # noqa: E402
from transcripcion import NO_UNEN, guardar  # noqa: E402

RES, BASE, VECES, TEXTOS, MINIMO = pi.RES, "prueba_enlace", 4000, 150, 10
CASOS = ("letra que se une a la siguiente", "cola que es parte de la letra", "cola al azar")
_T = {}


def medir(rs, cola, rng):
    """[z, p] a la derecha y a la izquierda. rs: renglones de (cuerpo, cola). Un lado sin signo no cuenta."""
    par, uno, dos = Counter(), Counter(), Counter()
    for r in rs:
        for a, b in zip(r, r[1:]):
            if a and b:
                par[a[0], b[0]] += 1
                uno[a[0]] += 1
                dos[b[0]] += 1
    n = sum(par.values())

    def habitual(a, b):
        return np.log((par[a, b] + 0.5) * n / (uno[a] * dos[b] + 0.5 * n / 20))
    cuantos = Counter((s[0], s[1] == cola) for r in rs for s in r if s)
    valen = {c for c, _ in cuantos if min(cuantos[c, True], cuantos[c, False]) >= MINIMO}
    out = []
    for lado in (1, -1):
        f = [(r[i][0], r[i][1] == cola, habitual(r[i][0], r[i + 1][0]) if lado == 1 else habitual(r[i - 1][0], r[i][0]))
             for r in rs for i in range(len(r)) if r[i] and r[i][0] in valen and 0 <= i + lado < len(r) and r[i + lado]]
        real, media, var, nulo = 0.0, 0.0, 0.0, np.zeros(VECES)
        for c in sorted(valen):
            y, v = np.array([q[1] for q in f if q[0] == c]), np.array([q[2] for q in f if q[0] == c])
            if not len(y):
                continue
            v = v - v.mean()
            real += v[y].sum()
            nulo += (v * (np.argsort(np.argsort(rng.random((VECES, len(v))), axis=1), axis=1) < y.sum())).sum(1)
        out.append((float((real - nulo.mean()) / (nulo.std() + 1e-9)), float((1 + (nulo >= real - 1e-12).sum()) / (VECES + 1))))
    return out


def control(t):
    rs, caso, i = t
    rng, n = np.random.default_rng([SEED, caso, i]), sum(map(len, rs))
    if not _T:
        _T.update(textos(ROOT))
    if caso == 0:
        s = _T["árabe, formas según posición"]
        j = int(rng.integers(0, len(s) - n))
        v = [(esqueleto(f)[0], "P" if f[1] in "im" else "0") for f in s[j:j + n]]
    else:
        s = _T[("árabe, letras", "castellano, letras")[i % 2]]
        j = int(rng.integers(0, len(s) - n))
        x = s[j:j + n]
        letras = [str(c) for c in rng.permutation(sorted(set(x)))]
        a = {c: (q // 2, "P" if q % 2 else "0") for q, c in enumerate(letras)}      # dos letras por cuerpo, una con cola
        v = [a[c] for c in x]
        if caso == 2:
            for b in sorted({c[0] for c in v}):
                w = [q for q, c in enumerate(v) if c[0] == b]
                for q, d in zip(w, [v[u][1] for u in rng.permutation(w)]):
                    v[q] = (b, d)
    y = np.empty(n, dtype=object)
    y[:] = v
    return medir(como_el_trazado(list(con_errores(y, rng, 0.10)), rs), "P", rng)


def renglones():
    return [[s and tuple(s.split(".")) if isinstance(s, str) else s for s in r] for q in cadenas(RES, tuple(CARAS)).values() for r in q]


def calibrar():
    rs = renglones()
    with ProcessPoolExecutor(8) as ex:
        V = np.array(list(ex.map(control, [(rs, c, i) for c in range(3) for i in range(TEXTOS)], chunksize=10))).reshape(3, TEXTOS, 2, 2)
    filas = [[CASOS[c], lado, TEXTOS, *(round(float(q), 2) for q in np.percentile(V[c, :, k, 0], [5, 50, 95])), round(float((V[c, :, k, 1] <= .05).mean()), 2)]
             for c in range(3) for k, lado in enumerate(("derecha", "izquierda"))]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "lado", "textos", "z_5", "z_mediana", "z_95", "parejas_mas_habituales"], filas)
    for f in filas:
        print(*f, sep=" | ")
    print("solo a la derecha:", [round(float(((V[c, :, 0, 1] <= .05) & (V[c, :, 1, 1] > .05)).mean()), 2) for c in range(3)])
    cu = Counter(s[0] for r in rs for s in r if s and s[1] == "P")
    print("cuerpos con cola P:", cu.most_common(6))
    pred = {
        "prueba": 42, "semilla": SEED,
        "medida_principal": "a cuerpo igual, lo habitual que es la pareja que forman los signos con cola P y el de su derecha, frente a barajar las colas dentro de cada cuerpo",
        "predicciones": {
            "P1": "los signos con cola P forman parejas más habituales con el de su derecha: p de 0.05 o menos",
            "P2": "con el de su izquierda no: p de más de 0.05",
            "P3": "la z de la derecha llega al 5 % más bajo de las letras árabes que se unen",
        },
        "que_la_refutaria": "que con cola P la pareja de la derecha no sea más habitual",
        "limite_conocido": "una cola que sea parte de la letra también puede dar parejas más habituales, por azar, en uno de los dos lados",
        "ya_visto": "la prueba 20: la cola depende de los dos vecinos; las pruebas 34 y 40: P falta al final del renglón, y tras ella el hueco es algo menor. No esta medida",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    import csv
    rs, filas = renglones(), []
    for k, cola in enumerate("PIDS0"):
        filas += [[cola, lado, round(z, 2), round(p, 4)] for lado, (z, p) in zip(("derecha", "izquierda"), medir(rs, cola, np.random.default_rng([SEED, 9, k])))]
    # Ante qué signos sale y falta la cola P, en el cuerpo que más la lleva
    cu = Counter(s[0] for r in rs for s in r if s and s[1] == "P").most_common(1)[0][0]
    sig = {}
    for r in rs:
        for i, s in enumerate(r):
            if s and s[0] == cu:
                q = "final del renglón" if i == len(r) - 1 else r[i + 1][0] if r[i + 1] else None
                if q:
                    sig.setdefault(q, []).append(s[1] == "P")
    total = np.mean([y for v in sig.values() for y in v])
    det = sorted(([cu, q, len(v), sum(v), round(float(total * len(v)), 1)] for q, v in sig.items() if len(v) >= 8), key=lambda f: -f[3] / f[2])
    guardar(RES / f"{BASE}.csv", ["cola", "lado", "z", "p"], filas)
    guardar(RES / f"{BASE}_siguiente.csv", ["cuerpo", "signo_a_su_derecha", "veces", "con_cola_P", "esperadas"], det)
    with (RES / f"{BASE}_calibracion.csv").open(encoding="utf-8") as h:
        bajo = float(next(csv.DictReader(h))["z_5"])
    ver = {"P1": filas[0][3] <= .05, "P2": filas[1][3] > .05, "P3": filas[0][2] >= bajo}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas + det:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
