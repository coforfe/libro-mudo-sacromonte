"""Búsqueda de una clave que lleve cada signo a una letra, para la prueba 16. No se ejecuta solo.

Modelo: las letras siguen las costumbres de una lengua (tres letras seguidas) y cada letra se escribe con uno o varios signos, según la
frecuencia de cada signo. La clave se busca por templado simulado: cambios al azar que se aceptan si mejoran, y a veces aunque empeoren."""
import unicodedata

import numpy as np
from numba import njit

from orden import esqueleto
from transcripcion import formas_arabes, palabras_castellano


def _arabe(raiz, nombre):
    t = (raiz / "datos/referencia" / nombre).read_text(encoding="utf-8").split("#META#Header#End#")[-1]
    t = "".join(c for c in t if not unicodedata.combining(c) and c != "\u0640")
    return [p for q in t.split() for p in "".join(c if "\u0621" <= c <= "\u064a" else " " for c in q).split()]


def _latin(raiz, nombre):
    """Texto latino sin la cabecera ni el pie de Project Gutenberg; j y v se escriben i y u."""
    t = (raiz / "datos/referencia" / nombre).read_text(encoding="utf-8")
    t = t[t.index("*** START") + 90:t.rindex("*** END")].lower().replace("j", "i").replace("v", "u").replace("æ", "ae").replace("œ", "oe")
    t = "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c))
    return "".join(c if "a" <= c <= "z" else " " for c in t).split()


def textos_clave(raiz):
    """{lengua: (letras para aprenderla, {nombre: letras de control})}. Los controles no están en lo aprendido."""
    es, rihla, jami = palabras_castellano(raiz), _arabe(raiz, "openiti_ar_ibnbattuta_rihla.txt"), _arabe(raiz, "openiti_ar_ibnbaytar_jami.txt")
    cesar, descartes = _latin(raiz, "pg218_latin_caesar.txt"), _latin(raiz, "pg23306_latin_descartes.txt")
    c1, c2 = int(0.7 * len(es)), int(0.7 * len(rihla))

    def letras(ps):
        return [c for p in ps for c in p]

    def sin_puntos(ps):
        return [esqueleto(f)[0] for f in formas_arabes(ps)]
    return {"castellano": (letras(es[:c1]), {"castellano, mismo libro": letras(es[c1:])}),
            "árabe sin puntos": (sin_puntos(rihla[:c2]), {"árabe sin puntos, mismo libro": sin_puntos(rihla[c2:]), "árabe sin puntos, otro libro": sin_puntos(jami)}),
            "árabe": (letras(rihla[:c2]), {"árabe, mismo libro": letras(rihla[c2:]), "árabe, otro libro": letras(jami)}),
            "latín": (letras(cesar), {"latín, otro libro": letras(descartes)})}


def aprender(letras, alfabeto):
    """Tablas de logaritmos P(letra | dos anteriores), P(letra | anterior) y P(letra), suavizadas y con un 5 % de errores."""
    tabla = {c: i for i, c in enumerate(alfabeto)}
    x, k = np.array([tabla[c] for c in letras]), len(alfabeto)
    uno = (np.bincount(x, minlength=k) + 0.5) / (len(x) + 0.5 * k)
    dos, tres = np.zeros((k, k)), np.zeros((k, k, k))
    np.add.at(dos, (x[:-1], x[1:]), 1)
    np.add.at(tres, (x[:-2], x[1:-1], x[2:]), 1)
    p2 = (dos + 5 * uno) / (dos.sum(1, keepdims=True) + 5)
    p3 = (tres + 5 * p2[None]) / (tres.sum(2, keepdims=True) + 5)
    return np.log(0.95 * p3 + 0.05 * uno), np.log(0.95 * p2 + 0.05 * uno), np.log(uno)


@njit(cache=False)
def _termino(i, x, ini, clave, l3, l2, l1):
    c = clave[x[i]]
    if ini[i] == 0:
        return l1[c]
    if ini[i] == 1:
        return l2[clave[x[i - 1]], c]
    return l3[clave[x[i - 2]], clave[x[i - 1]], c]


@njit(cache=False)
def _reparto(clave, veces, m):
    n = np.zeros(m)
    for s in range(len(clave)):
        n[clave[s]] += veces[s]
    return n


@njit(cache=False)
def nota(x, ini, clave, veces, l3, l2, l1):
    """Logaritmo de la probabilidad de los signos x con esa clave. ini[i]: puesto en su cadena (0, 1, 2 o más)."""
    n, t = _reparto(clave, veces, len(l1)), 0.0
    for i in range(len(x)):
        t += _termino(i, x, ini, clave, l3, l2, l1) + np.log(veces[x[i]] / n[clave[x[i]]])
    return t


@njit(cache=False)
def buscar(x, ini, veces, l3, l2, l1, vueltas, intentos, semilla):
    """Mejor clave hallada. Solo recalcula las letras que toca cada cambio."""
    np.random.seed(semilla)
    k, m, n = len(veces), len(l1), len(x)
    # sitios[s]: puestos cuyo término depende del signo s
    cuantos, sitios = np.zeros(k, np.int64), np.zeros((k, n), np.int64)
    for i in range(n):
        for j in range(ini[i] + 1):
            s, visto = x[i - j], False
            for q in range(j):
                visto = visto or x[i - q] == s
            if not visto:
                sitios[s, cuantos[s]] = i
                cuantos[s] += 1
    acum, marca = np.cumsum(np.exp(l1)), np.zeros(n, np.int64)
    mejor, mejor_clave, paso = -1e18, np.zeros(k, np.int64), 0
    for q in range(intentos):
        clave = np.zeros(k, np.int64)
        for s in range(k):
            clave[s] = min(m - 1, np.searchsorted(acum, np.random.random() * acum[-1]))
        act, por_letra = nota(x, ini, clave, veces, l3, l2, l1), _reparto(clave, veces, m)
        for v in range(vueltas):
            temple = 12.0 * (1 - v / vueltas) ** 2 + 0.3
            a = np.random.randint(k)
            b = np.random.randint(k) if np.random.random() < 0.5 else a
            va, vb = clave[a], clave[b]
            na, nb = (vb, va) if b != a else (np.random.randint(m), 0)
            if na == va:
                continue
            paso += 1
            antes = despues = 0.0
            for s in (a, b):
                for j in range(cuantos[s]):
                    i = sitios[s, j]
                    if marca[i] != paso:
                        marca[i] = paso
                        antes += _termino(i, x, ini, clave, l3, l2, l1)
            clave[a] = na
            if b != a:
                clave[b] = nb
            paso += 1
            for s in (a, b):
                for j in range(cuantos[s]):
                    i = sitios[s, j]
                    if marca[i] != paso:
                        marca[i] = paso
                        despues += _termino(i, x, ini, clave, l3, l2, l1)
            mueve = veces[a] - (veces[b] if b != a else 0.0)
            f0 = por_letra[va] * np.log(max(por_letra[va], 1e-9)) + por_letra[na] * np.log(max(por_letra[na], 1e-9))
            p0, p1 = por_letra[va] - mueve, por_letra[na] + mueve
            f1 = p0 * np.log(max(p0, 1e-9)) + p1 * np.log(max(p1, 1e-9))
            d = despues - antes + f0 - f1
            if d >= 0 or np.random.random() < np.exp(d / temple):
                act += d
                por_letra[va], por_letra[na] = p0, p1
                if act > mejor:
                    mejor = act
                    mejor_clave[:] = clave
            else:
                clave[a] = va
                clave[b] = vb
    return mejor, mejor_clave
