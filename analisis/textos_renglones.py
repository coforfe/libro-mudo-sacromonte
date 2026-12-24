"""Textos de los dos modelos ajustados al libro, escritos en renglones. Para las pruebas 67 a 71. No se ejecuta solo.

Son los de la prueba 60 (receta que repite sin cambiar y texto real con frases repetidas), con las caras en el orden de las láminas."""
import numpy as np

import prueba_mas_alla as mas
import prueba_modelos_renglones as mod

pr, CASOS = mod.pr, mod.CASOS
ORDEN = ("3b", "4a", "4b", "5a", "5b", "6a", "6b", "7a", "7b", "8a", "8b")
todas = mod.ren.todas
_reales = mod.reales


def libro():
    """Renglones de cada cara, en el orden de las láminas, sin signos ilegibles."""
    d = dict(zip(mas.CARAS, mas.libro()))
    return [d[c] for c in ORDEN]


def tareas(caras_rs, n, casos=(0, 1), desde=0):
    d, A = pr.libro(), mod.ren.ajustados.ajustes()
    return [(caras_rs, d, A[2 * min(c, 1)][i], c, i) for c in casos for i in range(desde, desde + n)]


def texto(t, semilla, barajar=False):
    """Renglones de un texto de control, con errores y huecos como los del libro. barajar: las palabras del texto real, en otro orden dentro de cada cara."""
    caras_rs, d, par, caso, i = t
    antes = mod.SEED, mod.ren.todas, mod.reales
    rng = np.random.default_rng([semilla, 77, i])

    def revueltas(*a):
        return [[ws[j] for j in rng.permutation(len(ws))] for ws in _reales(*a)]
    try:
        mod.SEED, mod.ren.todas = semilla, lambda out, _: out
        if barajar:
            mod.reales = revueltas
        return mod.control((caras_rs, d, par, min(caso, 1), i))
    finally:
        mod.SEED, mod.ren.todas, mod.reales = antes
