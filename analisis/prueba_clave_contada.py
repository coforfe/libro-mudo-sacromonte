"""Prueba 88: ¿encaja alguna clave sencilla con los signos bien contados?

Uso:
  python3 -I analisis/prueba_clave_contada.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_clave_contada.py . comprobar

Las pruebas 16, 18 y 23 buscaron la clave con todas las formas vistas, y 22 de ellas pueden ser errores (prueba 83). Aquí se cuentan solo los signos que aquella prueba dio por propios (35) o los que además se distinguen
por sus vecinos (29); las demás formas pasan a la propia con la que más se confunden. Se busca en siete caras y se mide en las otras cuatro, con tres repartos distintos. Los controles son textos en cada lengua escritos con
ese mismo número de signos, varios para las letras más usadas, y un 10 % de errores.
"""
import csv
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270088
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import claves_once as co  # noqa: E402
import prueba_clave as pc  # noqa: E402
import prueba_clave_once as once  # noqa: E402
import prueba_mas_errores as mas_err  # noqa: E402
import textos_renglones as tr  # noqa: E402
from inventos import FAMILIAS  # noqa: E402
from secuencias import como_el_trazado, con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, POSITIVOS, ERROR = ROOT / "resultados", "prueba_clave_contada", 4, 0.10
CUENTAS = {"signos propios": 35, "signos que se distinguen": 29}
REPARTOS = (("6b", "7a", "7b", "8b"), ("3b", "5a", "6a", "8a"), ("4a", "4b", "5b", "7a"))
SENTIDOS = ("izquierda a derecha", "derecha a izquierda")


