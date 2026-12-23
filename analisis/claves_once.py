"""Búsqueda de claves con las once caras, para las pruebas 23 y 24. No se ejecuta solo.

Busca en siete caras y mide en las otras cuatro (6b, 7a, 7b y 8b), con las condiciones de la prueba 18: ganar al mejor de dos rivales sin clave más que
cualquier control negativo, y que tres búsquedas lleguen a la misma clave en el 60 % o más de los signos."""
from collections import Counter
from itertools import combinations

import numpy as np

import prueba_clave as pc
from claves import buscar, nota
from inventos import FAMILIAS
from orden import codificar
from secuencias import como_el_trazado, con_errores, markov

pc.CARAS.update({c: "prueba_ultimas_caras" for c in ("7a", "7b", "8b")})
BUSCA, MIDE = ("3b", "8a", "4a", "5a", "4b", "5b", "6a"), ("6b", "7a", "7b", "8b")
VUELTAS, INTENTOS, PARTIDAS, IGUALES = 200000, 4, 3, 0.6
MEZCLA = 0.25      # parte de las veces en que el signo o su contexto pueden estar mal leídos


def aprender(texto, alfabeto):
    """Como claves.aprender, pero contando con que también los signos anteriores pueden estar mal leídos."""
    t, k = {c: i for i, c in enumerate(alfabeto)}, len(alfabeto)
    x = np.array([t[c] for c in texto])
    uno = (np.bincount(x, minlength=k) + 0.5) / (len(x) + 0.5 * k)
    dos, tres, m = np.zeros((k, k)), np.zeros((k, k, k)), MEZCLA
    np.add.at(dos, (x[:-1], x[1:]), 1)
    np.add.at(tres, (x[:-2], x[1:-1], x[2:]), 1)
    p2 = (dos + 5 * uno) / (dos.sum(1, keepdims=True) + 5)
    p3 = (tres + 5 * p2[None]) / (tres.sum(2, keepdims=True) + 5)
    return np.log((1 - m) ** 2 * p3 + (1 - m) * m * p2 + m * uno), np.log((1 - m) * p2 + m * uno), np.log(uno)


def tablas(textos, minimo=5):
    """{lengua: (alfabeto, tablas, controles)}, sin las unidades que salen menos de `minimo` veces."""
    out = {}
    for l, (x, ctl) in textos.items():
        n = Counter(x)
        alf = sorted(c for c in n if n[c] >= minimo)
        bien = set(alf)
        out[l] = (alf, aprender([c for c in x if c in bien], alf), {k: [c for c in v if c in bien] for k, v in ctl.items()})
    return out


def caras(cuenta):
    return pc.renglones(BUSCA, cuenta), pc.renglones(MIDE, cuenta)


def medir(r1, r2, tablas, i):
    """Ventaja mediana, coincidencia entre claves, primera clave, signos y texto reservado."""
    tipos = sorted({s for r in r1 for s in r if s is not None}, key=str)
    t = {s: q for q, s in enumerate(tipos)}
    (xa, ia), (xb, ib) = pc.numeros(r1, t), pc.numeros(r2, t)
    veces = np.bincount(xa).astype(float)
    frec = float(np.log((veces + 0.5) / (veces.sum() + 0.5 * len(veces)))[xb].sum())
    rival = max(frec, pc.sin_clave(xa, ia, xb, ib, veces))
    claves = [buscar(xa, ia, veces, *tablas, VUELTAS, INTENTOS, 10 * i + q)[1] for q in range(PARTIDAS)]
    g = [(nota(xb, ib, c, veces, *tablas) - rival) / len(xb) for c in claves]
    igual = np.mean([(a[xb] == b[xb]).mean() for a, b in combinations(claves, 2)])
    return float(np.median(g)), float(igual), claves[0], tipos, xb


def positivo(r1, r2, tabla_lengua, texto, por_letra, error, i, rng):
    """Texto de esa lengua escrito con una clave de uno o varios signos por letra. Devuelve ventaja, coincidencia y parte bien leída."""
    alf, tablas, _ = tabla_lengua
    n1, n2 = sum(map(len, r1)), sum(map(len, r2))
    j = int(rng.integers(0, len(texto) - n1 - n2))
    v = [(c, int(rng.integers(por_letra))) for c in texto[j:j + n1 + n2]]
    tabla = {c: q for q, c in enumerate(sorted(set(v)))}
    y = con_errores([tabla[c] for c in v], rng, error)
    g, igual, clave, tipos, xb = medir(como_el_trazado(y[:n1], r1), como_el_trazado(y[n1:], r2), tablas, i)
    inv = {q: c[0] for c, q in tabla.items()}
    return g, igual, float(np.mean([alf[clave[q]] == inv[tipos[q]] for q in xb]))


def negativo(r1, r2, tablas, tipo, otro, error, i, rng):
    """tipo: un invento, el orden entre vecinos del libro o «otra lengua», cuyo texto va en `otro`."""
    n1, n2 = sum(map(len, r1)), sum(map(len, r2))
    if tipo == "orden entre vecinos del libro":
        s = codificar([str(c) for c in markov(r1 if rng.random() < 0.5 else pc.reves(r1), n1 + n2, rng)])[0]
    elif tipo in FAMILIAS:
        x, _ = codificar([s for r in r1 for s in r if s is not None])
        s = FAMILIAS[tipo](np.bincount(x) / len(x), n1 + n2, rng)
    else:
        j = int(rng.integers(0, len(otro) - n1 - n2))
        s = codificar(otro[j:j + n1 + n2])[0]
    y = con_errores(s, rng, error)
    return medir(como_el_trazado(y[:n1], r1), como_el_trazado(y[n1:], r2), tablas, i)[:2]


def resumen(l, vp, etiquetas, vn):
    """Filas de la calibración de una lengua. vp: {etiqueta: matriz de positivos}; vn: matriz de negativos."""
    techo = float(vn[:, 0].max())
    filas = [[l, "negativos", len(vn), round(float(np.median(vn[:, 0])), 3), round(techo, 3), round(float(np.median(vn[:, 1])), 3), "", ""]]
    for e in etiquetas:
        v = vp[e]
        filas.append([l, e, len(v), round(float(np.median(v[:, 0])), 3), "", round(float(np.median(v[:, 1])), 3),
                      round(float(((v[:, 0] > techo) & (v[:, 1] >= IGUALES)).mean()), 3), round(float(np.median(v[:, 2])), 3)])
    return filas


CAB = ["lengua", "control", "textos", "ventaja_mediana", "ventaja_maxima", "coincidencia_mediana", "detectados", "bien_leidos"]
