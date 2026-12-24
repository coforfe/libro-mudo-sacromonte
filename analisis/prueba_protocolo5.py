"""Prueba 36: ¿reduce los errores la versión 4 del protocolo con la regla antigua para UN y HI?

Uso:
  python3 -I analisis/prueba_protocolo5.py . calibrar     # dibuja los renglones y guarda la solución
  python3 -I analisis/prueba_protocolo5.py . comprobar    # con las cuatro lecturas hechas

Doce renglones nuevos con signos dibujados, como en la prueba 31, y la mitad de los signos son de los que se confunden. Dos lectores usan la versión 3 del
protocolo y otros dos la versión 5. Se compara el error renglón a renglón.
"""
import csv
import json
import sys
from itertools import product
from pathlib import Path

import numpy as np
from PIL import Image

SEED = 20270036
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_lectores as pl  # noqa: E402
import renglones_dibujados as rd  # noqa: E402
from transcripcion import FORMA, MEDIDAS, acuerdo, emparejar, guardar, leer  # noqa: E402

RES, SALIDA = ROOT / "resultados", ROOT / "datos/derivados/renglones_z3"
GRADOS, SIGNOS = (0.3, 0.3, 0.3, 0.3, 0.3, 0.45, 0.45, 0.45, 0.45, 0.45, 0.6, 0.6), 28
DIFICILES = [("CG", "0"), ("RO", "0"), ("OK", "0"), ("PC", "0"), ("PI", "0"), ("CR", "0"), ("CR", "B"), ("TE", "0"), ("TE", "B"), ("UN", "0"), ("HI", "0"), ("HD", "0")]
LECTORES = (("v3", 1), ("v3", 2), ("v5", 1), ("v5", 2))