def tabla(cuenta):
    """{forma vista: signo}, según la prueba 83."""
    with (RES / "prueba_cuantos_signos_formas.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    a, primero = {}, {}
    for cu, co_, _, _, p in F:
        primero.setdefault(cu, (cu, co_))
        a[cu, co_] = (cu, co_) if cuenta == "signos propios" or p == "" or float(p) <= .05 else primero[cu]
    conf, n = mas_err.confusiones(), Counter(s for rs in tr.libro() for r in rs for s in r if s)
    for f in sorted(n):
        if f not in a:
            k, p = conf[f]
            o = [(-float(q), -n[g], g) for g, q in zip(k, p) if (g[0], g[1]) in primero.values() or g in a]
            a[f] = a[min(o)[2]] if o else None
    return a


def caras(cuenta):
    t = tabla(cuenta)
    return {c: [[t.get(s) if s else None for s in r] for r in rs] for c, rs in zip(tr.ORDEN, tr.libro())}


def partir(d, mide, reves=False):
    a, b = [r for c in tr.ORDEN if c not in mide for r in d[c]], [r for c in mide for r in d[c]]
    return (pc.reves(a), pc.reves(b)) if reves else (a, b)


def escribir(texto, n, K, rng):
    """Texto con K signos: uno por letra, y los que sobran, para las letras más usadas."""
    j = int(rng.integers(0, len(texto) - n))
    x = texto[j:j + n]
    f = Counter(x)
    cuantos = {c: 1 for c in f}
    for _ in range(K - len(f)):
        cuantos[max(sorted(f, key=str), key=lambda c: f[c] / cuantos[c])] += 1
    v = [(c, int(rng.integers(cuantos[c]))) for c in x]
    t = {c: q for q, c in enumerate(sorted(set(v), key=str))}
    return [t[c] for c in v], {q: c[0] for c, q in t.items()}


def positivo(t):
    d, l, cuenta, i = t
    rng, T = np.random.default_rng([SEED, 1, i]), once.lenguas()[l]
    ctl = list(T[2].values())
    y, inv = escribir(ctl[i % len(ctl)], sum(len(r) for rs in d.values() for r in rs), CUENTAS[cuenta], rng)
    y, k, x, out = con_errores(y, rng, ERROR), 0, {}, []
    for c in tr.ORDEN:
        n = sum(map(len, d[c]))
        x[c] = como_el_trazado(y[k:k + n], d[c])
        k += n
    for q, mide in enumerate(REPARTOS):
        g, igual, clave, tipos, xb = co.medir(*partir(x, mide), T[1], 10 * i + q)
        out.append((g, igual, float(np.mean([T[0][clave[a]] == inv[tipos[a]] for a in xb]))))
    return out


def negativo(t):
    d, l, tipo, i = t
    T = once.lenguas()
    otro = next(iter(T[tipo][2].values())) if tipo in T else None
    return co.negativo(*partir(d, REPARTOS[i % 3]), T[l][1], tipo, otro, ERROR, i, np.random.default_rng([SEED, 2, i]))


def calibrar():
    D, T = {c: caras(c) for c in CUENTAS}, once.lenguas()
    pos = [(D[c], l, c, i) for i, (l, c, _) in enumerate((l, c, q) for l in T for c in CUENTAS for q in range(POSITIVOS))]
    neg = []
    for l in T:
        otras = [q for q in T if q.split()[0].strip(",") != l.split()[0].strip(",")]
        for c in CUENTAS:
            for tipo in [*FAMILIAS, *["orden entre vecinos del libro"] * 3, otras[len(neg) % len(otras)], otras[(len(neg) + 3) % len(otras)]]:
                neg.append((D[c], l, tipo, len(neg)))
    with ProcessPoolExecutor(8) as ex:
        a, b = ex.map(positivo, pos), ex.map(negativo, neg, chunksize=2)
        vp, vn = np.array(list(a)), np.array(list(b))
    filas = []
    for l in T:
        techo = float(vn[[t[1] == l for t in neg]][:, 0].max())
        for c in CUENTAS:
            v = vp[[t[1] == l and t[2] == c for t in pos]]
            bien = ((v[:, :, 0] > techo) & (v[:, :, 1] >= co.IGUALES)).all(1)
            filas.append([l, c, CUENTAS[c], round(techo, 3), len(v), round(float(np.median(v[:, :, 0])), 3), round(float(bien.mean()), 2), round(float(np.median(v[:, :, 2])), 2)])
            print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}_calibracion.csv", ["lengua", "cuenta", "signos", "ventaja máxima sin clave", "textos con clave", "ventaja mediana con clave", "detectados en los tres repartos", "signos bien leídos"], filas)
    pred = {
        "prueba": 88, "semilla": SEED,
        "medida_principal": "ventaja por signo de la mejor clave, buscada en siete caras y medida en otras cuatro, sobre el mejor de dos rivales sin clave",
        "criterio": "una clave encaja si, en los tres repartos de caras, su ventaja supera a la de todos los controles sin clave de esa lengua y tres búsquedas coinciden en el 60 % o más de los signos",
        "detectados_en_controles": {f"{f[0]}, {f[1]}": f[6] for f in filas},
        "predicciones": {
            "P1": f"ninguna de las {len(filas) * 2} combinaciones cumple el criterio",
            "P2": "ninguna supera el umbral en los tres repartos, aunque las búsquedas no coincidan",
            "P3": "en todas, la ventaja mediana de los tres repartos queda por debajo de cero: la clave predice peor que no tener ninguna",
        },
        "que_la_refutaria": "una combinación que cumpla el criterio; aun así habría que comprobarla de otra manera antes de proponer nada",
        "limite_conocido": "solo claves que cambian cada signo por una letra, en las lenguas probadas; no se cuentan los puntos",
        "ya_visto": "las pruebas 16, 18, 19, 23 y 27, con todas las formas vistas; ninguna con esta cuenta",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def uno(t):
    r, l, i = t
    return co.medir(*r, once.lenguas()[l][1], i)[:2]


def comprobar():
    with (RES / f"{BASE}_calibracion.csv").open(encoding="utf-8") as h:
        umbral = {f[0]: float(f[3]) for f in list(csv.reader(h))[1:]}
    D = {c: caras(c) for c in CUENTAS}
    casos = [(c, l, s) for c in CUENTAS for l in umbral for s in SENTIDOS]
    T = [(partir(D[c], mide, s == SENTIDOS[1]), l, 100 + 3 * i + q) for i, (c, l, s) in enumerate(casos) for q, mide in enumerate(REPARTOS)]
    with ProcessPoolExecutor(8) as ex:
        V = np.array(list(ex.map(uno, T))).reshape(len(casos), 3, 2)
    filas = []
    for q, v in zip(casos, V):
        u = umbral[q[1]]
        sup, igual = v[:, 0] > u, v[:, 1] >= co.IGUALES
        filas.append([*q, *(round(float(a), 3) for a in v[:, 0]), u, *(round(float(a), 2) for a in v[:, 1]), int(sup.sum()), "sí" if (sup & igual).all() else "no"])
    guardar(RES / f"{BASE}.csv", ["cuenta", "lengua", "sentido", *(f"ventaja, reparto {q}" for q in (1, 2, 3)), "umbral", *(f"coincidencia, reparto {q}" for q in (1, 2, 3)), "repartos que superan el umbral", "encaja"], filas)
    ver = {"P1": all(f[-1] == "no" for f in filas), "P2": all(f[-2] < 3 for f in filas), "P3": bool((np.median(V[:, :, 0], 1) < 0).all())}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in sorted(filas, key=lambda f: f[6] - float(np.median(f[3:6])))[:8]:
        print(*f, sep=" | ")
    print({c: len({s for rs in D[c].values() for r in rs for s in r if s}) for c in CUENTAS}, "superan en algún reparto:", sum(f[-2] > 0 for f in filas), "mediana máxima:", round(float(np.median(V[:, :, 0], 1).max()), 3), ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
