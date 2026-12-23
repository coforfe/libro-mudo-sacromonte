"""Prueba 22: ¿cuántos errores cometen de verdad los lectores?

Uso:
  python3 -I analisis/prueba_lectores.py . calibrar     # dibuja los renglones y guarda la solución
  python3 -I analisis/prueba_lectores.py . comprobar    # con las dos lecturas hechas

Nueve renglones con signos dibujados, en orden al azar y con tres grados de desgaste, van mezclados con tres renglones de verdad. Dos lectores los
transcriben sin que se les diga de dónde sale cada uno. En los dibujados se conoce la solución, así que se ve cuánto se equivoca cada uno y,
sobre todo, cuántas veces coinciden los dos en un error, que es lo que no ve ninguna prueba anterior.
"""
import csv
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SEED = 20270022
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import renglones_dibujados as rd  # noqa: E402
from secuencias import CARAS, NUEVOS  # noqa: E402
from transcripcion import CUERPOS, FORMA, MEDIDAS, acuerdo, emparejar, guardar, leer  # noqa: E402

RES, FOTOS = ROOT / "resultados", ROOT / "datos/derivados/renglones"
SALIDA = ROOT / "datos/derivados/renglones_z1"
CARAS.update({"6a": "prueba_caras_6a_6b", "6b": "prueba_caras_6a_6b", **{c: "prueba_ultimas_caras" for c in ("7a", "7b", "8b")}})
DIBUJOS = "LA LD LK LI D1 TE GR PI TR CR PC UN HD HI DT DK CH CG OK RO NN".split()
GRADOS, POR_GRADO, SIGNOS = (0.3, 0.45, 0.6), 3, 28
REALES = (("5b", 4), ("6a", 4), ("4a", 5))
TODOS = CUERPOS + NUEVOS
CAB = ["cara", "renglon", "orden", "x", "cuerpo", "cola", "arriba", "abajo", "duda", "nota"]


def lecturas(c, p):
    return leer(RES / f"{CARAS[c]}_{c}_pasada{p}.csv", c, TODOS)


