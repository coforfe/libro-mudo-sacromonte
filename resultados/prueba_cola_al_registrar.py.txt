"""Prueba 20: ¿de qué depende la cola de un signo, además de su cuerpo?

Uso:
  python3 -I analisis/prueba_cola.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_cola.py . comprobar

Mide cuánto informa sobre la cola cada cosa que la rodea, a cuerpo igual: el cuerpo anterior y el siguiente, si el anterior y el siguiente llevan
cola, y el lugar en el renglón. El valor de referencia sale de barajar las colas entre signos del mismo cuerpo. Con ese perfil de cinco
números decide a qué se parece más: a las formas del árabe, que cambian según la posición en la palabra; a una cola que sea parte de la letra,
sin más; o a colas puestas al azar.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270020
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from orden import esqueleto, textos  # noqa: E402
from secuencias import CARAS, cadenas, como_el_trazado, con_errores  # noqa: E402
from transcripcion import NO_UNEN, guardar  # noqa: E402

RES = ROOT / "resultados"
CARAS.update({"6a": "prueba_caras_6a_6b", "6b": "prueba_caras_6a_6b"})
OCHO = ("3b", "8a", "4a", "5a", "4b", "5b", "6a", "6b")
RASGOS = ("cuerpo anterior", "cuerpo siguiente", "cola en el anterior", "cola en el siguiente", "lugar en el renglón")
CASOS = ("forma según la posición", "cola que es parte de la letra", "colas al azar")
TEXTOS, VECES = 80, 500


def mi_condicional(cola, x, cuerpo):
    """Información, en bits, entre cola y x a cuerpo igual. cola: matriz (veces, n)."""
    kc, kx, kb = int(cola.max()) + 1, int(x.max()) + 1, int(cuerpo.max()) + 1
    v, n = cola.shape

    def h(cod, k):
        c = np.bincount((cod + np.arange(v)[:, None] * k).ravel(), minlength=v * k).reshape(v, k) / n
        return -(c * np.log2(np.where(c > 0, c, 1))).sum(1)
    b, bx = np.broadcast_to(cuerpo, cola.shape), np.broadcast_to(cuerpo * kx + x, cola.shape)
    return h(b * kc + cola, kb * kc) + h(bx, kb * kx) - h(bx * kc + cola, kb * kx * kc) - h(b, kb)


def perfil(rs, rng):
    """z y p de cada rasgo. rs: renglones de (cuerpo, cola), con None donde se corta."""
    cu = {c: i for i, c in enumerate(sorted({s[0] for r in rs for s in r if s}, key=str))}
    co = {c: i for i, c in enumerate(sorted({s[1] for r in rs for s in r if s}, key=str))}
    filas = []
    for r in rs:
        for i, s in enumerate(r):
            if s:
                a, d = r[i - 1] if i else None, r[i + 1] if i + 1 < len(r) else None
                filas.append([cu[s[0]], co[s[1]], cu[a[0]] if a else -1, cu[d[0]] if d else -1, -1 if not a else int(str(a[1]) != "0"), -1 if not d else int(str(d[1]) != "0"),
                              0 if i == 0 else 2 if i == len(r) - 1 else 1])
    f, z, p = np.array(filas), [], []
    for q in range(5):
        m = f[f[:, 2 + q] >= 0]
        cuerpo, cola, x = m[:, 0], m[:, 1], m[:, 2 + q]
        o = np.argsort(cuerpo, kind="stable")
        cuerpo, cola, x = cuerpo[o], cola[o], x[o]
        real = mi_condicional(cola[None], x, cuerpo)[0]
        nulo = mi_condicional(cola[np.argsort(rng.random((VECES, len(cola))) + cuerpo, axis=1)], x, cuerpo)
        z.append(float((real - nulo.mean()) / (nulo.std() + 1e-12)))
        p.append(float((1 + (nulo >= real - 1e-12).sum()) / (VECES + 1)))
    return z, p


def control(t):
    rs, caso, i = t
    rng, T, n = np.random.default_rng([SEED, i]), textos(ROOT), sum(map(len, rs))
    if caso == CASOS[0]:
        # Cuerpo: letra árabe sin puntos. Cola: la llevan las letras que se unen, al final de palabra o sueltas.
        s = T["árabe, formas según posición"]
        j = int(rng.integers(0, len(s) - n))
        v = [(esqueleto(f)[0], "cola" if f[1] in "af" and f[0] not in NO_UNEN else "0") for f in s[j:j + n]]
    else:
        s = T[("árabe, letras", "castellano, letras")[i % 2]]
        j = int(rng.integers(0, len(s) - n))
        x = s[j:j + n]
        usadas = [c for r in rs for c in r if c]
        frec = sorted(set(usadas), key=lambda c: (-usadas.count(c), str(c)))
        letras = sorted(set(x), key=lambda c: (-x.count(c), c))
        # Las letras toman cuerpos y colas del libro: la más frecuente, un signo frecuente, con algo de azar
        o = sorted(range(len(frec)), key=lambda q: q + 6 * rng.random())
        a = {c: frec[o[q]] if q < len(o) else (c, "0") for q, c in enumerate(letras)}
        v = [a[c] for c in x]
        if caso == CASOS[2]:
            for b in sorted({c[0] for c in v}, key=str):
                w = [q for q, c in enumerate(v) if c[0] == b]
                for q, d in zip(w, [v[u][1] for u in rng.permutation(w)]):
                    v[q] = (b, d)
    if i % 4 > 1:
        v = v[::-1]
    y = np.empty(n, dtype=object)
    y[:] = v
    return perfil(como_el_trazado(list(con_errores(y, rng, 0.10)), rs), rng)


def lado(z):
    """Perfil sin mirar el sentido de la escritura, que no se sabe: el lado más fuerte, primero."""
    a, b = (z[0], z[2]), (z[1], z[3])
    return [*max(a, b, key=sum), *min(a, b, key=sum), z[4]]


def vecinos(z, X, y, fuera=None):
    """Voto de los 15 controles de perfil más parecido."""
    m, s = X.mean(0), X.std(0) + 1e-9
    d = np.sqrt((((X - m) / s - (np.array(z) - m) / s) ** 2).sum(1))
    if fuera is not None:
        d[fuera] = np.inf
    w = y[np.argsort(d)[:15]]
    return [float((w == k).mean()) for k in range(3)]


def datos():
    rs = [r for v in cadenas(RES, OCHO).values() for r in v]
    t = [(rs, c, 1000 * q + i) for q, c in enumerate(CASOS) for i in range(TEXTOS)]
    with ProcessPoolExecutor(8) as ex:
        V = list(ex.map(control, t, chunksize=5))
    return rs, V, np.repeat(np.arange(3), TEXTOS)


def calibrar():
    _, V, y = datos()
    X = np.array([lado(z) for z, _ in V])
    np.savetxt(RES / "prueba_cola_perfiles.csv", np.column_stack([y, X]).round(4), delimiter=",", header="caso,cuerpo_lado_fuerte,cola_lado_fuerte,cuerpo_otro_lado,cola_otro_lado,lugar", comments="", fmt="%.4g")
    bien = np.array([int(np.argmax(vecinos(X[i], X, y, i))) == y[i] for i in range(len(y))])
    filas = []
    for q, c in enumerate(CASOS):
        z, p = np.array([v[0] for v in V])[y == q], np.array([v[1] for v in V])[y == q]
        filas.append([c, TEXTOS, *(round(float(a), 1) for a in np.median(z, 0)), *(round(float(a), 2) for a in (p <= 0.01).mean(0)), round(float(bien[y == q].mean()), 3)])
        print(*filas[-1], sep=" | ")
    guardar(RES / "prueba_cola_calibracion.csv", ["control", "textos", *(f"z, {r}" for r in RASGOS), *(f"detectado, {r}" for r in RASGOS), "bien_clasificados"], filas)
    pred = {
        "prueba": 20, "semilla": SEED,
        "medida_principal": "información entre la cola y lo que la rodea, a cuerpo igual, en ocho caras",
        "acierto_en_calibracion": round(float(bien.mean()), 3),
        "predicciones": {
            "P1": "la cola depende del cuerpo anterior o del siguiente: p de 0.005 o menos en uno de los dos",
            "P2": "no depende del lugar en el renglón: p mayor que 0.01",
            "P3": "el perfil se parece más a una cola que es parte de la letra que a las formas del árabe según la posición",
        },
        "que_la_refutaria": "que la cola no dependa de nada fuera de su cuerpo",
        "limite_conocido": "solo compara tres explicaciones; el sentido de la escritura no se sabe y los controles van mitad y mitad",
        "ya_visto": "la prueba 14: signos de igual cuerpo y distinta cola no se usan igual",
    }
    (RES / "prueba_cola_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("acierto", bien.mean().round(3))


def comprobar():
    rng, A = np.random.default_rng(SEED), np.loadtxt(RES / "prueba_cola_perfiles.csv", delimiter=",", skiprows=1)
    z, p = perfil([r for v in cadenas(RES, OCHO).values() for r in v], rng)
    voto = vecinos(lado(z), A[:, 1:], A[:, 0].astype(int))
    filas = [[r, round(a, 2), round(b, 4)] for r, a, b in zip(RASGOS, z, p)]
    guardar(RES / "prueba_cola.csv", ["la_cola_depende_de", "z", "p"], filas)
    ver = {**{c: round(v, 3) for c, v in zip(CASOS, voto)}, "P1": min(p[:2]) <= 0.005, "P2": p[4] > 0.01, "P3": voto[1] > voto[0]}
    (RES / "prueba_cola_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
