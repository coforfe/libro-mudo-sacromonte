"""Búsqueda de una clave en que algunos signos no dicen nada, para la prueba 19. No se ejecuta solo.

Como claves.py, pero un signo puede ser nulo: se salta, y la letra siguiente depende de las letras anteriores a él. Los nulos no pueden pasar del
40 % del texto; sin ese tope, declararlos todos nulos daría lo mismo que no tener clave."""
import numpy as np
from numba import njit

TOPE = 0.4


@njit(cache=False)
def nota_nulos(x, ini, clave, veces, l3, l2, l1):
    m = len(l1)
    por_letra = np.zeros(m + 1)
    for s in range(len(clave)):
        por_letra[clave[s]] += veces[s]
    q = por_letra[m] / veces.sum()
    si, no = np.log(max(q, 1e-9)), np.log(max(1 - q, 1e-9))
    t, a, b = 0.0, -1, -1      # a, b: letras penúltima y última de la cadena
    for i in range(len(x)):
        c = clave[x[i]]
        if ini[i] == 0:
            a, b = -1, -1
        t += np.log(veces[x[i]] / por_letra[c])
        if c == m:
            t += si
            continue
        t += no + (l1[c] if b < 0 else l2[b, c] if a < 0 else l3[a, b, c])
        a, b = b, c
    return t


@njit(cache=False)
def _cadena(i, fin, x, clave, l3, l2, l1):
    """Parte de lengua de una cadena de signos, sin contar los nulos."""
    m, t, a, b = len(l1), 0.0, -1, -1
    for j in range(i, fin):
        c = clave[x[j]]
        if c != m:
            t += l1[c] if b < 0 else l2[b, c] if a < 0 else l3[a, b, c]
            a, b = b, c
    return t


@njit(cache=False)
def _xlogx(v):
    return v * np.log(v) if v > 0 else 0.0


@njit(cache=False)
def buscar_nulos(x, ini, veces, l3, l2, l1, vueltas, intentos, semilla):
    """Mejor clave hallada. Solo recalcula las cadenas donde está alguno de los signos cambiados."""
    np.random.seed(semilla)
    k, m, total = len(veces), len(l1), veces.sum()
    empieza = np.append(np.where(ini == 0)[0], len(x))
    nc = len(empieza) - 1
    cuantas, donde, marca = np.zeros(k, np.int64), np.zeros((k, nc), np.int64), np.zeros(nc, np.int64)
    for c in range(nc):
        for j in range(empieza[c], empieza[c + 1]):
            s = x[j]
            if cuantas[s] == 0 or donde[s, cuantas[s] - 1] != c:
                donde[s, cuantas[s]] = c
                cuantas[s] += 1
    acum, mejor, mejor_clave, paso = np.cumsum(np.exp(l1)), -1e18, np.zeros(k, np.int64), 0
    parte, nueva = np.zeros(nc), np.zeros(nc)
    for q in range(intentos):
        clave, n = np.zeros(k, np.int64), np.zeros(m + 1)
        for s in range(k):
            clave[s] = min(m - 1, np.searchsorted(acum, np.random.random() * acum[-1]))
            n[clave[s]] += veces[s]
        for c in range(nc):
            parte[c] = _cadena(empieza[c], empieza[c + 1], x, clave, l3, l2, l1)
        act = nota_nulos(x, ini, clave, veces, l3, l2, l1)
        for v in range(vueltas):
            temple = 12.0 * (1 - v / vueltas) ** 2 + 0.3
            a = np.random.randint(k)
            b = np.random.randint(k) if np.random.random() < 0.5 else a
            va, vb = clave[a], clave[b]
            na = vb if b != a else (m if np.random.random() < 0.15 else np.random.randint(m))
            if na == va:
                continue
            mueve = veces[a] - (veces[b] if b != a else 0.0)
            n0, n1 = n[va] - mueve, n[na] + mueve
            nulos = n0 if va == m else n1 if na == m else n[m]
            if nulos > TOPE * total:
                continue
            clave[a] = na
            if b != a:
                clave[b] = va
            # Reparto de signos entre letras, y de texto entre letras y nulos
            d = _xlogx(n[va]) + _xlogx(n[na]) - _xlogx(n0) - _xlogx(n1)
            d += _xlogx(nulos) + _xlogx(total - nulos) - _xlogx(n[m]) - _xlogx(total - n[m])
            paso += 1
            for s in (a, b):
                for j in range(cuantas[s]):
                    c = donde[s, j]
                    if marca[c] != paso:
                        marca[c] = paso
                        nueva[c] = _cadena(empieza[c], empieza[c + 1], x, clave, l3, l2, l1)
                        d += nueva[c] - parte[c]
            if d >= 0 or np.random.random() < np.exp(d / temple):
                act += d
                n[va], n[na] = n0, n1
                for s in (a, b):
                    for j in range(cuantas[s]):
                        parte[donde[s, j]] = nueva[donde[s, j]]
                if act > mejor:
                    mejor = act
                    mejor_clave[:] = clave
            else:
                clave[a] = va
                clave[b] = vb
    return mejor, mejor_clave
