"""Más lenguas para la búsqueda de claves (pruebas 18 y 19). No se ejecuta solo.

`aljamiado` pasa castellano a letras árabes con reglas fijas, a la manera de los moriscos: se escriben las consonantes, la e lleva alif, la
vocal que empieza palabra se apoya en un alif y la segunda de dos vocales seguidas lleva ya o waw. Es una simplificación propia: los
manuscritos varían, y no se ha comprobado contra ninguno. Sin vocales sueltas ni tashdid, que irían encima o debajo de las letras."""
import unicodedata

import claves
from orden import esqueleto
from transcripcion import formas_arabes, palabras_castellano

CONSONANTES = {"b": "ب", "v": "ب", "p": "ب", "d": "د", "f": "ف", "j": "ج", "k": "ق", "q": "ق", "l": "ل", "m": "م", "n": "ن", "r": "ر", "s": "ش",
               "t": "ت", "w": "و", "x": "ش", "y": "ي", "z": "ز"}


def aljamiado(p, otra=False):
    """Una palabra. otra=True usa otra ortografía: la e sin alif, d como dhal y c suave como z."""
    p = p.replace("qu", "q").replace("ll", "l").replace("rr", "r").replace("ch", "x" if otra else "j").replace("gue", "Ge").replace("gui", "Gi").replace("h", "")
    out, antes = [], ""
    for i, c in enumerate(p):
        sig = p[i + 1] if i + 1 < len(p) else ""
        if c in "aeiou":
            if i == 0:
                out.append("ا")
            elif antes and antes in "aeiou":
                out.append("ي" if antes in "ei" or (antes == "a" and c in "ei") else "و")
                if c == "e" and not otra:
                    out.append("ا")
            elif c == "e" and not otra:
                out.append("ا")
        elif c == "c":
            out.append(("ز" if otra else "س") if sig in ("e", "i") else "ق")
        elif c == "g":
            out.append("ج" if sig in ("e", "i") else "غ")
        elif c == "G":
            out.append("غ")
        elif c == "d" and otra:
            out.append("ذ")
        elif c in CONSONANTES:
            out.append(CONSONANTES[c])
        antes = c
    return "".join(out)


def _romance(raiz, nombre):
    t = (raiz / "datos/referencia" / nombre).read_text(encoding="utf-8")
    t = unicodedata.normalize("NFD", t[t.index("*** START") + 90:t.rindex("*** END")].lower())
    return "".join(c if "a" <= c <= "z" else "" if unicodedata.combining(c) else " " for c in t).split()


def _hebreo(raiz, nombre):
    """Letras hebreas; las cinco formas finales se juntan con la normal."""
    t = (raiz / "datos/referencia" / nombre).read_text(encoding="utf-8")
    t = "".join(c for c in t if not unicodedata.combining(c)).translate(str.maketrans("ךםןףץ", "כמנפצ"))
    return [q for p in t.split() for q in "".join(c if "א" <= c <= "ת" else " " for c in p).split()]


def _letras(ps):
    return [c for p in ps for c in p]


def _sin_puntos(ps):
    return [esqueleto(f)[0] for f in formas_arabes(ps)]


def textos_mas(raiz):
    """Como claves.textos_clave, con aljamiado, italiano, catalán y hebreo."""
    es = palabras_castellano(raiz)
    corte = int(0.7 * len(es))
    al, al1, al2 = [aljamiado(p) for p in es[:corte]], [aljamiado(p) for p in es[corte:]], [aljamiado(p, True) for p in es[corte:]]
    return {"aljamiado": (_letras(al), {"aljamiado, mismo libro": _letras(al1), "aljamiado, otra ortografía": _letras(al2)}),
            "aljamiado sin puntos": (_sin_puntos(al), {"aljamiado sin puntos, mismo libro": _sin_puntos(al1), "aljamiado sin puntos, otra ortografía": _sin_puntos(al2)}),
            "italiano": (_letras(_romance(raiz, "pg21424_it_boccaccio_comento1.txt")), {"italiano, otro libro": _letras(_romance(raiz, "pg1012_it_dante_commedia.txt"))}),
            "catalán": (_letras(_romance(raiz, "ca_muntaner_texto.txt")), {"catalán, otro libro": _letras(_romance(raiz, "ca_curial_texto.txt"))}),
            "hebreo": (_letras(_hebreo(raiz, "sefaria_he_albo_ikkarim.txt")), {"hebreo, otro libro": _letras(_hebreo(raiz, "sefaria_he_ran_derashot.txt"))})}


def todas(raiz):
    """{lengua: (alfabeto, tablas, controles)} de las nueve."""
    out = {}
    for l, (letras, ctl) in {**claves.textos_clave(raiz), **textos_mas(raiz)}.items():
        alf = sorted(set(letras))
        out[l] = (alf, claves.aprender(letras, alf), ctl)
    return out
