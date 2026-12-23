"""Prueba 26: ¿es igual el texto en todas las caras, o cambia de unas a otras?

Uso:
  python3 -I analisis/prueba_caras_iguales.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_caras_iguales.py . comprobar

Dos medidas: cuánto cambian las frecuencias de los signos de una cara a otra, y si las secuencias de tres signos que se repiten lo hacen sobre
todo dentro de la misma cara, como pasa cuando un texto cambia de asunto. El valor de referencia sale de cambiar renglones enteros de cara.
Los renglones solo se cambian entre caras leídas con la misma versión del protocolo, para no confundir un cambio de texto con uno de reglas.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270026
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from mas_lenguas import todas  # noqa: E402
from claves import textos_clave  # noqa: E402
from secuencias import CARAS, cadenas, con_errores, markov  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES = ROOT / "resultados"
CARAS.update({"6a": "prueba_caras_6a_6b", "6b": "prueba_caras_6a_6b", **{c: "prueba_ultimas_caras" for c in ("7a", "7b", "8b")}})
VERSION = {"3b": 1, "8a": 1, "4a": 2, "5a": 2}      # las demás, 3
VECES, TEXTOS = 1000, 40
CASOS = ("un solo texto seguido", "la misma lengua, un libro distinto en cada cara", "dos lenguas, una en cada cara", "invento con las costumbres del libro")
_T = {}


def medir(caras_rs, rng):
    """[(z, p)] de frecuencias y de repeticiones dentro de la misma cara."""
    rs = [r for c in caras_rs for r in caras_rs[c]]
    cara = np.array([i for i, c in enumerate(caras_rs) for _ in caras_rs[c]])
    ver = np.array([VERSION.get(c, 3) for c in caras_rs for _ in caras_rs[c]])
    tabla = {s: i for i, s in enumerate(sorted({s for r in rs for s in r if s is not None}, key=str))}
    F = np.zeros((len(rs), len(tabla)))
    for i, r in enumerate(rs):
        for s in r:
            if s is not None:
                F[i, tabla[s]] += 1
    donde = {}
    for i, r in enumerate(rs):
        for j in range(len(r) - 2):
            if None not in r[j:j + 3]:
                donde.setdefault(tuple(r[j:j + 3]), []).append(i)
    pares = np.array([(a, b) for v in donde.values() for q, a in enumerate(v) for b in v[q + 1:] if a != b])

    def notas(c):
        M = np.zeros((len(caras_rs), len(tabla)))
        np.add.at(M, c, F)
        n, t = M.sum(1, keepdims=True), M.sum(0, keepdims=True)
        e = n * t / M.sum()
        return 2 * (M * np.log(np.where(M > 0, M / e, 1))).sum(), float((c[pares[:, 0]] == c[pares[:, 1]]).sum()) if len(pares) else 0.0
    real, nulo = notas(cara), []
    for _ in range(VECES):
        o = np.lexsort((rng.random(len(cara)), ver))
        c = np.empty_like(cara)
        c[np.argsort(ver, kind="stable")] = cara[o]
        nulo.append(notas(c))
    nulo = np.array(nulo)
    return [(float((real[q] - nulo[:, q].mean()) / (nulo[:, q].std() + 1e-9)), float((1 + (nulo[:, q] >= real[q] - 1e-9).sum()) / (VECES + 1))) for q in (0, 1)]


def libros():
    """{lengua: [libro a, libro b]} en letras."""
    if not _T:
        c = textos_clave(ROOT)
        _T.update({"castellano": [c["castellano"][0]], "latín": list(c["latín"][1].values()), "árabe": list(c["árabe"][1].values())})
        t = todas(ROOT)
        _T["italiano"], _T["catalán"] = ([*t[l][2].values()] for l in ("italiano", "catalán"))
        from mas_lenguas import _letras, _romance
        _T["italiano"].append(_letras(_romance(ROOT, "pg21424_it_boccaccio_comento1.txt")))
        _T["catalán"].append(_letras(_romance(ROOT, "ca_muntaner_texto.txt")))
    return _T


def control(t):
    caras_rs, caso, i = t
    rng, T = np.random.default_rng([SEED, i]), libros()
    n = {c: sum(map(len, r)) for c, r in caras_rs.items()}
    total = sum(n.values())

    def trozo(s, k):
        j = int(rng.integers(0, len(s) - k))
        return list(s[j:j + k])
    if caso == CASOS[0]:
        l = sorted(T)[i % len(T)]
        x = trozo(T[l][int(rng.integers(len(T[l])))], total)
    elif caso == CASOS[1]:
        l = ("árabe", "italiano", "catalán")[i % 3]
        x = [a for q, c in enumerate(n) for a in trozo(T[l][q % 2], n[c])]
    elif caso == CASOS[2]:
        ls = (("castellano", "latín"), ("italiano", "catalán"), ("castellano", "catalán"))[i % 3]
        x = [a for q, c in enumerate(n) for a in trozo(T[ls[q % 2]][0], n[c])]
    else:
        x = [str(s) for s in markov([r for v in caras_rs.values() for r in v], total, rng)]
    y, out, k = con_errores(x, rng, 0.10), {}, 0
    for c, rs in caras_rs.items():
        out[c] = []
        for r in rs:
            out[c].append([None if s is None else y[k + j] for j, s in enumerate(r)])
            k += len(r)
    return [a for q in medir(out, rng) for a in q]


def calibrar():
    caras_rs = cadenas(RES, tuple(CARAS))
    t = [(caras_rs, c, 1000 * q + i) for q, c in enumerate(CASOS) for i in range(TEXTOS)]
    with ProcessPoolExecutor(8) as ex:
        V = np.array(list(ex.map(control, t, chunksize=4)))
    filas = []
    for q, c in enumerate(CASOS):
        v = V[q * TEXTOS:(q + 1) * TEXTOS]
        for k, m in enumerate(("frecuencias", "repeticiones en la misma cara")):
            z = v[:, 2 * k]
            filas.append([c, m, TEXTOS, *(round(float(a), 2) for a in np.percentile(z, [5, 50, 95])), round(float((v[:, 2 * k + 1] <= .01).mean()), 3)])
            print(*filas[-1], sep=" | ")
    guardar(RES / "prueba_caras_iguales_calibracion.csv", ["control", "medida", "textos", "z_5", "z_mediana", "z_95", "detectado"], filas)
    pred = {
        "prueba": 26, "semilla": SEED,
        "medida_principal": "cambio de las frecuencias de los signos entre las once caras, frente a cambiar renglones enteros entre caras leídas con el mismo protocolo",
        "predicciones": {
            "P1": "las frecuencias cambian entre caras más de lo esperado al azar: p de 0.01 o menos",
            "P2": "el cambio no es mayor que en un solo texto seguido: z por debajo del 95 % de esos controles",
            "P3": "las secuencias repetidas no se concentran en la misma cara más que en un solo texto seguido: z por debajo del 95 % de esos controles",
        },
        "que_la_refutaria": "un cambio como el de los controles con dos lenguas o con libros distintos",
        "limite_conocido": "una cara peor conservada puede leerse distinto y parecer otro texto",
        "ya_visto": "las pruebas 9, 13 y 21: hay secuencias que se repiten de unas caras a otras",
    }
    (RES / "prueba_caras_iguales_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    import csv
    caras_rs, rng = cadenas(RES, tuple(CARAS)), np.random.default_rng(SEED)
    with (RES / "prueba_caras_iguales_calibracion.csv").open(encoding="utf-8") as h:
        techo = {f["medida"]: float(f["z_95"]) for f in csv.DictReader(h) if f["control"] == CASOS[0]}
    grupos = {"once caras": tuple(CARAS), "solo las siete del último protocolo": ("4b", "5b", "6a", "6b", "7a", "7b", "8b"), "sin 7b": tuple(c for c in CARAS if c != "7b")}
    filas, R = [], {}
    for g, cs in grupos.items():
        R[g] = medir({c: caras_rs[c] for c in cs}, rng)
        filas += [[g, m, round(z, 2), round(p, 4), techo[m]] for m, (z, p) in zip(techo, R[g])]
    # Qué cara se aparta más de las demás de su mismo protocolo
    por = []
    for c in CARAS:
        otras = [d for d in CARAS if d != c and VERSION.get(d, 3) == VERSION.get(c, 3)]
        z, p = medir({c: caras_rs[c], otras[0]: [r for d in otras for r in caras_rs[d]]}, rng)[0]
        por.append([c, VERSION.get(c, 3), round(z, 2), round(p, 4)])
    guardar(RES / "prueba_caras_iguales.csv", ["caras", "medida", "z", "p", "z_95_un_solo_texto"], filas)
    guardar(RES / "prueba_caras_iguales_por_cara.csv", ["cara", "protocolo", "z_frente_a_las_demas", "p"], por)
    (zf, pf), (zr, _) = R["once caras"]
    ver = {"P1": pf <= .01, "P2": zf < techo["frecuencias"], "P3": zr < techo["repeticiones en la misma cara"]}
    (RES / "prueba_caras_iguales_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas + por:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
