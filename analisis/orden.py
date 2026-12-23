"""Funciones comunes de las pruebas de recuento y de orden (3, 4 y 6). No se ejecuta solo."""
import numpy as np

from transcripcion import MEDIDAS, NO_UNEN, formas_arabes, palabras_arabe, palabras_castellano, pares_por_renglon

# ---- Esqueleto árabe sin puntos («rasm»): letras que solo se distinguen por los puntos quedan juntas ----
GRUPOS = {"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ت": "ب", "ث": "ب", "ج": "ح", "خ": "ح", "ذ": "د", "ز": "ر", "ش": "س", "ض": "ص",
          "ظ": "ط", "غ": "ع", "ة": "ه", "ؤ": "و", "ى": "ي", "ئ": "ي"}


def esqueleto(forma):
    """Forma sin puntos de una letra con su posición. ن y ي se escriben como ب, y ق como ف, al principio y en medio."""
    c, pos = forma[0], forma[1]
    c = GRUPOS.get(c, c)
    if pos in "im":
        c = {"ن": "ب", "ي": "ب", "ق": "ف"}.get(c, c)
    return c + pos


def textos(raiz):
    """Textos de comparación, cada uno como lista de signos sin espacios."""
    ar, es = palabras_arabe(raiz), palabras_castellano(raiz)
    formas = formas_arabes(ar)
    esq = [esqueleto(f) for f in formas]
    return {"castellano, letras": [c for p in es for c in p],
            "árabe, letras sin puntos": [e[0] for e in esq],
            "árabe, letras": [f[0] for f in formas],
            "árabe, formas según posición, sin puntos": esq,
            "árabe, formas según posición": formas}


def codificar(s):
    tabla = {c: i for i, c in enumerate(sorted(set(s)))}
    return np.array([tabla[c] for c in s]), len(tabla)


def consenso(ra, rb, medida):
    """Renglones con el signo en que coinciden las dos lecturas y None donde no coinciden (ahí se corta la cadena)."""
    f = MEDIDAS[medida]
    return [[f(x) if x and y and f(x) == f(y) else None for x, y in ps] for ps in pares_por_renglon(ra, rb).values()]


class Trazado:
    """Dónde hay signos utilizables en cada renglón y qué parejas son vecinas."""

    def __init__(self, renglones, salto=1):
        self.hay = [[s is not None for s in r] for r in renglones]
        self.renglon, self.a, self.b, self.lugar, n = [], [], [], [], 0
        for k, r in enumerate(self.hay):
            idx = {}
            for i, h in enumerate(r):
                if h:
                    idx[i] = n
                    self.renglon.append(k)
                    self.lugar.append(0 if i == 0 else 2 if i == len(r) - 1 else 1)
                    n += 1
            for i in range(len(r) - salto):
                if all(j in idx for j in range(i, i + salto + 1)):
                    self.a.append(idx[i])
                    self.b.append(idx[i + salto])
        self.n, self.huecos = n, sum(map(len, self.hay))
        self.renglon, self.a, self.b, self.lugar = map(np.array, (self.renglon, self.a, self.b, self.lugar))

    def rellenar(self, x):
        """x: tantos signos como huecos. Devuelve solo los que caen en sitios utilizables."""
        return x[np.array([h for r in self.hay for h in r])]

    def barajados(self, x, veces, rng):
        """Baraja los signos dentro de cada renglón. Devuelve una matriz (veces, n)."""
        clave = rng.random((veces, self.n)) + self.renglon
        return x[np.argsort(clave, axis=1)]


def _entropia(c, k):
    """Entropía de cada fila de códigos c (veces, m) con valores menores que k."""
    v, m = c.shape
    n = np.bincount((c + np.arange(v)[:, None] * k).ravel(), minlength=v * k).reshape(v, k) / m
    return -(n * np.log2(np.where(n > 0, n, 1))).sum(1)


def informacion(p, q, kp, kq):
    """Información mutua, en bits, entre las columnas de códigos p y q; una por fila."""
    p, q = np.atleast_2d(p), np.atleast_2d(q)
    return _entropia(p, kp) + _entropia(q, kq) - _entropia(p * kq + q, kp * kq)


def medir(x, k, t, rng, veces, que="orden"):
    """Devuelve valor real, media de los barajados, z y p de una cola (más orden que barajado)."""
    def f(m):
        m = np.atleast_2d(m)
        if que == "orden":
            return informacion(m[:, t.a], m[:, t.b], k, k)
        if que == "borde":
            return informacion(m, np.broadcast_to(t.lugar, m.shape), k, 3)
        return (m[:, t.a] == m[:, t.b]).mean(1)          # «repetidos»
    real = float(f(x)[0])
    nulo = np.concatenate([f(t.barajados(x, min(250, veces - i), rng)) for i in range(0, veces, 250)])
    return real, float(nulo.mean()), float((real - nulo.mean()) / (nulo.std() + 1e-12)), float((1 + (nulo >= real - 1e-12).sum()) / (veces + 1))
