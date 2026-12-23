"""Prueba 8: ¿se mantiene el acuerdo en otras dos caras, con el protocolo corregido otra vez?

Uso:
  python3 -I analisis/prueba_otras_dos_caras.py . calibrar     # predicción
  python3 -I analisis/prueba_otras_dos_caras.py . comprobar

Como la prueba 5, con las caras 4b y 5b y la versión 3 del protocolo.
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

SEED = 20270008
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from transcripcion import CUERPOS, FORMA, MEDIDAS, acuerdo, barajar, guardar, leer  # noqa: E402

RES = ROOT / "resultados"
CARAS = ("4b", "5b")
CUERPOS_V3 = CUERPOS + ["BA", "SP", "OB", "SL"]


def calibrar():
    pred = {
        "prueba": 8, "semilla": SEED,
        "medida_principal": "acuerdo en la forma (cuerpo y cola), 4b y 5b juntas, contando como fallo los signos que solo ve una pasada",
        "referencia": "0.917 en 3b y 8a con la versión 1 del protocolo; 0.865 en 4a y 5a con la versión 2",
        "predicciones": {
            "P1": "el acuerdo en la forma es de 0.80 o más",
            "P2": "también lo es en cada una de las dos caras",
            "P3": "es mayor que 0.865: el protocolo corregido ayuda",
            "P4": "donde ninguna pasada duda, el acuerdo en la forma es de 0.97 o más",
            "P5": "la confusión de GR con HD, la más frecuente en la prueba 5 (8 casos), baja a 4 casos o menos",
        },
        "que_la_refutaria": "un acuerdo menor que 0.80: el protocolo solo serviría para las caras más claras",
        "ya_visto": "las dos fotos y 8 de los 37 recortes, para colocar los renglones; ninguna transcripción",
    }
    (RES / "prueba_otras_dos_caras_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    rng = np.random.default_rng(SEED)
    pas = {(c, p): leer(RES / f"prueba_otras_dos_caras_{c}_pasada{p}.csv", c, CUERPOS_V3) for c in CARAS for p in (1, 2)}
    grupos = {c: (pas[c, 1], pas[c, 2]) for c in CARAS}
    grupos["las dos"] = tuple({(c, r): s for c in CARAS for r, s in pas[c, p].items()} for p in (1, 2))
    filas, dudas, val, seg = [], [], {}, {}
    f = MEDIDAS[FORMA]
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
    guardar(RES / "prueba_otras_dos_caras.csv", ["caras", "medida", "signos_pasada1", "signos_pasada2", "emparejados", "sueltos", "acuerdo", "azar"], filas)
    guardar(RES / "prueba_otras_dos_caras_seguros.csv", ["caras", "pares_sin_duda", "pares", "acuerdo_forma_en_pares_sin_duda"], dudas)
    ambos = [(x, y) for x, y in acuerdo(*grupos["las dos"])[0] if x and y]
    conf = Counter(tuple(sorted((x["cuerpo"], y["cuerpo"]))) for x, y in ambos if x["cuerpo"] != y["cuerpo"])
    guardar(RES / "prueba_otras_dos_caras_confusiones.csv", ["cuerpo_a", "cuerpo_b", "veces"], [[*k, v] for k, v in sorted(conf.items(), key=lambda t: (-t[1], t[0]))])
    n = Counter(f(x) for x, y in ambos if f(x) == f(y))
    gh = conf["GR", "HD"]
    v = val["las dos"][FORMA]
    ver = {"acuerdo_forma": round(v, 3), "GR_con_HD": gh, "formas_distintas": len(n), "formas_con_2_o_mas": sum(q >= 2 for q in n.values()),
           "P1": v >= 0.80, "P2": all(val[c][FORMA] >= 0.80 for c in CARAS), "P3": v > 0.865, "P4": seg["las dos"] >= 0.97, "P5": gh <= 4}
    (RES / "prueba_otras_dos_caras_veredicto.json").write_text(json.dumps(ver, indent=1) + "\n", encoding="utf-8")
    for x in filas + dudas:
        print(*x, sep=" | ")
    print(conf.most_common(12), ver, sep="\n")


{"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
