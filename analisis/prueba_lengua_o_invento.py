"""Prueba 11: ¿se parece más a una lengua o a un texto inventado con reglas sencillas?

Uso:
  python3 -I analisis/prueba_lengua_o_invento.py . calibrar
  python3 -I analisis/prueba_lengua_o_invento.py . comprobar

Entrena un clasificador con textos reales (árabe y castellano, también con dos signos por letra) y con textos inventados por ordenador de tres maneras: signos al
azar sin repetirse, costumbres entre vecinos y copia de trozos anteriores con cambios. Mide cinco rasgos de orden, ninguno dependiente
de qué signos son. El resultado solo vale para estos dos grupos: no hay textos inventados por personas.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270011
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from orden import Trazado, codificar, medir, textos  # noqa: E402
from secuencias import cadenas, como_el_trazado, con_errores, prueba_ternas, ternas  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES = ROOT / "resultados"
LAS4, NUEVAS = ("3b", "8a", "4a", "5a"), ("4b", "5b")
POR_FUENTE, VECES, PROCESOS = 120, 150, 6
RASGOS = ["z_vecinos", "z_a_dos_signos", "z_ternas", "repetidos_entre_esperados", "cercania_de_las_repeticiones"]


def rasgos(rs, rng):
    x, k = codificar([s for r in rs for s in r if s is not None])
    t1, t2 = Trazado(rs), Trazado(rs, 2)
    z1 = medir(x, k, t1, rng, VECES)[2]
    z2 = medir(x, k, t2, rng, VECES)[2]
    rep = medir(x, k, t1, rng, VECES, "repetidos")
    z3 = prueba_ternas(ternas(rs), rng, VECES)[2]
    # ¿Las ternas repetidas están más cerca entre sí que dos ternas cualesquiera? (1 = igual; menos de 1 = más cerca)
    lugar, todos = {}, []
    for i, r in enumerate(rs):
        for q in ternas([r]):
            lugar.setdefault(q, []).append(i)
            todos.append(i)
    d = [abs(a - b) for v in lugar.values() for j, a in enumerate(v) for b in v[:j]]
    todos = np.array(todos)
    return [z1, z2, z3, rep[0] / max(rep[1], 1e-9), float(np.mean(d) / np.abs(todos[:, None] - todos[None]).mean()) if d else 1.0]


def fuentes(x, k, n, rng):
    """{nombre: (grupo, función que da n signos)}. Los inventos usan las frecuencias de signos del libro."""
    p = np.bincount(x, minlength=k) / len(x)
    out = {}
    for nom, s in textos(ROOT).items():
        def trozo(s=s):
            i = rng.integers(0, len(s) - n)
            return s[i:i + n]
        out[nom] = ("lengua", trozo)
        if nom in ("castellano, letras", "árabe, letras"):
            out[f"{nom}, dos signos por letra"] = ("lengua", lambda trozo=trozo: [(c, int(rng.integers(2))) for c in trozo()])

    def sin_repetir():
        atras, o = int(rng.integers(1, 4)), []
        while len(o) < n:
            c = int(rng.choice(k, p=p))
            if c not in o[-atras:]:
                o.append(c)
        return o

    def costumbres():
        """Cada signo tiene sus preferidos para seguirle, con fuerza al azar."""
        m = p * np.exp(rng.uniform(0.3, 1.5) * rng.normal(size=(k, k)))
        m /= m.sum(1, keepdims=True)
        o = [int(rng.choice(k, p=p))]
        while len(o) < n:
            o.append(int(rng.choice(k, p=m[o[-1]])))
        return o

    def copia():
        """Copia un trozo de los renglones recientes, con cambios, o escribe signos nuevos sin repetirse."""
        prob, cambio, memoria = rng.uniform(0.1, 0.6), rng.uniform(0.1, 0.4), int(rng.integers(60, 400))
        o = sin_repetir()[:40]
        while len(o) < n:
            largo = int(rng.integers(3, 9))
            if rng.random() < prob:
                i = int(rng.integers(max(0, len(o) - memoria), len(o) - 8))
                o += [int(rng.choice(k, p=p)) if rng.random() < cambio else c for c in o[i:i + largo]]
            else:
                for _ in range(largo):
                    c = int(rng.choice(k, p=p))
                    while c == o[-1]:
                        c = int(rng.choice(k, p=p))
                    o.append(c)
        return o[:n]
    out["inventado: azar sin repetirse"] = ("invento", sin_repetir)
    out["inventado: costumbres entre vecinos"] = ("invento", costumbres)
    out["inventado: copia con cambios"] = ("invento", copia)
    return out


def una_fuente(tarea):
    """Rasgos de los textos de una fuente, con su propia semilla para que el resultado no dependa del reparto en procesos."""
    rs, i, nombre = tarea
    rng = np.random.default_rng([SEED, i])
    x, k = codificar([s for r in rs for s in r if s is not None])
    grupo, f = fuentes(x, k, sum(map(len, rs)), rng)[nombre]
    return grupo, [rasgos(como_el_trazado(con_errores(lista(f()), rng), rs), rng) for _ in range(POR_FUENTE)]


def lista(x):
    """Signos como números, para que los pares (letra, variante) no se conviertan en una matriz."""
    tabla = {c: i for i, c in enumerate(sorted(set(x)))}
    return [tabla[c] for c in x]


def muestras(rs):
    x, k = codificar([s for r in rs for s in r if s is not None])
    nombres = list(fuentes(x, k, 10, np.random.default_rng(SEED)))
    F, g, nom = [], [], []
    with ProcessPoolExecutor(PROCESOS) as ex:
        for nombre, (grupo, v) in zip(nombres, ex.map(una_fuente, [(rs, i, n) for i, n in enumerate(nombres)])):
            F += v
            g += [grupo == "lengua"] * len(v)
            nom += [nombre] * len(v)
    return np.array(F), np.array(g), np.array(nom)


class PorFuentes:
    """Cada fuente es una nube de puntos (normal); un grupo es la media de sus fuentes. Los dos grupos son igual de probables."""

    def __init__(self, F, g, nom):
        self.m, self.s = F.mean(0), F.std(0)
        Z, self.f = (F - self.m) / self.s, []
        for q in dict.fromkeys(nom):
            v = Z[nom == q]
            c = np.cov(v.T) + 0.01 * np.eye(F.shape[1])
            self.f.append((bool(g[nom == q][0]), v.mean(0), np.linalg.inv(c), np.linalg.slogdet(c)[1]))

    def distancias(self, F):
        """Distancia de Mahalanobis al cuadrado a cada fuente."""
        Z = (np.atleast_2d(F) - self.m) / self.s
        return np.array([np.einsum("ij,jk,ik->i", Z - m, inv, Z - m) for _, m, inv, _ in self.f])

    def lengua(self, F):
        L = -0.5 * (self.distancias(F) + np.array([f[3] for f in self.f])[:, None])
        L -= L.max(0)
        es = np.array([f[0] for f in self.f])
        a, b = np.exp(L[es]).mean(0), np.exp(L[~es]).mean(0)
        return a / (a + b)

    def lejania(self, F, grupo):
        """Distancia a la fuente más cercana del grupo."""
        return self.distancias(F)[np.array([f[0] for f in self.f]) == grupo].min(0)


def acierto(F, g, nom):
    """Validación dejando fuera una quinta parte cada vez. Devuelve el acierto medio de los dos grupos y por fuente."""
    ok, parte = np.zeros(len(g), bool), np.arange(len(g)) % 5
    for q in range(5):
        c = PorFuentes(F[parte != q], g[parte != q], nom[parte != q])
        ok[parte == q] = (c.lengua(F[parte == q]) > 0.5) == g[parte == q]
    return (ok[g].mean() + ok[~g].mean()) / 2, {n: float(ok[nom == n].mean()) for n in dict.fromkeys(nom)}


def calibrar():
    cs = cadenas(RES, LAS4)
    rs = [r for c in ("3b", "8a", "4a", "5a", "4a", "5a") for r in cs[c]]     # 4b y 5b se suponen del tamaño de 4a y 5a
    F, g, nom = muestras(rs)
    a, por = acierto(F, g, nom)
    filas = [[n, round(v, 3), *(round(float(q), 2) for q in np.median(F[nom == n], axis=0))] for n, v in por.items()]
    guardar(RES / "prueba_lengua_o_invento_calibracion.csv", ["fuente", "bien_clasificada", *RASGOS], filas)
    for f in filas:
        print(*f, sep=" | ")
    print("acierto medio", round(float(a), 3))
    pred = {
        "prueba": 11, "semilla": SEED, "acierto_en_calibracion": round(float(a), 3),
        "medida_principal": "probabilidad de «lengua» que da el clasificador al consenso de las seis caras, y distancia a los textos de cada grupo",
        "predicciones": {
            "P1": "con el tamaño real, el clasificador acierta el 90 % o más de los controles",
            "P2": "el libro queda del lado de la lengua: probabilidad mayor que 0.5",
            "P3": "el libro cae dentro del 95 % de los textos del grupo en que queda, no lejos de los dos",
        },
        "que_la_refutaria": "un acierto menor del 90 % o que el libro quede fuera de los dos grupos: la prueba no permitiría elegir",
        "limite_conocido": "los inventos son de ordenador; una persona puede inventar de otra manera, así que «se parece a una lengua» no significa que lo sea",
        "ya_visto": "el orden entre vecinos y las ternas de las cuatro primeras caras; ningún rasgo de 4b y 5b ni la clasificación del libro",
    }
    (RES / "prueba_lengua_o_invento_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    rng = np.random.default_rng(SEED)
    cs = cadenas(RES, LAS4 + NUEVAS)
    rs = [r for v in cs.values() for r in v]
    F, g, nom = muestras(rs)
    a, por = acierto(F, g, nom)
    c = PorFuentes(F, g, nom)
    f = np.mean([rasgos(rs, rng) for _ in range(20)], axis=0)
    prob = float(c.lengua(f)[0])
    fuera = {q: float((c.lejania(F[g == q], q) >= c.lejania(f, q)[0]).mean()) for q in (True, False)}
    filas = [["Libro Mudo (seis caras)", "", round(prob, 3), *(round(float(q), 2) for q in f)]]
    filas += [[n, round(v, 3), round(float(np.median(c.lengua(F[nom == n]))), 3), *(round(float(q), 2) for q in np.median(F[nom == n], axis=0))] for n, v in por.items()]
    guardar(RES / "prueba_lengua_o_invento.csv", ["texto", "bien_clasificado", "probabilidad_de_lengua", *RASGOS], filas)
    sin = []
    for j, r in enumerate(RASGOS):
        o = [i for i in range(len(RASGOS)) if i != j]
        sin.append([f"sin {r}", round(float(acierto(F[:, o], g, nom)[0]), 3), round(float(PorFuentes(F[:, o], g, nom).lengua(f[o])[0]), 3)])
    guardar(RES / "prueba_lengua_o_invento_sin_un_rasgo.csv", ["caso", "acierto", "probabilidad_de_lengua"], sin)
    grupo = prob > 0.5
    ver = {"acierto": round(float(a), 3), "probabilidad_de_lengua": round(prob, 3), "textos_de_lengua_mas_lejanos_que_el_libro": round(fuera[True], 3),
           "inventos_mas_lejanos_que_el_libro": round(fuera[False], 3), "P1": bool(a >= 0.90), "P2": grupo, "P3": fuera[grupo] >= 0.05}
    (RES / "prueba_lengua_o_invento_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for x in filas + sin:
        print(*x, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
