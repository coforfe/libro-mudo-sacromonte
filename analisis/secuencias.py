"""Funciones comunes de las pruebas de secuencias (7, 9 y 11). No se ejecuta solo."""
from collections import Counter

import numpy as np

from orden import consenso
from transcripcion import CUERPOS, FORMA, leer

CARAS = {"3b": "prueba_acuerdo_transcripcion", "8a": "prueba_acuerdo_transcripcion", "4a": "prueba_caras_nuevas", "5a": "prueba_caras_nuevas",
         "4b": "prueba_otras_dos_caras", "5b": "prueba_otras_dos_caras"}
NUEVOS = ["BA", "SP", "OB", "SL"]      # códigos que no existen en todas las versiones del protocolo: cortan la cadena


def cadenas(res, caras):
    """{cara: renglones de consenso}, con None donde la cadena se corta."""
    out = {}
    for c in caras:
        a, b = (leer(res / f"{CARAS[c]}_{c}_pasada{p}.csv", c, CUERPOS + NUEVOS) for p in (1, 2))
        out[c] = [[None if s is None or s[0] in NUEVOS else s for s in r] for r in consenso(a, b, FORMA)]
    return out


def ternas(rs):
    """Lista de ternas de signos seguidos, sin saltar cortes ni renglones."""
    return [tuple(r[i:i + 3]) for r in rs for i in range(len(r) - 2) if None not in r[i:i + 3]]


def repeticiones(t):
    """Cuántas ternas son repetición de otra ya vista. t: matriz (veces, n) de códigos de terna."""
    t = np.sort(np.atleast_2d(t), axis=1)
    return (t[:, 1:] == t[:, :-1]).sum(1)


def prueba_ternas(tr, rng, veces):
    """Repeticiones reales y con el lado derecho de cada terna permutado entre las que comparten el signo central.

    Ese cambio conserva exactamente las parejas de vecinos: solo rompe lo que va más allá de ellas."""
    tabla = {s: i for i, s in enumerate(sorted({s for q in tr for s in q}, key=str))}
    k = len(tabla)
    a, b, c = np.array([[tabla[s] for s in q] for q in tr]).T
    orden = np.argsort(b, kind="stable")
    a, b, c = a[orden], b[orden], c[orden]
    m = np.argsort(rng.random((veces, len(b))) + b, axis=1)
    nulo = repeticiones((a * k + b) * k + c[m])
    real = int(repeticiones((a * k + b) * k + c)[0])
    return real, float(nulo.mean()), float((real - nulo.mean()) / (nulo.std() + 1e-12)), float((1 + (nulo >= real).sum()) / (veces + 1))


def como_el_trazado(x, rs):
    """Reparte la sucesión x en los renglones de rs, con los mismos cortes."""
    out, i = [], 0
    for r in rs:
        out.append([None if s is None else x[i + j] for j, s in enumerate(r)])
        i += len(r)
    return out


def con_errores(x, rng, tasa=0.05):
    x = np.asarray(x, dtype=object)
    return np.where(rng.random(len(x)) < tasa, rng.permutation(x), x)


def markov(rs, n, rng):
    """Sucesión de n signos que solo sigue las parejas de vecinos de rs."""
    sig, todos = {}, [s for r in rs for s in r if s is not None]
    for r in rs:
        for p, q in zip(r, r[1:]):
            if p is not None and q is not None:
                sig.setdefault(p, []).append(q)
    out = [todos[rng.integers(len(todos))]]
    while len(out) < n:
        op = sig.get(out[-1]) or todos
        out.append(op[rng.integers(len(op))])
    return out


def contar(caras_rs, largo):
    """Secuencias de ese largo: veces y caras en que salen."""
    n, donde = Counter(), {}
    for c, rs in caras_rs.items():
        for r in rs:
            for i in range(len(r) - largo + 1):
                g = tuple(r[i:i + largo])
                if None not in g:
                    n[g] += 1
                    donde.setdefault(g, []).append(c)
    return n, donde


def nombre(g):
    return " ".join(f"{s[0]}.{s[1]}" for s in g)
