"""Textos partidos en sílabas sencillas, para la prueba 24. No se ejecuta solo.

Un silabario de unos 50 a 90 signos no da para todas las sílabas de una lengua: se escriben consonante y vocal, como en los silabarios antiguos.
Las consonantes que quedan sueltas se callan («sin finales») o llevan signo propio («con finales»). En árabe, que no escribe las vocales
breves, cada signo es una letra con la vocal larga que la sigue, si la hay. Las reglas de escritura son propias y simplificadas."""
import re

from claves import _arabe, _latin
from mas_lenguas import _romance
from transcripcion import palabras_castellano

V = "aeiou"


def _simple(p, lat=False):
    """Junta las letras que suenan igual o casi."""
    if lat:
        return p.replace("ae", "e").replace("oe", "e").replace("qu", "k").replace("c", "k").replace("h", "").replace("y", "i").replace("x", "ks")
    p = p.replace("ch", "k").replace("h", "")
    p = re.sub("qu|k", "k", p)
    p = re.sub("gu(?=[ei])", "G", p)
    p = re.sub("g(?=[ei])", "j", p)
    p = re.sub("c(?=[ei])", "z", p)
    return p.replace("c", "k").replace("G", "g").replace("v", "b").replace("y", "i").replace("x", "j").replace("w", "b")


def silabas(p, finales):
    p, out, i = re.sub(r"(.)\1", r"\1", p), [], 0
    while i < len(p):
        if p[i] in V:
            out.append(p[i])
            i += 1
        elif i + 1 < len(p) and p[i + 1] in V:
            out.append(p[i:i + 2])
            i += 2
        else:
            if finales:
                out.append(p[i])
            i += 1
    return out


def silabas_arabe(p):
    out = []
    for c in p:
        if out and c in "اوي" and len(out[-1]) == 1 and out[-1] not in "اوي":
            out[-1] += c
        else:
            out.append({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ا", "ؤ": "ء", "ئ": "ء"}.get(c, c))
    return out


def textos_silabas(raiz):
    """{lengua y modo: (unidades para aprender, {control: unidades})}."""
    es = palabras_castellano(raiz)
    c = int(.7 * len(es))
    base = {"castellano": (es[:c], {"castellano, mismo libro": es[c:]}, False),
            "latín": (_latin(raiz, "pg218_latin_caesar.txt"), {"latín, otro libro": _latin(raiz, "pg23306_latin_descartes.txt")}, True),
            "italiano": (_romance(raiz, "pg21424_it_boccaccio_comento1.txt"), {"italiano, otro libro": _romance(raiz, "pg1012_it_dante_commedia.txt")}, False),
            "catalán": (_romance(raiz, "ca_muntaner_texto.txt"), {"catalán, otro libro": _romance(raiz, "ca_curial_texto.txt")}, False)}
    out = {}
    for l, (a, ctl, lat) in base.items():
        for modo, f in (("sin finales", False), ("con finales", True)):
            u = lambda ps: [s for p in ps for s in silabas(_simple(p, lat), f)]      # noqa: E731
            out[f"{l}, {modo}"] = (u(a), {k: u(v) for k, v in ctl.items()})
    r, j = _arabe(raiz, "openiti_ar_ibnbattuta_rihla.txt"), _arabe(raiz, "openiti_ar_ibnbaytar_jami.txt")
    u = lambda ps: [s for p in ps for s in silabas_arabe(p)]      # noqa: E731
    c = int(.7 * len(r))
    out["árabe, con vocal larga"] = (u(r[:c]), {"árabe, mismo libro": u(r[c:]), "árabe, otro libro": u(j)})
    return out
