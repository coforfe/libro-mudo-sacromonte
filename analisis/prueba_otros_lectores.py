"""Prueba 2: ¿transcribe lo mismo un lector que no sea el mismo modelo?

Uso:
  python3 -I analisis/prueba_otros_lectores.py . calibrar     # control y predicción
  python3 -I analisis/prueba_otros_lectores.py . comprobar

Los cuatro lectores de la prueba 1 eran Claude Opus 5.6. Aquí lee Claude Sonnet 5.6, con el mismo protocolo y el mismo encargo: la 3b
una vez y la 8a dos. Las dos lecturas de la 8a separan «lee distinto» (se parece a sí mismo y no a Opus) de «lee peor» (no se parece
ni a sí mismo).
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

SEED = 20270002
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from transcripcion import FORMA, MEDIDAS, acuerdo, barajar, guardar, leer  # noqa: E402

RES = ROOT / "resultados"
CARAS = ("3b", "8a")
N_AZAR = 300


def juntas(p):
    return {(c, r): s for c in CARAS for r, s in p[c].items()}


def opus():
    return [{c: leer(RES / f"prueba_acuerdo_transcripcion_{c}_pasada{p}.csv", c) for c in CARAS} for p in (1, 2)]


def calibrar():
    a, b = map(juntas, opus())
    rng = np.random.default_rng(SEED)
    base = acuerdo(a, b)[1][FORMA]
    azar = float(np.mean([acuerdo(a, barajar(b, rng))[1][FORMA] for _ in range(50)]))
    print("control positivo (Opus con Opus)", round(base, 3), "| control negativo (barajado)", round(azar, 3))
    pred = {
        "prueba": 2, "semilla": SEED,
        "medida_principal": "acuerdo en la forma (cuerpo y cola) entre el lector nuevo y cada pasada de Opus, media de las dos pasadas, caras 3b y 8a juntas",
        "umbral": 0.80,
        "controles": {"positivo_opus_con_opus": round(base, 3), "negativo_barajado": round(azar, 3)},
        "predicciones": {
            "P1": "el acuerdo medio en la forma queda entre 0.60 y 0.80: por debajo del umbral",
            "P2": "ese acuerdo es menor que el de Opus con Opus en al menos 0.10",
            "P3": "en los signos en que coinciden las dos pasadas de Opus y ninguna dudó, el lector nuevo coincide en 0.85 o más",
            "P4": "el lector nuevo se parece a sí mismo en la 8a menos que Opus a sí mismo en la 8a: lee peor, no solo distinto",
        },
        "que_la_refutaria": "un acuerdo de 0.80 o más: la lectura no depende de ese modelo concreto",
        "limite_conocido": "los dos modelos son de la misma familia (Claude); no sustituyen a una persona",
        "ya_visto": "las cuatro transcripciones de Opus y su acuerdo; ninguna de Sonnet",
    }
    (RES / "prueba_otros_lectores_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    rng = np.random.default_rng(SEED)
    o = opus()
    s1 = {"3b": leer(RES / "prueba_otros_lectores_3b_sonnet1.csv", "3b"), "8a": leer(RES / "prueba_otros_lectores_8a_sonnet1.csv", "8a")}
    s2 = {"8a": leer(RES / "prueba_otros_lectores_8a_sonnet2.csv", "8a")}
    casos = {"Opus 1 con Opus 2": (juntas(o[0]), juntas(o[1])), "Sonnet 1 con Opus 1": (juntas(s1), juntas(o[0])),
             "Sonnet 1 con Opus 2": (juntas(s1), juntas(o[1]))}
    for c in CARAS:
        casos[f"{c}: Opus 1 con Opus 2"] = (o[0][c], o[1][c])
        casos[f"{c}: Sonnet 1 con Opus 1"] = (s1[c], o[0][c])
        casos[f"{c}: Sonnet 1 con Opus 2"] = (s1[c], o[1][c])
    casos["8a: Sonnet 1 con Sonnet 2"] = (s1["8a"], s2["8a"])
    filas, val = [], {}
    for n, (a, b) in casos.items():
        pares, m = acuerdo(a, b)
        azar = float(np.mean([acuerdo(a, barajar(b, rng))[1][FORMA] for _ in range(N_AZAR if "8a" not in n else 50)]))
        val[n] = m[FORMA]
        filas.append([n, sum(map(len, a.values())), sum(map(len, b.values())), sum(1 for x, y in pares if not (x and y)),
                      *(round(m[k], 3) for k in MEDIDAS), round(azar, 3)])
    guardar(RES / "prueba_otros_lectores.csv", ["lecturas", "signos_a", "signos_b", "sueltos", *MEDIDAS, "azar_forma"], filas)

    # Signos en que coinciden las dos pasadas de Opus: ¿qué ve el lector nuevo ahí?
    f = MEDIDAS[FORMA]
    ref = {r: [] for r in casos["Opus 1 con Opus 2"][0]}
    seguros = set()
    from transcripcion import pares_por_renglon
    for r, ps in pares_por_renglon(*casos["Opus 1 con Opus 2"]).items():
        for x, y in ps:
            if x and y and f(x) == f(y):
                ref[r].append(x)
                if not x["duda"] and not y["duda"]:
                    seguros.add((r, x["x"]))
    cuenta, conf = Counter(), Counter()
    for r, ps in pares_por_renglon(ref, juntas(s1)).items():
        for x, y in ps:
            if x:
                g = "sin duda" if (r, x["x"]) in seguros else "con duda"
                cuenta[g, "total"] += 1
                cuenta[g, "bien"] += bool(y) and f(x) == f(y)
                if y and x["cuerpo"] != y["cuerpo"]:
                    conf[x["cuerpo"], y["cuerpo"]] += 1
    guardar(RES / "prueba_otros_lectores_consenso.csv", ["signos_en_que_coincide_opus", "total", "coincide_sonnet", "fraccion"],
            [[g, cuenta[g, "total"], cuenta[g, "bien"], round(cuenta[g, "bien"] / cuenta[g, "total"], 3)] for g in ("sin duda", "con duda")])
    guardar(RES / "prueba_otros_lectores_confusiones.csv", ["opus", "sonnet", "veces"], [[*k, v] for k, v in sorted(conf.items(), key=lambda t: (-t[1], t[0]))])
    medio = (val["Sonnet 1 con Opus 1"] + val["Sonnet 1 con Opus 2"]) / 2
    ver = {"acuerdo_medio": round(medio, 3), "P1": 0.60 <= medio < 0.80, "P2": bool(val["Opus 1 con Opus 2"] - medio >= 0.10),
           "P3": cuenta["sin duda", "bien"] / cuenta["sin duda", "total"] >= 0.85,
           "P4": bool(val["8a: Sonnet 1 con Sonnet 2"] < val["8a: Opus 1 con Opus 2"]), "llega_al_umbral": bool(medio >= 0.80)}
    (RES / "prueba_otros_lectores_veredicto.json").write_text(json.dumps(ver, indent=1) + "\n", encoding="utf-8")
    for x in filas:
        print(*x, sep=" | ")
    print(dict(cuenta), conf.most_common(12), ver, sep="\n")


{"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
