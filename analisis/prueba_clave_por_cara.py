"""Prueba 27: ¿encaja una clave distinta en cada cara?

Uso:
  python3 -I analisis/prueba_clave_por_cara.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_clave_por_cara.py . comprobar

En cada cara se busca la clave con dos de cada tres renglones y se mide en el tercero, tres veces. Se suma la ventaja sobre el mejor de dos rivales sin
clave en las once caras. También se mira si encaja en una cara suelta. Los controles negativos cambian de una cara a otra, como el libro.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270027
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import claves_once as co  # noqa: E402
import prueba_clave as pc  # noqa: E402
import prueba_clave_once as po  # noqa: E402
from claves import buscar, nota  # noqa: E402
from inventos import FAMILIAS  # noqa: E402
from orden import codificar  # noqa: E402
from secuencias import como_el_trazado, con_errores, markov  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, CARAS = ROOT / "resultados", "prueba_clave_por_cara", co.BUSCA + co.MIDE
CUENTAS, NEGATIVOS, POR_TIPO, POSITIVOS = po.CUENTAS, ("orden de cada cara", "otra lengua en cada cara", "inventos"), 6, 6
VUELTAS, INTENTOS, ERROR, DESVIOS = 30000, 3, 0.10, 3.5


def libro(cuenta):
    return {c: pc.renglones((c,), cuenta) for c in CARAS}


def una_cara(rs, tablas, i):
    """Ventaja sobre el mejor rival en los renglones reservados, y número de signos reservados."""
    g, n = 0.0, 0
    for f in range(3):
        a, b = [r for q, r in enumerate(rs) if q % 3 != f], [r for q, r in enumerate(rs) if q % 3 == f]
        t = {s: q for q, s in enumerate(sorted({s for r in a for s in r if s is not None}, key=str))}
        (xa, ia), (xb, ib) = pc.numeros(a, t), pc.numeros(b, t)
        if not len(xb):
            continue
        v = np.bincount(xa).astype(float)
        clave = buscar(xa, ia, v, *tablas, VUELTAS, INTENTOS, 100 * i + f)[1]
        frec = float(np.log((v + 0.5) / (v.sum() + 0.5 * len(v)))[xb].sum())
        g += nota(xb, ib, clave, v, *tablas) - max(frec, pc.sin_clave(xa, ia, xb, ib, v))
        n += len(xb)
    return g, n


def medir(caras_rs, tablas, i):
    """[ventaja por signo en las once caras, y en cada una]."""
    v = np.array([una_cara(rs, tablas, 20 * i + q) for q, rs in enumerate(caras_rs.values())])
    return [float(v[:, 0].sum() / v[:, 1].sum()), *(float(a / max(1, b)) for a, b in v)]


def trozo(s, n, rng):
    j = int(rng.integers(0, len(s) - n))
    return s[j:j + n]


def control(t):
    d, l, tipo, por_letra, i = t
    rng, T, out = np.random.default_rng([SEED, i]), po.lenguas(), {}
    otras = [q for q in T if q.split()[0].strip(",") != l.split()[0].strip(",")]
    propio = list(T[l][2].values())[i % len(T[l][2])]
    for q, (c, rs) in enumerate(d.items()):
        n = sum(map(len, rs))
        if tipo == "clave":
            s = [f"{a}{int(rng.integers(por_letra))}" for a in trozo(propio, n, rng)]
        elif tipo == NEGATIVOS[0]:
            s = [str(a) for a in markov(rs if i % 2 else pc.reves(rs), n, rng)]
        elif tipo == NEGATIVOS[1]:
            s = trozo(next(iter(T[otras[int(rng.integers(len(otras)))]][2].values())), n, rng)
        else:
            x, _ = codificar([a for r in rs for a in r if a is not None])
            s = [str(a) for a in FAMILIAS[list(FAMILIAS)[int(rng.integers(len(FAMILIAS)))]](np.bincount(x) / len(x), n, rng)]
        out[c] = como_el_trazado(con_errores(codificar(list(s))[0], rng, ERROR), rs)
    return medir(out, T[l][1], i)


def umbrales(v, tipos):
    """Por columna: la peor media de los tres tipos de negativo más DESVIOS veces la desviación dentro de cada tipo."""
    m = np.array([v[tipos == a].mean(0) for a in NEGATIVOS])
    s = np.sqrt(np.mean([v[tipos == a].var(0, ddof=1) for a in NEGATIVOS], axis=0))
    return m.max(0) + DESVIOS * s


def calibrar():
    D, T = {c: libro(c) for c in CUENTAS}, po.lenguas()
    neg = [(c, l, a, 1, i) for c in CUENTAS for l in T for a in NEGATIVOS for i in range(POR_TIPO)]
    pos = [("forma", l, "clave", k, i) for l in T for k in (1, 2) for i in range(POSITIVOS)]
    t = [(D[c], l, a, k, 1000 + q) for q, (c, l, a, k, i) in enumerate(neg + pos)]
    with ProcessPoolExecutor(8) as ex:
        v = np.array(list(ex.map(control, t, chunksize=2)))
    vn, vp, filas, U = v[:len(neg)], v[len(neg):], [], []
    for c in CUENTAS:
        for l in T:
            m = np.array([q[0] == c and q[1] == l for q in neg])
            u, f = umbrales(vn[m], np.array([q[2] for q in neg])[m]), [c, l, int(m.sum()), round(float(np.median(vn[m][:, 0])), 3)]
            U.append([c, l, *(round(float(a), 4) for a in u)])
            for k in (1, 2):
                w = vp[[c == "forma" and q[1] == l and q[3] == k for q in pos]]
                f += [round(float(np.median(w[:, 0])), 3), round(float((w[:, 0] > u[0]).mean()), 2), round(float((w[:, 1:] > u[1:]).mean()), 2)] if len(w) else ["", "", ""]
            f.insert(4, round(float(u[0]), 3))
            filas.append(f)
            print(*f, sep=" | ")
    guardar(RES / f"{BASE}_calibracion.csv", ["cuenta", "lengua", "negativos", "ventaja_mediana_negativos", "umbral",
            *(f"{a}, {k}" for k in ("un signo por letra", "dos signos por letra") for a in ("ventaja_mediana", "detectados", "caras_sueltas_detectadas"))], filas)
    guardar(RES / f"{BASE}_umbrales.csv", ["cuenta", "lengua", "once caras", *CARAS], U)
    pred = {
        "prueba": 27, "semilla": SEED,
        "medida_principal": "ventaja por signo, en renglones no usados de la misma cara, de la mejor clave de cada cara sobre el mejor de dos rivales sin clave",
        "criterio": f"encaja si supera la peor media de los tres tipos de control negativo más {DESVIOS} desviaciones; igual para cada cara suelta",
        "predicciones": {
            "P1": "ninguna de las 66 combinaciones (11 lenguas o maneras de escribirlas, 2 sentidos, 3 maneras de contar) encaja en el conjunto de las once caras",
            "P2": "ninguna cara suelta encaja con la misma lengua y el mismo sentido en dos maneras de contar",
        },
        "que_la_refutaria": "una combinación que cumpla el criterio; habría que repetirla con otros repartos de renglones antes de proponer nada",
        "limite_conocido": "cada cara tiene poco texto: los renglones usados y los reservados son vecinos, y una clave que cambie dentro de la cara no se vería",
        "ya_visto": "las pruebas 16, 18, 19 y 23, con una sola clave para todas las caras; ninguna búsqueda cara a cara",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def uno(t):
    d, l, i = t
    return medir(d, po.lenguas()[l][1], i)


def comprobar():
    with (RES / f"{BASE}_umbrales.csv").open(encoding="utf-8") as h:
        U = {(f["cuenta"], f["lengua"]): np.array([float(f[k]) for k in ("once caras", *CARAS)]) for f in csv.DictReader(h)}
    D = {c: libro(c) for c in CUENTAS}
    casos = [(c, l, s) for c, l in U for s in ("izquierda a derecha", "derecha a izquierda")]
    t = [({k: pc.reves(r) if s.startswith("derecha") else r for k, r in D[c].items()}, l, i) for i, (c, l, s) in enumerate(casos)]
    with ProcessPoolExecutor(8) as ex:
        V = np.array(list(ex.map(uno, t)))
    filas, sueltas = [], []
    for (c, l, s), v in zip(casos, V):
        u = U[c, l]
        filas.append([c, l, s, round(float(v[0]), 3), round(float(u[0]), 3), "sí" if v[0] > u[0] else "no", int((v[1:] > u[1:]).sum())])
        sueltas += [[k, c, l, s, round(float(a), 3), round(float(b), 3)] for k, a, b in zip(CARAS, v[1:], u[1:]) if a > b]
    guardar(RES / f"{BASE}.csv", ["cuenta", "lengua", "sentido", "ventaja_sobre_el_mejor_rival", "umbral", "encaja", "caras_sueltas_que_pasan"], filas)
    guardar(RES / f"{BASE}_sueltas.csv", ["cara", "cuenta", "lengua", "sentido", "ventaja", "umbral"], sueltas)
    veces = {}
    for k, c, l, s, *_ in sueltas:
        veces.setdefault((k, l, s), set()).add(c)
    dos = sorted(k for k, v in veces.items() if len(v) > 1)
    mejor = max(filas, key=lambda f: f[3] - f[4])
    ver = {"combinaciones": len(filas), "encajan": sum(f[5] == "sí" for f in filas), "mejor": mejor[:5], "caras_sueltas_que_pasan": len(sueltas), "caras_sueltas_miradas": len(filas) * len(CARAS),
           "sueltas_en_dos_cuentas": dos, "P1": all(f[5] == "no" for f in filas), "P2": not dos}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in sorted(filas, key=lambda f: f[4] - f[3])[:10]:
        print(*f, sep=" | ")
    for f in sueltas:
        print("suelta", *f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
