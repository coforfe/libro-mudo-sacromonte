"""Corte de un texto sin espacios en unidades que se repiten, para la prueba 13. No se ejecuta solo.

Modelo de palabras independientes con proceso de Dirichlet (Goldwater, Griffiths y Johnson, 2009): cada unidad es una ya usada, con
probabilidad proporcional a sus veces, o una nueva hecha con signos sueltos. Los cortes se sortean uno a uno (muestreo de Gibbs)."""
import numpy as np
from numba import njit

LARGO = 10          # largo máximo de una unidad


def preparar(cadenas):
    """Une las cadenas y da un número a cada trozo de hasta LARGO signos. Devuelve ids[i, l-1], logaritmo de su probabilidad y fin de cadena."""
    x = np.concatenate(cadenas).astype(np.int64)
    fin = np.zeros(len(x), np.int64)
    i = 0
    for c in cadenas:
        fin[i:i + len(c)] = i + len(c)
        i += len(c)
    p = np.log(np.bincount(x) / len(x))
    ids, base, tabla = np.full((len(x), LARGO), -1, np.int64), np.zeros((len(x), LARGO)), {}
    for i in range(len(x)):
        for l in range(1, min(LARGO, fin[i] - i) + 1):
            ids[i, l - 1] = tabla.setdefault(tuple(x[i:i + l]), len(tabla))
            base[i, l - 1] = p[x[i:i + l]].sum()
    return x, fin, ids, base, len(tabla)


@njit(cache=False)
def _gibbs(ids, base, fin, n_ids, alfa, fuera, vueltas, tomar, semilla):
    """corte[i] = 1 si empieza unidad en i. Devuelve la proporción de vueltas en que hay corte en cada sitio."""
    np.random.seed(semilla)
    n = len(fin)
    corte = np.zeros(n, np.int64)
    for i in range(n):
        corte[i] = 1 if i == 0 or fin[i] != fin[i - 1] or np.random.random() < 0.33 else 0
    ultimo = 0                                   # ninguna unidad pasa de LARGO
    for i in range(n):
        if corte[i]:
            ultimo = i
        elif i - ultimo >= LARGO:
            corte[i] = 1
            ultimo = i
    veces, total = np.zeros(n_ids), 0.0
    i = 0
    while i < n:
        j = i + 1
        while j < fin[i] and not corte[j]:
            j += 1
        veces[ids[i, j - i - 1]] += 1
        total += 1
        i = j
    suma = np.zeros(n)
    lf, ld = np.log(fuera), np.log(1 - fuera)
    for v in range(vueltas):
        temple = max(1.0, 5.0 * (1 - v / (0.5 * vueltas)))       # empieza «caliente» para no atascarse
        for i in range(1, n):
            if fin[i] != fin[i - 1]:
                continue
            a = i - 1
            while not corte[a]:
                a -= 1
            b = i + 1
            while b < fin[i] and not corte[b]:
                b += 1
            w1, w2 = ids[a, i - a - 1], ids[i, b - i - 1]
            if corte[i]:
                veces[w1] -= 1
                veces[w2] -= 1
                total -= 2
            else:
                veces[ids[a, b - a - 1]] -= 1
                total -= 1
            p1 = np.exp(base[a, i - a - 1] + (i - a - 1) * ld + lf)
            p2 = np.exp(base[i, b - i - 1] + (b - i - 1) * ld + lf)
            si = (veces[w1] + alfa * p1) / (total + alfa) * (veces[w2] + (w1 == w2) + alfa * p2) / (total + 1 + alfa)
            if b - a > LARGO:
                pr = 1.0
            else:
                w = ids[a, b - a - 1]
                no = (veces[w] + alfa * np.exp(base[a, b - a - 1] + (b - a - 1) * ld + lf)) / (total + alfa)
                e = (np.log(no) - np.log(si)) / temple
                pr = 1 / (1 + np.exp(min(e, 500.0)))
            corte[i] = 1 if np.random.random() < pr else 0
            if corte[i]:
                veces[w1] += 1
                veces[w2] += 1
                total += 2
            else:
                veces[ids[a, b - a - 1]] += 1
                total += 1
        if v >= vueltas - tomar:
            suma += corte
    return suma / tomar


def cortar(cadenas, semilla, alfa=50.0, fuera=0.25, vueltas=600, tomar=100):
    """Proporción de corte antes de cada signo (los comienzos de cadena valen 1)."""
    x, fin, ids, base, k = preparar(cadenas)
    return _gibbs(ids, base, fin, k, alfa, fuera, vueltas, tomar, semilla), fin
