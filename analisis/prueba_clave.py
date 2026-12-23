"""Prueba 16: ¿encaja una clave sencilla, que lleve cada signo a una letra, en árabe, castellano o latín?

Uso:
  python3 -I analisis/prueba_clave.py . calibrar     # sin mirar 6a ni 6b
  python3 -I analisis/prueba_clave.py . comprobar

Busca la mejor clave en 3b, 8a, 4a y 5a y la mide en 4b, 5b, 6a y 6b, que no han servido para buscarla. La nota es lo que gana la clave por
signo, en logaritmos, frente al mejor de dos rivales sin clave, aprendidos en las mismas cuatro caras: la frecuencia de cada signo y las
costumbres con los dos signos anteriores. Si hay clave, saber la lengua ayuda más que esas pocas caras; si no la hay, gana algún rival. Prueba cuatro lenguas (árabe con y sin puntos, castellano y latín),
los dos sentidos y tres maneras de contar signos. Permite varios signos por letra, pero no varias letras por signo. No escribe lecturas.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270016
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from claves import aprender, buscar, nota, textos_clave  # noqa: E402
from inventos import FAMILIAS  # noqa: E402
from orden import codificar, consenso  # noqa: E402
from secuencias import CARAS, NUEVOS, como_el_trazado, con_errores, markov  # noqa: E402
from transcripcion import CUERPOS, FORMA, formas_arabes, guardar, leer  # noqa: E402

RES = ROOT / "resultados"
CARAS = {**CARAS, "6a": "prueba_caras_6a_6b", "6b": "prueba_caras_6a_6b"}
BUSCA, MIDE = ("3b", "8a", "4a", "5a"), ("4b", "5b", "6a", "6b")
CUENTAS = {"cuerpo": "cuerpo", "forma": FORMA, "forma y puntos": "todo (forma y puntos)"}
LENGUAS = ("castellano", "árabe sin puntos", "árabe", "latín")
VUELTAS, INTENTOS, PROCESOS = 40000, 6, 8
POSITIVOS, NEG_FAMILIA, NEG_VECINOS, NEG_LENGUA = 20, 8, 20, 8
_T = {}


def lenguas():
    """Tablas de cada lengua y textos de control; se calculan una vez por proceso."""
    if not _T:
        for l, (letras, ctl) in textos_clave(ROOT).items():
            alf = sorted(set(letras))
            _T[l] = (alf, aprender(letras, alf), ctl)
    return _T


def renglones(caras, cuenta):
    out = []
    for c in caras:
        a, b = (leer(RES / f"{CARAS[c]}_{c}_pasada{p}.csv", c, CUERPOS + NUEVOS) for p in (1, 2))
        malos = consenso(a, b, "cuerpo")
        for r, m in zip(consenso(a, b, CUENTAS[cuenta]), malos):
            out.append([None if s is None or q in NUEVOS else s for s, q in zip(r, m)])
    return out


def numeros(rs, tabla):
    x, ini = [], []
    for r in rs:
        k = 0
        for s in r:
            if s is None or s not in tabla:
                k = 0
                continue
            x.append(tabla[s])
            ini.append(min(k, 2))
            k += 1
    return np.array(x), np.array(ini)


def sin_clave(xa, ia, xb, ib, veces):
    """Logaritmo de la probabilidad de xb con las costumbres aprendidas en xa: uno, dos o tres signos seguidos, suavizadas."""
    k = len(veces)
    uno, dos, tres = (veces + 0.5) / (veces.sum() + 0.5 * k), np.zeros((k, k)), np.zeros((k, k, k))
    q = np.where(ia >= 1)[0]
    np.add.at(dos, (xa[q - 1], xa[q]), 1)
    q = np.where(ia >= 2)[0]
    np.add.at(tres, (xa[q - 2], xa[q - 1], xa[q]), 1)
    p2 = (dos + 10 * uno) / (dos.sum(1, keepdims=True) + 10)
    p3 = (tres + 5 * p2[None]) / (tres.sum(2, keepdims=True) + 5)
    t = 0.0
    for i in range(len(xb)):
        t += np.log(uno[xb[i]] if ib[i] == 0 else p2[xb[i - 1], xb[i]] if ib[i] == 1 else p3[xb[i - 2], xb[i - 1], xb[i]])
    return float(t)


def ajustar(r1, r2, l, semilla):
    """En lo reservado: ventaja por signo de la clave sobre el mejor rival, y sobre las frecuencias solas. Además, clave y signos."""
    _, tablas, _ = lenguas()[l]
    tipos = sorted({s for r in r1 for s in r if s is not None}, key=str)
    t = {s: i for i, s in enumerate(tipos)}
    (xa, ia), (xb, ib) = numeros(r1, t), numeros(r2, t)
    veces = np.bincount(xa).astype(float)
    solo = np.log((veces + 0.5) / (veces.sum() + 0.5 * len(veces)))
    _, clave = buscar(xa, ia, veces, *tablas, VUELTAS, INTENTOS, semilla)
    con = nota(xb, ib, clave, veces, *tablas)
    frec = float(solo[xb].sum())
    return [(con - max(frec, sin_clave(xa, ia, xb, ib, veces))) / len(xb), (con - frec) / len(xb)], clave, tipos, xb


def reves(rs):
    return [r[::-1] for r in rs]


def positivo(t):
    r1, r2, l, texto, modo, i = t
    rng, s = np.random.default_rng([SEED, 1, i]), lenguas()[l][2][texto]
    n1, n2 = sum(map(len, r1)), sum(map(len, r2))
    j = int(rng.integers(0, len(s) - n1 - n2))
    v = [(c, int(rng.integers(2)) if modo == "dos signos por letra" else 0) for c in s[j:j + n1 + n2]]
    tabla = {c: q for q, c in enumerate(sorted(set(v)))}
    y = con_errores([tabla[c] for c in v], rng)
    (g, _), clave, tipos, xb = ajustar(como_el_trazado(y[:n1], r1), como_el_trazado(y[n1:], r2), l, i)
    alf, inv = lenguas()[l][0], {q: c[0] for c, q in tabla.items()}
    return g, float(np.mean([alf[clave[q]] == inv[tipos[q]] for q in xb]))


def negativo(t):
    r1, r2, l, tipo, i = t
    rng, n1, n2 = np.random.default_rng([SEED, 2, i]), sum(map(len, r1)), sum(map(len, r2))
    if tipo == "orden entre vecinos del libro":
        s = markov(r1 if rng.random() < 0.5 else reves(r1), n1 + n2, rng)
        tabla = {c: q for q, c in enumerate(sorted(set(s), key=str))}
        s = [tabla[c] for c in s]
    elif tipo in FAMILIAS:
        x, _ = codificar([s for r in r1 for s in r if s is not None])
        s = FAMILIAS[tipo](np.bincount(x) / len(x), n1 + n2, rng)
    else:
        q = next(iter(lenguas()[tipo][2].values()))
        j = int(rng.integers(0, len(q) - n1 - n2))
        s = codificar(q[j:j + n1 + n2])[0]
    y = con_errores(s, rng)
    return ajustar(como_el_trazado(y[:n1], r1), como_el_trazado(y[n1:], r2), l, i)[0][0]


def controles(por_cuenta):
    """Umbral de cada lengua: por encima de todos los negativos y, a la vez, del 5 % más bajo de los positivos."""
    r1, r2 = por_cuenta["forma"]
    pos, neg = [], []
    for l in LENGUAS:
        for texto in textos_control()[l]:
            for modo in ("un signo por letra", "dos signos por letra"):
                pos += [(r1, r2, l, texto, modo, len(pos) + i) for i in range(POSITIVOS)]
        for c, (a, b) in por_cuenta.items():
            otras = [q for q in LENGUAS if q != l and not (q.startswith("árabe") and l.startswith("árabe"))]
            for tipo, n in [(f, NEG_FAMILIA) for f in FAMILIAS] + [("orden entre vecinos del libro", NEG_VECINOS)] + [(q, NEG_LENGUA) for q in otras]:
                neg += [(a, b, l, tipo, len(neg) + i) for i in range(n)]
    with ProcessPoolExecutor(PROCESOS) as ex:
        vp, vn = list(ex.map(positivo, pos, chunksize=5)), np.array(list(ex.map(negativo, neg, chunksize=10)))
    filas, umbral = [], {}
    ln = np.array([t[2] for t in neg])
    tipos = np.array([t[3] for t in neg])
    for n in dict.fromkeys(tipos):
        print("  negativo", n, round(float(np.median(vn[tipos == n])), 3), round(float(vn[tipos == n].max()), 3))
    for l in LENGUAS:
        techo = float(vn[ln == l].max())
        filas.append([l, "negativos", "", int((ln == l).sum()), round(float(np.median(vn[ln == l])), 3), round(techo, 3), "", ""])
        bajos = []
        for texto, modo in dict.fromkeys((t[3], t[4]) for t in pos if t[2] == l):
            v = np.array([q for t, q in zip(pos, vp) if t[2:5] == (l, texto, modo)])
            bajos.append(float(np.percentile(v[:, 0], 5)))
            filas.append([l, texto, modo, len(v), round(float(np.median(v[:, 0])), 3), "", round(float((v[:, 0] > techo).mean()), 3), round(float(np.median(v[:, 1])), 3)])
        umbral[l] = techo
    return filas, umbral


def textos_control():
    return {l: list(v[2]) for l, v in lenguas().items()}


CAB = ["lengua", "texto", "modo", "textos", "ventaja_mediana", "ventaja_maxima", "detectados", "signos_bien_leidos"]


def calibrar():
    pc = {c: (renglones(BUSCA, c), renglones(("4b", "5b") * 2, c)) for c in CUENTAS}      # 6a y 6b se suponen como 4b y 5b
    filas, umbral = controles(pc)
    guardar(RES / "prueba_clave_calibracion.csv", CAB, filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 16, "semilla": SEED,
        "medida_principal": "ventaja por signo de la mejor clave en 4b, 5b, 6a y 6b, buscada en 3b, 8a, 4a y 5a, sobre el mejor de dos rivales sin clave: las frecuencias y los dos signos anteriores",
        "umbral": "una clave encaja si su ventaja supera a la de todos los controles negativos de esa lengua, recalculados con las ocho caras",
        "predicciones": {
            "P1": "ninguna de las 24 combinaciones (4 lenguas, 2 sentidos, 3 maneras de contar) supera el umbral",
            "P2": "la mejor es alguna de las dos árabes",
            "P3": "los controles con un signo por letra, también los de otro libro, se detectan el 95 % o más de las veces",
        },
        "que_la_refutaria": "una combinación por encima del umbral; aun así no se propondría ninguna lectura sin repetirla en caras nuevas",
        "que_no_cubre": "varias letras por signo, signos nulos, palabras o sílabas por signo, claves que cambian, otras lenguas ni un árabe muy distinto del de los controles",
        "ya_visto": "las pruebas 11 y 12, donde el libro se parece al árabe contado por letras; ninguna clave sobre el libro ni las transcripciones de 6a y 6b, salvo su acuerdo",
    }
    (RES / "prueba_clave_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def uno_del_libro(t):
    r1, r2, l, i = t
    return ajustar(r1, r2, l, i)[0]


def comprobar():
    pc = {c: (renglones(BUSCA, c), renglones(MIDE, c)) for c in CUENTAS}
    ctl, umbral = controles(pc)
    guardar(RES / "prueba_clave_controles.csv", CAB, ctl)
    casos = [(c, l, d) for c in CUENTAS for l in LENGUAS for d in ("izquierda a derecha", "derecha a izquierda")]
    tareas = [((*(reves(r) if d.startswith("derecha") else r for r in pc[c]), l, i)) for i, (c, l, d) in enumerate(casos)]
    with ProcessPoolExecutor(PROCESOS) as ex:
        v = list(ex.map(uno_del_libro, tareas))
    filas = [[c, l, d, round(b, 3), round(a, 3), round(umbral[l], 3), "sí" if a > umbral[l] else "no"] for (c, l, d), (a, b) in zip(casos, v)]
    guardar(RES / "prueba_clave.csv", ["cuenta", "lengua", "sentido", "ganancia_sobre_frecuencias", "ventaja_sobre_el_mejor_rival", "umbral", "encaja"], filas)
    mejor = max(filas, key=lambda f: f[4] - f[5])
    un = [f[6] for f in ctl if f[2] == "un signo por letra"]
    ver = {"encajan": sum(f[6] == "sí" for f in filas), "mejor": mejor[:3], "P1": all(f[6] == "no" for f in filas), "P2": mejor[1].startswith("árabe"), "P3": min(un) >= 0.95}
    (RES / "prueba_clave_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in ctl + filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
