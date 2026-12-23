"""Prueba 14: ¿hay signos distintos que se usen igual, como dos maneras de escribir la misma letra?

Uso:
  python3 -I analisis/prueba_variantes.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_variantes.py . comprobar

Para cada pareja de signos frecuentes compara qué signos llevan delante y detrás. La nota es el logaritmo de cuánto mejor se explican los dos
con unas mismas costumbres que con costumbres propias (Dirichlet-multinomial). Después mira si se parecen más las parejas que comparten cuerpo
y solo cambian de cola, frente a repartir los cuerpos al azar entre signos de frecuencia parecida.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.special import gammaln
from scipy.stats import rankdata

SEED = 20270014
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from orden import GRUPOS, textos  # noqa: E402
from secuencias import CARAS, cadenas, como_el_trazado, con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES = ROOT / "resultados"
CARAS.update({"6a": "prueba_caras_6a_6b", "6b": "prueba_caras_6a_6b"})
SEIS, NUEVAS = ("3b", "8a", "4a", "5a", "4b", "5b"), ("6a", "6b")
MINIMO, PESO, TEXTOS, VECES, PROCESOS = 12, 30.0, 40, 2000, 8
CUERPO_ARABE = {**GRUPOS, "ن": "ب", "ي": "ب", "ى": "ب", "ئ": "ب", "ق": "ف"}
CASOS = ("castellano, dos signos por letra", "árabe, dos signos por letra", "árabe sin puntos, dos signos por letra",
         "castellano, cuerpos al azar", "árabe, letras de igual cuerpo", "árabe, letras de igual cuerpo que además se confunden")


def dm(n, a):
    return gammaln(a.sum()) - gammaln(a.sum() + n.sum()) + (gammaln(n + a) - gammaln(a)).sum()


def parejas(rs):
    """(signos frecuentes de más a menos, matriz de notas)."""
    s = [c for r in rs for c in r if c is not None]
    tipos = sorted(set(s), key=str)
    t = {c: i for i, c in enumerate(tipos)}
    k = len(tipos)
    n, tot = np.zeros((k, k)), np.bincount([t[c] for c in s], minlength=k)
    for r in rs:
        for a, b in zip(r, r[1:]):
            if a is not None and b is not None:
                n[t[a], t[b]] += 1
    fr = [i for i in np.argsort(-tot, kind="stable") if tot[i] >= MINIMO]
    m = np.zeros((len(fr), len(fr)))
    for lado in (n, n.T):
        base = PESO * (lado.sum(0) + 0.5) / (lado.sum() + 0.5 * k)
        solo = [dm(lado[i], base) for i in fr]
        for x, i in enumerate(fr):
            for y in range(x):
                v = dm(lado[i] + lado[fr[y]], base) - solo[x] - solo[y]
                m[x, y] += v
                m[y, x] += v
    return [tipos[i] for i in fr], m


def contraste(m, cuerpos, rng, fuera=None):
    """Área bajo la curva de «igual cuerpo» según la nota, y p al repartir los cuerpos entre signos de frecuencia parecida (grupos de 8)."""
    k = len(cuerpos)
    x, y = np.tril_indices(k, -1)
    sirve = np.ones(len(x), bool) if fuera is None else ~fuera[x, y]
    x, y = x[sirve], y[sirve]
    rango, c = rankdata(m[x, y]), np.unique(np.array(cuerpos, dtype=str), return_inverse=True)[1]

    def area(c):
        v = c[x] == c[y]
        q = v.sum()
        return (rango[v].sum() - q * (q + 1) / 2) / (q * (len(v) - q)) if 0 < q < len(v) else 0.5
    real, grupo = area(c), np.arange(k) // 8
    nulo = np.array([area(c[np.lexsort((rng.random(k), grupo))]) for _ in range(VECES)])
    return float(real), float((1 + (nulo >= real - 1e-12).sum()) / (VECES + 1))


def control(t):
    rs, caso, i = t
    rng, T, n = np.random.default_rng([SEED, i]), textos(ROOT), sum(map(len, rs))
    s = T["castellano, letras" if caso.startswith("castellano") else "árabe, letras sin puntos" if "sin puntos" in caso else "árabe, letras"]
    j = int(rng.integers(0, len(s) - n))
    s = s[j:j + n]
    if "dos signos" in caso:
        s, cuerpo = [(c, int(rng.integers(2))) for c in s], lambda c: c[0]
    elif "azar" in caso:
        letras = sorted(set(s))
        g = dict(zip(letras, rng.permutation(len(letras)) // 3))
        cuerpo = g.get
    else:
        def cuerpo(c):
            return CUERPO_ARABE.get(c, c)
    s = list(s)
    if "confunden" in caso:
        for q in np.where(rng.random(n) < 0.05)[0]:
            iguales = [c for c in set(s) if cuerpo(c) == cuerpo(s[q])]
            s[q] = sorted(iguales)[rng.integers(len(iguales))]
    tabla = {c: q for q, c in enumerate(sorted(set(s)))}
    inv = {q: c for c, q in tabla.items()}
    signos, m = parejas(como_el_trazado(con_errores([tabla[c] for c in s], rng), rs))
    a, p = contraste(m, [str(cuerpo(inv[c])) for c in signos], rng)
    x, y = np.tril_indices(len(signos), -1)
    o = np.argsort(-m[x, y])[:5]
    return a, p, float(m[x, y].max()), float(np.mean([cuerpo(inv[signos[x[q]]]) == cuerpo(inv[signos[y[q]]]) for q in o]))


def calibrar():
    rs = [r for v in cadenas(RES, SEIS).values() for r in v]
    t = [(rs, c, 100 * q + i) for q, c in enumerate(CASOS) for i in range(TEXTOS)]
    with ProcessPoolExecutor(PROCESOS) as ex:
        A = np.array(list(ex.map(control, t, chunksize=5)))
    filas = []
    for q, c in enumerate(CASOS):
        a = A[q * TEXTOS:(q + 1) * TEXTOS]
        filas.append([c, TEXTOS, round(float(np.median(a[:, 0])), 3), round(float((a[:, 1] <= 0.01).mean()), 3),
                      round(float(np.median(a[:, 2])), 1), round(float(np.percentile(a[:, 2], 95)), 1), round(float(a[:, 3].mean()), 3)])
        print(*filas[-1], sep=" | ")
    guardar(RES / "prueba_variantes_calibracion.csv", ["control", "textos", "area_mediana", "parte_con_p_menor_0.01", "nota_maxima_mediana", "nota_maxima_95", "acierto_en_las_5_primeras"], filas)
    umbral = max(f[5] for f in filas[3:])
    print("umbral", umbral)
    pred = {
        "prueba": 14, "semilla": SEED, "umbral": umbral,
        "medida_principal": "si las parejas de igual cuerpo y distinta cola tienen vecinos más parecidos que otras parejas, en ocho caras",
        "umbral_de_equivalencia": "nota mayor que la máxima del 95 % de los textos sin signos equivalentes",
        "predicciones": {
            "P1": "las parejas de igual cuerpo se parecen más que las demás: p de 0.01 o menos en las ocho caras",
            "P2": "sigue siendo así, con p de 0.01 o menos, sin las parejas que los dos lectores han confundido alguna vez",
            "P3": "ninguna pareja supera el umbral de equivalencia",
        },
        "que_la_refutaria": "que compartir cuerpo no acerque los vecinos: la cola cambiaría entonces el uso del signo",
        "limite_conocido": "si los lectores confunden dos signos, sus vecinos también se parecen; y letras distintas de uso parecido, como las vocales, dan notas altas",
        "ya_visto": "las pruebas 3 a 13 en las seis primeras caras, sin mirar parejas concretas de signos equivalentes",
    }
    (RES / "prueba_variantes_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def confundidas(signos):
    """Parejas que las dos lecturas han cambiado una por otra al menos una vez."""
    from secuencias import NUEVOS
    from transcripcion import CUERPOS, leer, pares_por_renglon
    t, m = {s: i for i, s in enumerate(signos)}, np.zeros((len(signos),) * 2, bool)
    for c in SEIS + NUEVAS:
        a, b = (leer(RES / f"{CARAS[c]}_{c}_pasada{p}.csv", c, CUERPOS + NUEVOS) for p in (1, 2))
        for ps in pares_por_renglon(a, b).values():
            for x, y in ps:
                if x and y:
                    i, j = (t.get((q["cuerpo"], q["cola"])) for q in (x, y))
                    if i is not None and j is not None and i != j:
                        m[i, j] = m[j, i] = True
    return m


def comprobar():
    umbral = json.loads((RES / "prueba_variantes_prediccion.json").read_text(encoding="utf-8"))["umbral"]
    rng, cs = np.random.default_rng(SEED), cadenas(RES, SEIS + NUEVAS)
    signos, m = parejas([r for v in cs.values() for r in v])
    conf, filas = confundidas(signos), []
    for nom, eje, fuera in (("igual cuerpo", 0, None), ("igual cuerpo, sin las confundidas", 0, conf), ("igual cola", 1, None)):
        a, p = contraste(m, [s[eje] for s in signos], rng, fuera)
        x, y = np.tril_indices(len(signos), -1)
        n = sum(signos[i][eje] == signos[j][eje] and (fuera is None or not fuera[i, j]) for i, j in zip(x, y))
        filas.append([nom, len(signos), n, round(a, 3), round(p, 4)])
    guardar(RES / "prueba_variantes.csv", ["parejas", "signos_frecuentes", "parejas_de_ese_tipo", "area", "p"], filas)
    x, y = np.tril_indices(len(signos), -1)
    o = np.argsort(-m[x, y], kind="stable")
    lista = [[".".join(signos[y[q]]), ".".join(signos[x[q]]), round(float(m[x[q], y[q]]), 2), "sí" if signos[x[q]][0] == signos[y[q]][0] else "no",
              "sí" if conf[x[q], y[q]] else "no"] for q in o]
    guardar(RES / "prueba_variantes_parejas.csv", ["signo_1", "signo_2", "nota", "igual_cuerpo", "confundidas_alguna_vez"], lista)
    pasan = [f for f in lista if f[2] > umbral]
    ver = {"umbral": umbral, "nota_maxima": lista[0][2], "superan_el_umbral": len(pasan), "P1": filas[0][4] <= 0.01, "P2": filas[1][4] <= 0.01, "P3": not pasan}
    (RES / "prueba_variantes_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas + lista[:12]:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