def calibrar():
    rng = np.random.default_rng(SEED)
    todos = [s for c in pl.CARAS for r in pl.lecturas(c, 1).values() for s in r]
    formas = [(s["cuerpo"], s["cola"]) for s in todos if s["cuerpo"] in pl.DIBUJOS and s["cola"] != "O"]
    puntos = [(s["arriba"], s["abajo"]) for s in todos if s["arriba"] < 4 and s["abajo"] < 3]
    lisas = [np.asarray(Image.open(ROOT / "datos/raw/figshare/XVII" / f).convert("L")) for f in rd.LISAS]
    grados = [GRADOS[i] for i in rng.permutation(len(GRADOS))]
    SALIDA.mkdir(parents=True, exist_ok=True)
    solucion = []
    for n, g in enumerate(grados, 1):
        s = []
        for _ in range(SIGNOS):
            f = DIFICILES[rng.integers(len(DIFICILES))] if rng.random() < .5 else formas[rng.integers(len(formas))]
            s.append((*f, *puntos[rng.integers(len(puntos))]))
        z, xs = rd.renglon(s, g, rng)
        lisa = lisas[n % 2]
        for k, h in enumerate(rd.hojas(rd.foto(z, (lisa, lisa.shape[1]), rng)), 1):
            h.save(SALIDA / f"z3_r{n:02d}_{k}.png")
        solucion += [["z3", n, i, x, *v, 0, ""] for i, (x, v) in enumerate(zip(xs, s), 1)]
    guardar(RES / "prueba_protocolo5_solucion.csv", pl.CAB, solucion)
    guardar(RES / "prueba_protocolo5_renglones.csv", ["renglon", "desgaste"], [[i, g] for i, g in enumerate(grados, 1)])
    pred = {
        "prueba": 36, "semilla": SEED,
        "medida_principal": "parte de los signos con la forma (cuerpo y cola) mal leída, no vista o de más; media de los dos lectores de cada versión, renglón a renglón",
        "predicciones": {
            "P1": "el error medio con la versión 5 es menor que con la versión 3, con p de 0.05 o menos al cambiar de signo las diferencias de los doce renglones",
            "P2": "las confusiones entre UN y HI no pasan de cinco con la versión 5",
            "P3": "los puntos mal contados bajan, como en la prueba 31",
        },
        "que_la_refutaria": "que el error no baje",
        "limite_conocido": "los dibujos siguen el protocolo; que baje el error en ellos no asegura que baje igual en las fotos. La mitad de los signos son de los difíciles",
        "ya_visto": "los errores de las pruebas 22 y 31, de los que salen las reglas; ninguna lectura de estos renglones",
    }
    (RES / "prueba_protocolo5_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(solucion), "signos;", grados)


def comprobar():
    f, g = MEDIDAS[FORMA], MEDIDAS["puntos"]
    sol = leer(RES / "prueba_protocolo5_solucion.csv", "z3")
    grado = {int(r["renglon"]): r["desgaste"] for r in csv.DictReader((RES / "prueba_protocolo5_renglones.csv").open(encoding="utf-8"))}
    L = {q: leer(RES / f"prueba_protocolo5_{q[0]}_lector{q[1]}.csv", "z3", pl.TODOS) for q in LECTORES}
    E, P, conf, filas = {}, {}, {}, []
    for q, lec in L.items():
        for r in sorted(sol):
            mal = pun = 0
            pares = emparejar(lec.get(r, []), sol[r])
            for i, j in pares:
                a, b = (lec[r][i] if i is not None else None), (sol[r][j] if j is not None else None)
                if a is None or b is None or f(a) != f(b):
                    mal += 1
                    k = (q[0], ".".join(f(b)) if b else "nada", ".".join(f(a)) if a else "nada")
                    conf[k] = conf.get(k, 0) + 1
                pun += bool(a and b and g(a) != g(b))
            E[q, r], P[q, r] = mal / len(pares), pun / len(pares)
        filas.append([q[0], q[1], *(round(float(np.mean([E[q, r] for r in sorted(sol) if w in ("todos", grado[r])])), 3) for w in ("todos", "0.3", "0.45", "0.6")),
                      round(float(np.mean([P[q, r] for r in sorted(sol)])), 3)])
    dif = np.array([np.mean([E[("v3", p), r] - E[("v5", p), r] for p in (1, 2)]) for r in sorted(sol)])
    signos = np.array(list(product((1, -1), repeat=len(dif))))
    p = float(((signos * dif).mean(1) >= dif.mean() - 1e-12).mean())
    def entre(x, y):
        return {v: sum(n for (w, a, b), n in conf.items() if w == v and {a[:2], b[:2]} == {x, y}) for v in ("v3", "v5")}
    cgro, unhi = entre("CG", "RO"), entre("UN", "HI")
    pun = {v: float(np.mean([P[(v, p), r] for p in (1, 2) for r in sorted(sol)])) for v in ("v3", "v5")}
    ac = {v: acuerdo(L[v, 1], L[v, 2])[1][FORMA] for v in ("v3", "v5")}
    guardar(RES / "prueba_protocolo5.csv", ["protocolo", "lector", "error", "error_desgaste_0.3", "error_desgaste_0.45", "error_desgaste_0.6", "puntos_mal"], filas)
    guardar(RES / "prueba_protocolo5_por_renglon.csv", ["renglon", "desgaste", *(f"{v}_lector{p}" for v, p in LECTORES), "mejora_media"],
            [[r, grado[r], *(round(E[q, r], 3) for q in LECTORES), round(float(dif[i]), 3)] for i, r in enumerate(sorted(sol))])
    guardar(RES / "prueba_protocolo5_confusiones.csv", ["protocolo", "dibujado", "leido", "veces"], [[*k, v] for k, v in sorted(conf.items(), key=lambda t: (t[0][0], -t[1], t[0]))])
    err = {v: float(np.mean([E[(v, p), r] for p in (1, 2) for r in sorted(sol)])) for v in ("v3", "v5")}
    ver = {"error_v3": round(err["v3"], 3), "error_v5": round(err["v5"], 3), "p": round(p, 4), "cg_ro_v3": cgro["v3"], "cg_ro_v5": cgro["v5"], "un_hi_v3": unhi["v3"], "un_hi_v5": unhi["v5"],
           "puntos_mal_v3": round(pun["v3"], 3), "puntos_mal_v5": round(pun["v5"], 3), "acuerdo_v3": round(ac["v3"], 3), "acuerdo_v5": round(ac["v5"], 3),
           "P1": dif.mean() > 0 and p <= .05, "P2": unhi["v5"] <= 5, "P3": pun["v5"] < pun["v3"]}
    ver = {k: bool(v) if isinstance(v, np.bool_) else v for k, v in ver.items()}
    (RES / "prueba_protocolo5_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for q in filas:
        print(*q, sep=" | ")
    print(sorted(conf.items(), key=lambda t: -t[1])[:16])
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
