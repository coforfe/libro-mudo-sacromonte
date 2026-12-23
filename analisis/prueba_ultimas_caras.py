"""Prueba 21: ¿se mantienen el acuerdo y las repeticiones en las tres caras que faltaban (7a, 7b y 8b)?

Uso:
  python3 -I analisis/prueba_ultimas_caras.py . calibrar     # predicción
  python3 -I analisis/prueba_ultimas_caras.py . comprobar

El acuerdo se mide como en las pruebas 8 y 15, con la misma versión 3 del protocolo. Las repeticiones: cuántas veces salen en las tres caras
nuevas las ternas de signos que ya se repetían en las otras ocho, frente a textos que solo siguen las parejas de vecinos de las caras nuevas.
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

SEED = 20270021
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from secuencias import CARAS as FUENTE  # noqa: E402
from secuencias import cadenas, como_el_trazado, markov, ternas  # noqa: E402
from transcripcion import CUERPOS, FORMA, MEDIDAS, acuerdo, barajar, guardar, leer  # noqa: E402

RES = ROOT / "resultados"
CARAS, VECES = ("7a", "7b", "8b"), 5000
CUERPOS_V3 = CUERPOS + ["BA", "SP", "OB", "SL"]
FUENTE.update({"6a": "prueba_caras_6a_6b", "6b": "prueba_caras_6a_6b", **{c: "prueba_ultimas_caras" for c in CARAS}})
OCHO = ("3b", "8a", "4a", "5a", "4b", "5b", "6a", "6b")


def calibrar():
    pred = {
        "prueba": 21, "semilla": SEED,
        "medida_principal": "acuerdo en la forma (cuerpo y cola), las tres caras juntas, contando como fallo los signos que solo ve una pasada",
        "referencia": "0.917 en 3b y 8a; 0.865 en 4a y 5a; 0.896 en 4b y 5b; 0.894 en 6a y 6b",
        "predicciones": {
            "P1": "el acuerdo en la forma es de 0.80 o más en las tres caras juntas",
            "P2": "es de 0.85 o más en 7a y en 8b",
            "P3": "en 7b, la peor conservada, es menor que en las otras dos",
            "P4": "donde ninguna pasada duda, el acuerdo en la forma es de 0.97 o más",
            "P5": "las ternas que se repiten en las otras ocho caras salen en estas tres más de lo esperado: p de 0.01 o menos",
        },
        "que_la_refutaria": "un acuerdo menor que 0.80, o que las ternas no reaparezcan",
        "ya_visto": "las tres fotos y 10 de los 42 recortes, para colocar los renglones; ninguna transcripción",
        "que_queda_fuera": "los grupos de signos grabados dentro de los tres sellos de 8b",
    }
    (RES / "prueba_ultimas_caras_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    rng = np.random.default_rng(SEED)
    pas = {(c, p): leer(RES / f"prueba_ultimas_caras_{c}_pasada{p}.csv", c, CUERPOS_V3) for c in CARAS for p in (1, 2)}
    grupos = {c: (pas[c, 1], pas[c, 2]) for c in CARAS}
    grupos["las tres"] = tuple({(c, r): s for c in CARAS for r, s in pas[c, p].items()} for p in (1, 2))
    filas, dudas, val, seg, f = [], [], {}, {}, MEDIDAS[FORMA]
    for g, (a, b) in grupos.items():
        pares, m = acuerdo(a, b)
        val[g] = m
        azar = [acuerdo(a, barajar(b, rng))[1] for _ in range(100)]
        ambos = [(x, y) for x, y in pares if x and y]
        for k in MEDIDAS:
            filas.append([g, k, sum(map(len, a.values())), sum(map(len, b.values())), len(ambos), len(pares) - len(ambos), round(m[k], 3),
                          round(float(np.mean([z[k] for z in azar])), 3)])
        s = [(x, y) for x, y in ambos if not x["duda"] and not y["duda"]]
        seg[g] = sum(f(x) == f(y) for x, y in s) / len(s)
        dudas.append([g, len(s), len(ambos), round(seg[g], 3)])
    guardar(RES / "prueba_ultimas_caras.csv", ["caras", "medida", "signos_pasada1", "signos_pasada2", "emparejados", "sueltos", "acuerdo", "azar"], filas)
    guardar(RES / "prueba_ultimas_caras_seguros.csv", ["caras", "pares_sin_duda", "pares", "acuerdo_forma_en_pares_sin_duda"], dudas)
    ambos = [(x, y) for x, y in acuerdo(*grupos["las tres"])[0] if x and y]
    conf = Counter(tuple(sorted((x["cuerpo"], y["cuerpo"]))) for x, y in ambos if x["cuerpo"] != y["cuerpo"])
    guardar(RES / "prueba_ultimas_caras_confusiones.csv", ["cuerpo_a", "cuerpo_b", "veces"], [[*k, v] for k, v in sorted(conf.items(), key=lambda t: (-t[1], t[0]))])
    viejas = Counter(ternas([r for v in cadenas(RES, OCHO).values() for r in v]))
    sabidas = {t for t, v in viejas.items() if v >= 2}
    cs, rep, p5 = cadenas(RES, CARAS), [], 1.0
    for nom, cc in [("las tres", CARAS)] + [(c, (c,)) for c in CARAS]:
        rs = [r for c in cc for r in cs[c]]
        n = sum(map(len, rs))
        real = sum(t in sabidas for t in ternas(rs))
        nulo = np.array([sum(t in sabidas for t in ternas(como_el_trazado(markov(rs, n, rng), rs))) for _ in range(VECES)])
        p = float((1 + (nulo >= real).sum()) / (VECES + 1))
        p5 = p if nom == "las tres" else p5
        rep.append([nom, len(ternas(rs)), real, round(float(nulo.mean()), 1), round(p, 4)])
    guardar(RES / "prueba_ultimas_caras_ternas.csv", ["caras", "ternas", "ya_repetidas_en_otras", "esperadas", "p"], rep)
    v = val["las tres"][FORMA]
    ver = {"acuerdo_forma": round(v, 3), "P1": v >= 0.80, "P2": min(val[c][FORMA] for c in ("7a", "8b")) >= 0.85,
           "P3": val["7b"][FORMA] < min(val[c][FORMA] for c in ("7a", "8b")), "P4": seg["las tres"] >= 0.97, "P5": p5 <= 0.01}
    (RES / "prueba_ultimas_caras_veredicto.json").write_text(json.dumps(ver, indent=1) + "\n", encoding="utf-8")
    for x in filas + dudas + rep:
        print(*x, sep=" | ")
    print(conf.most_common(12), ver, sep="\n")


{"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