def calibrar():
    rng = np.random.default_rng(SEED)
    todos = [s for c in CARAS for r in lecturas(c, 1).values() for s in r]
    formas = [(s["cuerpo"], s["cola"]) for s in todos if s["cuerpo"] in DIBUJOS and s["cola"] != "O"]
    puntos = [(s["arriba"], s["abajo"]) for s in todos if s["arriba"] < 4 and s["abajo"] < 3]
    lisas = [np.asarray(Image.open(ROOT / "datos/raw/figshare/XVII" / f).convert("L")) for f in rd.LISAS]
    plan = [("dibujado", g) for g in GRADOS for _ in range(POR_GRADO)] + [("foto", f"{c} {r}") for c, r in REALES]
    plan = [plan[i] for i in rng.permutation(len(plan))]
    SALIDA.mkdir(parents=True, exist_ok=True)
    solucion, origen = [], []
    for n, (tipo, q) in enumerate(plan, 1):
        origen.append([n, tipo, q])
        if tipo == "foto":
            c, r = q.split()
            for f in sorted(FOTOS.glob(f"{c}_r{int(r):02d}_*.png")):
                shutil.copy(f, SALIDA / f"z1_r{n:02d}_{f.stem[-1]}.png")
            continue
        s = [(*formas[rng.integers(len(formas))], *puntos[rng.integers(len(puntos))]) for _ in range(SIGNOS)]
        z, xs = rd.renglon(s, q, rng)
        lisa = lisas[n % 2]
        for k, h in enumerate(rd.hojas(rd.foto(z, (lisa, lisa.shape[1]), rng)), 1):
            h.save(SALIDA / f"z1_r{n:02d}_{k}.png")
        solucion += [["z1", n, i, x, *v, 0, ""] for i, (x, v) in enumerate(zip(xs, s), 1)]
    guardar(RES / "prueba_lectores_solucion.csv", CAB, solucion)
    guardar(RES / "prueba_lectores_origen.csv", ["renglon", "origen", "desgaste_o_cara"], origen)
    pred = {
        "prueba": 22, "semilla": SEED,
        "medida_principal": "parte de los signos con la forma (cuerpo y cola) mal leída, no vista o de más, en nueve renglones dibujados de solución conocida",
        "predicciones": {
            "P1": "cada lector se equivoca en el 15 % o menos de los signos",
            "P2": "de los signos en que coinciden los dos, está mal el 5 % o menos",
            "P3": "donde además nadie duda, está mal el 2 % o menos",
            "P4": "la dificultad se parece a la real: los dos lectores coinciden entre el 80 y el 95 % en los dibujados (en las once caras, el 89 %)",
        },
        "que_la_refutaria": "más de un 15 % de errores por lector o más de un 5 % en lo coincidente: habría que revisar las pruebas 16, 18 y 19",
        "limite_conocido": "los dibujos siguen el protocolo al pie de la letra, y los signos reales no siempre; una forma real mal definida en el protocolo no se detecta aquí",
        "cambio_sobre_lo_preparado": "signos dibujados en vez de recortados: la solución de un recorte vendría de los mismos lectores",
        "ya_visto": "tres muestras de dibujo hechas para ajustar la fuerza del trazo; ninguna lectura",
    }
    (RES / "prueba_lectores_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(solucion), "signos dibujados;", origen)


def con_solucion(lec, sol):
    """{(renglón, índice en la lectura): signo de la solución o None}, y signos de la solución que no se vieron."""
    casa, sin = {}, []
    for r in sorted(sol):
        for i, j in emparejar(lec.get(r, []), sol[r]):
            if i is None:
                sin.append(sol[r][j])
            else:
                casa[r, i] = None if j is None else sol[r][j]
    return casa, sin


def comprobar():
    f = MEDIDAS[FORMA]
    origen = {int(o["renglon"]): (o["origen"], o["desgaste_o_cara"]) for o in csv.DictReader((RES / "prueba_lectores_origen.csv").open(encoding="utf-8"))}
    sol = leer(RES / "prueba_lectores_solucion.csv", "z1")
    L = [leer(RES / f"prueba_lectores_z1_pasada{p}.csv", "z1", TODOS) for p in (1, 2)]
    filas, conf = [], {}
    grupos = {"los nueve": sorted(sol), **{f"desgaste {g}": [r for r in sorted(sol) if origen[r][1] == str(g)] for g in GRADOS}}
    ver = {}
    for g, rs in grupos.items():
        S = {r: sol[r] for r in rs}
        for p, lec in enumerate(L, 1):
            casa, sin = con_solucion(lec, S)
            n = len(casa) + len(sin)
            mal = sum(v is None or f(v) != f(lec[r][i]) for (r, i), v in casa.items()) + len(sin)
            pun = sum(v is not None and MEDIDAS["puntos"](v) != MEDIDAS["puntos"](lec[r][i]) for (r, i), v in casa.items())
            filas.append([g, f"lector {p}", n, mal, round(mal / n, 3), len(sin), sum(v is None for v in casa.values()), round(pun / len(casa), 3)])
            if g == "los nueve":
                ver[f"error_lector_{p}"] = round(mal / n, 3)
                for (r, i), v in casa.items():
                    if v is None or f(v) != f(lec[r][i]):
                        k = ("nada" if v is None else ".".join(f(v)), ".".join(f(lec[r][i])))
                        conf[k] = conf.get(k, 0) + 1
                for v in sin:
                    conf[".".join(f(v)), "nada"] = conf.get((".".join(f(v)), "nada"), 0) + 1
        casa, _ = con_solucion(L[0], S)
        for nombre, exige in (("los dos coinciden", False), ("coinciden y nadie duda", True)):
            n = mal = 0
            for r in rs:
                for i, j in emparejar(L[0].get(r, []), L[1].get(r, [])):
                    if i is None or j is None:
                        continue
                    a, b = L[0][r][i], L[1][r][j]
                    if f(a) == f(b) and not (exige and (a["duda"] or b["duda"])):
                        n += 1
                        mal += casa[r, i] is None or f(casa[r, i]) != f(a)
            filas.append([g, nombre, n, mal, round(mal / max(n, 1), 3), "", "", ""])
            if g == "los nueve":
                ver["error_coinciden" + ("_sin_duda" if exige else "")] = round(mal / n, 3)
        ac = acuerdo(*({r: q.get(r, []) for r in rs} for q in L))[1][FORMA]
        filas.append([g, "acuerdo entre los dos", "", "", round(ac, 3), "", "", ""])
        if g == "los nueve":
            ver["acuerdo"] = round(ac, 3)
    for r, (tipo, q) in origen.items():
        if tipo == "foto":
            c, k = q.split()
            ac = [acuerdo({r: lec.get(r, [])}, {r: lecturas(c, p)[int(k)]})[1][FORMA] for lec in L for p in (1, 2)]
            filas.append([f"foto, {q}", "acuerdo con las lecturas de antes", len(L[0].get(r, [])), "", round(float(np.mean(ac)), 3), "", "", ""])
    guardar(RES / "prueba_lectores.csv", ["renglones", "quien", "signos", "mal", "parte", "no_vistos", "de_mas", "puntos_mal"], filas)
    guardar(RES / "prueba_lectores_confusiones.csv", ["dibujado", "leido", "veces"], [[*k, v] for k, v in sorted(conf.items(), key=lambda t: (-t[1], t[0]))])
    ver |= {"P1": max(ver["error_lector_1"], ver["error_lector_2"]) <= .15, "P2": ver["error_coinciden"] <= .05,
            "P3": ver["error_coinciden_sin_duda"] <= .02, "P4": .80 <= ver["acuerdo"] <= .95}
    (RES / "prueba_lectores_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for q in filas:
        print(*q, sep=" | ")
    print(sorted(conf.items(), key=lambda t: -t[1])[:12])
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
