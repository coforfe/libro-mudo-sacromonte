"""Prueba 9: ¿reaparecen en 4b y 5b las secuencias de tres signos de las cuatro caras anteriores?

Uso:
  python3 -I analisis/prueba_secuencias_nuevas.py . calibrar     # antes de transcribir 4b y 5b
  python3 -I analisis/prueba_secuencias_nuevas.py . comprobar

Aprende en 3b, 8a, 4a y 5a cuánto ayuda conocer los dos signos anteriores, y no solo uno, para acertar el siguiente, y mide esa ayuda en
las ternas de 4b y 5b. Tiene que ganar a dos rivales que conservan las parejas de vecinos: (p) las ternas de 4b y 5b con el tercer signo
permutado entre las que comparten el segundo; (p_falsas) lo aprendido en ternas de las cuatro caras permutadas del mismo modo.
Se eligió con los controles, antes de transcribir 4b y 5b: contar solo ternas ya vistas detectaba bastantes menos textos reales.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270009
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from orden import textos  # noqa: E402
from secuencias import cadenas, como_el_trazado, con_errores, contar, markov, nombre, ternas  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES = ROOT / "resultados"
LAS4, NUEVAS = ("3b", "8a", "4a", "5a"), ("4b", "5b")
VECES, FALSAS, TROZOS, VECES_CONTROL, ALFA, PROCESOS = 5000, 1000, 100, 199, 0.01, 6


def permutadas(t, rng, veces):
    a, b, c = t
    o = np.argsort(b, kind="stable")
    a, b, c = a[o], b[o], c[o]
    return a, b, c[np.argsort(rng.random((veces, len(b))) + b, axis=1)]


class Ayuda:
    """Lo que gana predecir un signo con los dos anteriores frente a uno solo, en logaritmos, según las ternas de aprendizaje."""

    def __init__(self, a, b, c, k):
        self.k, self.n, dos = k, np.zeros(k ** 3, np.int32), np.zeros(k * k)
        np.add.at(dos, a * k + b, 1)
        pares = np.zeros((k, k))
        np.add.at(pares, (b, c), 1)
        uno = (pares + 2 * (pares.sum(0) + 0.5) / (pares.sum() + 0.5 * k)) / (pares.sum(1, keepdims=True) + 2)
        self.dos, self.uno, self.ab = dos, uno.ravel(), a * k + b
        self.poner(c)

    def poner(self, c):
        """Cambia el tercer signo de las ternas; las parejas quedan igual."""
        self.cod = self.ab * self.k + c
        np.add.at(self.n, self.cod, 1)

    def quitar(self):
        self.n[self.cod] = 0

    def __call__(self, a, b, c):
        u = self.uno[b * self.k + c]
        ab = a * self.k + b
        return np.log((self.n[ab * self.k + c] + 2 * u) / ((self.dos[ab] + 2) * u)).sum(-1)


def medir(vieja, nueva, rng, veces, falsas):
    """Devuelve ganancia por terna, la esperada, z, p y p con lo aprendido en ternas falsas."""
    tabla = {s: i for i, s in enumerate(sorted({s for q in vieja + nueva for s in q}, key=str))}
    k = len(tabla)
    v, n = (np.array([[tabla[s] for s in q] for q in t]).T for t in (vieja, nueva))
    a, b, nulas = permutadas(n, rng, veces)

    modelo = Ayuda(*v, k)
    real, nulo = modelo(*n), modelo(a, b, nulas)
    z = (real - nulo.mean()) / (nulo.std() + 1e-12)
    va, vb, vc = permutadas(v, rng, falsas)
    modelo, zf = Ayuda(va, vb, vc[0], k), []
    for c in vc:
        modelo.quitar()
        modelo.poner(c)
        f = modelo(a, b, nulas[:100])
        zf.append((modelo(*n) - f.mean()) / (f.std() + 1e-12))
    return (float(real / len(nueva)), float(nulo.mean() / len(nueva)), float(z), float((1 + (nulo >= real - 1e-9).sum()) / (veces + 1)),
            float((1 + (np.array(zf) >= z).sum()) / (falsas + 1)))


def un_control(tarea):
    """Un tipo de texto, con su propia semilla para que el resultado no dependa del reparto en procesos."""
    r4, r2, i, nom = tarea
    rng = np.random.default_rng([SEED, i])
    n4, n2 = sum(map(len, r4)), sum(map(len, r2))
    s, v = None if nom.startswith("simulado") else textos(ROOT)[nom], []
    for _ in range(TROZOS):
        if s is None:
            a, b = markov(r4, n4, rng), markov(r4, n2, rng)
        else:
            p, q = rng.integers(0, len(s) - n4 - n2, 2)
            a, b = con_errores(s[p:p + n4], rng), con_errores(s[q:q + n2], rng)
        v.append(medir(ternas(como_el_trazado(a, r4)), ternas(como_el_trazado(b, r2)), rng, VECES_CONTROL, VECES_CONTROL))
    return [nom, TROZOS, round(float(np.mean([max(q[3:]) <= ALFA for q in v])), 3), *(round(float(q), 1) for q in np.percentile([q[2] for q in v], [5, 50, 95]))]


def controles(r4, r2):
    nombres = [*textos(ROOT), "simulado: solo el orden entre vecinos del libro"]
    with ProcessPoolExecutor(PROCESOS) as ex:
        return list(ex.map(un_control, [(r4, r2, i, n) for i, n in enumerate(nombres)]))


CAB = ["texto", "trozos", "detectado_p01", "z_5", "z_mediana", "z_95"]


def calibrar():
    cs = cadenas(RES, LAS4)
    r4 = [r for v in cs.values() for r in v]
    filas = controles(r4, cs["4a"] + cs["5a"])          # se supone que 4b y 5b tendrán un tamaño parecido a 4a y 5a
    guardar(RES / "prueba_secuencias_nuevas_calibracion.csv", CAB, filas)
    for f in filas:
        print(*f, sep=" | ")
    top = [nombre(g) for g, v in sorted(contar(cs, 3)[0].items(), key=lambda q: (-q[1], nombre(q[0]))) if v >= 5]
    pred = {
        "prueba": 9, "semilla": SEED,
        "medida_principal": "cuánto ayudan en 4b y 5b las ternas aprendidas en 3b, 8a, 4a y 5a, por encima de las parejas de vecinos y frente a dos rivales que las conservan",
        "ternas_mas_repetidas": top,
        "predicciones": {
            "P1": "reaparecen más de lo que explican las parejas: p y p_falsas de 0.01 o menos",
            "P2": f"al menos la mitad de las {len(top)} ternas más repetidas (5 veces o más) sale en 4b o 5b",
            "P3": "z queda por debajo de la mediana del árabe por letras",
        },
        "que_la_refutaria": "p o p_falsas mayor que 0.01: las secuencias serían propias de las cuatro primeras caras o la prueba se quedaría corta, según diga la potencia de los controles",
        "ya_visto": "las secuencias de las cuatro caras (prueba 7) y las fotos de 4b y 5b; ninguna transcripción de 4b o 5b",
    }
    (RES / "prueba_secuencias_nuevas_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    rng = np.random.default_rng(SEED)
    viejas, nuevas = cadenas(RES, LAS4), cadenas(RES, NUEVAS)
    r4, r2 = [r for v in viejas.values() for r in v], [r for v in nuevas.values() for r in v]
    casos = {"4b y 5b": r2, **{f"solo {c}": v for c, v in nuevas.items()}}
    filas, val = [], {}
    for n, rs in casos.items():
        val[n] = medir(ternas(r4), ternas(rs), rng, VECES, FALSAS)
        filas.append([n, len(ternas(rs)), round(val[n][0], 3), round(val[n][1], 3), round(val[n][2], 2), round(val[n][3], 4), round(val[n][4], 4)])
    guardar(RES / "prueba_secuencias_nuevas.csv", ["caso", "ternas", "ganancia", "esperada", "z", "p", "p_falsas"], filas)
    ctl = controles(r4, r2)
    guardar(RES / "prueba_secuencias_nuevas_controles.csv", CAB, ctl)
    top = json.loads((RES / "prueba_secuencias_nuevas_prediccion.json").read_text(encoding="utf-8"))["ternas_mas_repetidas"]
    c, donde = contar(nuevas, 3)
    c = {nombre(g): (v, sorted(set(donde[g]))) for g, v in c.items()}
    lista = [[g, c.get(g, (0, []))[0], " ".join(c.get(g, (0, []))[1])] for g in top]
    guardar(RES / "prueba_secuencias_nuevas_lista.csv", ["terna", "veces_en_4b_y_5b", "caras"], lista)
    v = val["4b y 5b"]
    ver = {"P1": max(v[3:]) <= ALFA, "P2": sum(q[1] > 0 for q in lista) >= len(top) / 2, "P3": v[2] < next(f[4] for f in ctl if f[0] == "árabe, letras")}
    (RES / "prueba_secuencias_nuevas_veredicto.json").write_text(json.dumps(ver, indent=1) + "\n", encoding="utf-8")
    for f in filas + ctl + lista:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
