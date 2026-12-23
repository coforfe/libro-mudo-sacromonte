"""Añadido a las pruebas 9 y 11, después de verlas: ¿aguanta el resultado frente a inventos más elaborados?

Uso: python3 -I analisis/anadido_otros_inventos.py .
Exploratorio, sin predicción sellada. (1) Pasa por el clasificador de la prueba 11 dos inventos que no estaban en ella: un repertorio de
palabras inventadas que se repiten y costumbres que miran los dos signos anteriores. (2) Repite la clasificación del libro sin la cara 3b
y con la primera lectura sola. (3) Busca las secuencias más largas de 4b y 5b que ya estaban en las otras cuatro caras.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270011
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from orden import codificar, textos  # noqa: E402
from prueba_lengua_o_invento import LAS4, NUEVAS, PorFuentes, muestras, rasgos  # noqa: E402
from secuencias import CARAS, NUEVOS, cadenas, como_el_trazado, con_errores, markov, nombre  # noqa: E402
from transcripcion import CUERPOS, FORMA, MEDIDAS, guardar, leer  # noqa: E402

RES, TEXTOS = ROOT / "resultados", 120
CASOS = {"repertorio de 30 palabras inventadas": 30, "repertorio de 100 palabras inventadas": 100, "repertorio de 300 palabras inventadas": 300,
         "costumbres que miran los dos signos anteriores": 0}


def inventar(palabras, p, k, n, rng):
    if not palabras:
        filas, o = {}, [0, 1]
        while len(o) < n + 2:
            c = tuple(o[-2:])
            if c not in filas:
                q = p * np.exp(1.2 * np.random.default_rng([SEED, c[1]]).normal(size=k) + 1.2 * rng.normal(size=k))
                filas[c] = q / q.sum()
            o.append(int(rng.choice(k, p=filas[c])))
        return o[2:]
    lex = [rng.choice(k, size=int(rng.integers(2, 7)), p=p).tolist() for _ in range(palabras)]
    q = 1 / np.arange(1, palabras + 1)                       # unas pocas se usan mucho, como en cualquier texto
    q, o = q / q.sum(), []
    while len(o) < n:
        o += lex[int(rng.choice(palabras, p=q))]
    return o[:n]


def un_caso(t):
    rs, i, palabras = t
    rng = np.random.default_rng([SEED, 100 + i])
    x, k = codificar([s for r in rs for s in r if s is not None])
    p, n = np.bincount(x, minlength=k) / len(x), sum(map(len, rs))
    return [rasgos(como_el_trazado(con_errores(inventar(palabras, p, k, n, rng), rng), rs), rng) for _ in range(TEXTOS)]


def compartidas(viejas, nuevas):
    """Largo de la secuencia más larga de nuevas que está en viejas, y todas las de cuatro signos o más que no caben en otra mayor."""
    def trozos(rs, n):
        return {tuple(r[i:i + n]) for r in rs for i in range(len(r) - n + 1) if None not in r[i:i + n]}
    n, out = 4, []
    while True:
        c = trozos(viejas, n) & trozos(nuevas, n)
        if not c:
            break
        out = [g for g in out if not any(g == h[i:i + len(g)] for h in c for i in range(len(h) - len(g) + 1))] + sorted(c, key=str)
        n += 1
    return n - 1, out


if __name__ == "__main__":
    rng = np.random.default_rng(SEED)
    cs = cadenas(RES, LAS4 + NUEVAS)
    todas = [r for v in cs.values() for r in v]
    p1 = [[None if s["cuerpo"] in NUEVOS else MEDIDAS[FORMA](s) for s in r] for c in LAS4 + NUEVAS
          for r in leer(RES / f"{CARAS[c]}_{c}_pasada1.csv", c, CUERPOS + NUEVOS).values()]
    libro = {"libro, seis caras": todas, "libro sin la 3b": [r for c, v in cs.items() if c != "3b" for r in v], "libro, primera lectura sola": p1}
    filas = []
    for nom, rs in libro.items():
        c = PorFuentes(*muestras(rs))
        f = np.mean([rasgos(rs, rng) for _ in range(20)], axis=0)
        filas.append([nom, "", round(float(c.lengua(f)[0]), 3), *(round(float(q), 2) for q in f)])
        if nom == "libro, seis caras":
            with ProcessPoolExecutor(4) as ex:
                for q, v in zip(CASOS, ex.map(un_caso, [(rs, i, w) for i, w in enumerate(CASOS.values())])):
                    pr = c.lengua(np.array(v))
                    filas.append([q, round(float((pr > 0.5).mean()), 3), round(float(np.median(pr)), 3), *(round(float(z), 2) for z in np.median(v, axis=0))])
    guardar(RES / "prueba_lengua_o_invento_otros.csv", ["texto", "tomados_por_lengua", "probabilidad_de_lengua", "z_vecinos", "z_a_dos_signos", "z_ternas",
                                                       "repetidos_entre_esperados", "cercania_de_las_repeticiones"], filas)
    for x in filas:
        print(*x, sep=" | ")
    r4, r2 = [r for c in LAS4 for r in cs[c]], [r for c in NUEVAS for r in cs[c]]
    n, lista = compartidas(r4, r2)
    filas = [["libro", n, sum(len(g) >= 5 for g in lista), ""]]
    n4, n2, T = sum(map(len, r4)), sum(map(len, r2)), textos(ROOT)
    for nom in [*T, "simulado: solo el orden entre vecinos del libro"]:
        v = []
        for _ in range(100):
            if nom in T:
                i, j = rng.integers(0, len(T[nom]) - n4 - n2, 2)
                a, b = con_errores(T[nom][i:i + n4], rng), con_errores(T[nom][j:j + n2], rng)
            else:
                a, b = markov(r4, n4, rng), markov(r4, n2, rng)
            m, li = compartidas(como_el_trazado(a, r4), como_el_trazado(b, r2))
            v.append((m, sum(len(g) >= 5 for g in li)))
        v = np.array(v)
        filas.append([nom, round(float(v[:, 0].mean()), 1), round(float(v[:, 1].mean()), 1), round(float((1 + (v[:, 1] >= filas[0][2]).sum()) / 101), 3)])
    guardar(RES / "prueba_secuencias_nuevas_largas.csv", ["texto", "mas_larga", "de_cinco_o_mas", "fraccion_igual_o_mayor"], filas)
    for x in filas:
        print(*x, sep=" | ")
    for g in sorted(lista, key=lambda g: -len(g))[:25]:
        print(len(g), nombre(g), "|", [(c, k + 1) for c, v in cs.items() for k, r in enumerate(v) for i in range(len(r) - len(g) + 1) if tuple(r[i:i + len(g)]) == g])
