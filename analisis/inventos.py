"""Textos inventados por ordenador, por familias, para las pruebas 12, 13 y 16. No se ejecuta solo.

Cada familia sortea sus parámetros en cada texto, para que no valga aprenderse una receta concreta. Todas reciben p, las frecuencias
de los signos, y devuelven n signos como números."""
import numpy as np


def _sorteo(p, rng, fuerza):
    """Matriz de costumbres: para cada signo, sus preferidos para seguirle."""
    k = len(p)
    m = p * np.exp(fuerza * rng.normal(size=(k, k)))
    return m / m.sum(1, keepdims=True)


def _palabra(p, rng, m=None, corto=1, largo=8):
    n = int(np.clip(rng.poisson(3.4) + 1, corto, largo))
    w = [int(rng.choice(len(p), p=p))]
    while len(w) < n:
        w.append(int(rng.choice(len(p), p=p if m is None else m[w[-1]])))
    return w


def _zipf(n, rng):
    q = 1 / (np.arange(n) + rng.uniform(0.5, 4)) ** rng.uniform(0.6, 1.2)
    return q / q.sum()


def vecinos(p, n, rng):
    """Costumbres entre vecinos, sin más."""
    m, o = _sorteo(p, rng, rng.uniform(0.4, 1.6)), [int(rng.choice(len(p), p=p))]
    while len(o) < n:
        o.append(int(rng.choice(len(p), p=m[o[-1]])))
    return o


def dos_anteriores(p, n, rng):
    """Costumbres que miran los dos signos anteriores."""
    k, f1, f2, o, filas = len(p), rng.uniform(0.4, 1.4), rng.uniform(0.4, 1.4), [0, 1], {}
    base = f1 * rng.normal(size=(k, k))
    while len(o) < n + 2:
        c = (o[-2], o[-1])
        if c not in filas:
            q = p * np.exp(base[c[1]] + f2 * rng.normal(size=k))
            filas[c] = q / q.sum()
        o.append(int(rng.choice(k, p=filas[c])))
    return o[2:]


def copia(p, n, rng):
    """Copia trozos recientes con cambios; el resto, signos nuevos sin repetir el anterior."""
    prob, cambio, memoria, o = rng.uniform(0.2, 0.8), rng.uniform(0.02, 0.4), int(rng.integers(60, 600)), []
    while len(o) < n:
        largo = int(rng.integers(3, 12))
        if len(o) > 40 and rng.random() < prob:
            i = int(rng.integers(max(0, len(o) - memoria), len(o) - 12))
            o += [int(rng.choice(len(p), p=p)) if rng.random() < cambio else c for c in o[i:i + largo]]
        else:
            for _ in range(largo):
                c = int(rng.choice(len(p), p=p))
                while o and c == o[-1]:
                    c = int(rng.choice(len(p), p=p))
                o.append(c)
    return o[:n]


def repertorio(p, n, rng):
    """Palabras inventadas al azar que se repiten."""
    w = int(np.exp(rng.uniform(np.log(25), np.log(600))))
    lex, q, o = [_palabra(p, rng) for _ in range(w)], _zipf(w, rng), []
    while len(o) < n:
        o += lex[int(rng.choice(w, p=q))]
    return o[:n]


def repertorio_cuidado(p, n, rng):
    """Palabras inventadas que suenan parecido (siguen costumbres), sin decir la misma dos veces seguidas ni juntar signos iguales."""
    w, m = int(np.exp(rng.uniform(np.log(25), np.log(600)))), _sorteo(p, rng, rng.uniform(0.4, 1.4))
    m[np.diag_indices(len(p))] *= rng.uniform(0, 0.5)
    m /= m.sum(1, keepdims=True)
    lex, q, o, antes = [_palabra(p, rng, m) for _ in range(w)], _zipf(w, rng), [], []
    while len(o) < n:
        i = int(rng.choice(w, p=q))
        if i in antes[-2:] or (o and lex[i][0] == o[-1] and rng.random() < 0.7):
            continue
        antes.append(i)
        o += lex[i]
    return o[:n]


def variaciones(p, n, rng):
    """Cada palabra sale de otra ya escrita, cambiándole algo de vez en cuando; a veces se inventa una nueva."""
    m = _sorteo(p, rng, rng.uniform(0.4, 1.4))
    nueva, cambio, memoria = rng.uniform(0.02, 0.3), rng.uniform(0.1, 0.7), int(rng.integers(15, 300))
    dichas = [_palabra(p, rng, m) for _ in range(8)]
    while sum(map(len, dichas)) < n:
        if rng.random() < nueva:
            w = _palabra(p, rng, m)
        else:
            w = list(dichas[int(rng.integers(max(0, len(dichas) - memoria), len(dichas)))])
            if rng.random() < cambio:
                i, que = int(rng.integers(len(w))), rng.random()
                if que < 0.5:
                    w[i] = int(rng.choice(len(p), p=p))
                elif que < 0.75 and len(w) > 2:
                    del w[i]
                else:
                    w.insert(i, int(rng.choice(len(p), p=m[w[i - 1]] if i else p)))
        dichas.append(w)
    return [s for w in dichas for s in w][:n]


FAMILIAS = {"costumbres entre vecinos": vecinos, "costumbres con los dos anteriores": dos_anteriores, "copia con cambios": copia,
            "repertorio de palabras inventadas": repertorio, "repertorio cuidado": repertorio_cuidado, "palabras con variaciones": variaciones}
