"""Prueba 57: ¿cambian las pruebas antiguas sin los signos ilegibles?

Uso:
  python3 -I analisis/prueba_antiguas.py . calibrar     # quita signos al azar, los mismos que hay ilegibles
  python3 -I analisis/prueba_antiguas.py . comprobar    # quita los ilegibles (XX) y los que no son de ningún código (OT)

Copia el proyecto en una carpeta temporal, cambia allí solo la función que junta las dos lecturas (orden.consenso) y repite la comprobación de cada prueba de la 3 a la 46 que
cuenta los ilegibles. Compara cada predicción (cumplida o no) con la publicada. No escribe en los resultados de las otras pruebas. Los controles de cada prueba no se rehacen.
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SEED = 20270057
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from transcripcion import guardar  # noqa: E402

RES, BASE, SORTEOS = ROOT / "resultados", "prueba_antiguas", 3
PARCHE = '''

_consenso = consenso


def consenso(ra, rb, medida):
    """Copia de la prueba 57: quita los signos ilegibles, o los mismos al azar."""
    import hashlib
    import os
    modo, rs = os.environ.get("LIBROMUDO_QUITAR", "nada"), _consenso(ra, rb, medida)
    Path_ = os.environ.get("LIBROMUDO_USADO")
    def malo(s):
        return s is not None and (s if isinstance(s, str) else s[0]) in ("XX", "OT")
    # Las que piden también los puntos iguales ya quitan los ilegibles por su cuenta
    if Path_ and not medida.startswith("todo") and any(malo(s) for r in rs for s in r):
        open(Path_, "a").close()
    if modo == "ilegibles":
        return [[None if malo(s) else s for s in r] for r in rs]
    if modo != "nada":
        # Depende solo de la cara: al volver a leerla se quitan los mismos
        h = hashlib.sha256(repr([(r, [s["x"] for s in ra[r]]) for r in sorted(ra)]).encode()).digest()
        rng = np.random.default_rng([int(modo), *h[:8]])
        return [[None if rng.random() < 17 / 3047 else s for s in r] for r in rs]
    return rs
'''


def ordenes():
    with (ROOT / "docs/pruebas.csv").open(encoding="utf-8") as h:
        for f in csv.DictReader(h):
            o = next((x.strip() for x in f["orden"].split(";") if x.strip().endswith("comprobar")), None)
            if 3 <= int(f["prueba"]) <= 46 and o:
                yield int(f["prueba"]), o, next(Path(r).name for r in f["prediccion_registrada"].split()).replace("_prediccion", "_veredicto")


def copia(d):
    for q in ("analisis", "resultados"):
        shutil.copytree(ROOT / q, d / q, ignore=shutil.ignore_patterns("__pycache__", "._*"))
    (d / "datos").mkdir()
    for q in ("raw", "referencia", "derivados"):
        (d / "datos" / q).symlink_to(ROOT / "datos" / q)
    p = d / "analisis/orden.py"
    p.write_text(p.read_text(encoding="utf-8") + PARCHE, encoding="utf-8")


def repetir(modo, cuales=None, a_la_vez=3):
    """{prueba: (veredicto, segundos)} de las pruebas que usan la función cambiada."""
    with tempfile.TemporaryDirectory(prefix="libromudo_") as t:
        d = Path(t).resolve()
        copia(d)

        def una(q):
            n, o, v = q
            usado, t0 = d / f"usado_{n}", time.time()
            r = subprocess.run([sys.executable, *o.split()[1:]], cwd=d, capture_output=True, text=True, env={**os.environ, "LIBROMUDO_QUITAR": str(modo), "LIBROMUDO_USADO": str(usado)})
            if r.returncode:
                return n, f"ERROR {r.stderr[-300:]}", 0
            f = d / "resultados" / v
            return n, (json.loads(f.read_text(encoding="utf-8")) if usado.exists() and f.exists() else None), round(time.time() - t0)
        with ThreadPoolExecutor(a_la_vez) as ex:
            return {n: (v, s) for n, v, s in ex.map(una, [q for q in ordenes() if cuales is None or q[0] in cuales]) if v is not None}


def cambios(R, base):
    """[(prueba, predicción)] que ya no dan lo publicado."""
    return [(n, k) for n in sorted(R) for k in sorted(base[n]) if k[0] == "P" and k[1:].isdigit() and R[n][k] != base[n][k]]


def publicados(ns):
    return {n: json.loads((RES / v).read_text(encoding="utf-8")) for n, _, v in ordenes() if n in ns}


def calibrar():
    igual = {n: v for n, (v, s) in repetir("nada").items()}
    base = publicados(igual)
    print("sin quitar nada, cambian:", cambios(igual, base), "| pruebas:", sorted(igual))
    filas = [["ninguno", len(igual), sum(k[0] == "P" and k[1:].isdigit() for v in base.values() for k in v), 0, ""]]
    for i in range(SORTEOS):
        c = cambios({n: v for n, (v, s) in repetir(SEED + i, set(igual)).items()}, base)
        filas.append([f"al azar, sorteo {i + 1}", len(igual), filas[0][2], len(c), " ".join(f"{n}:{k}" for n, k in c)])
        print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}_calibracion.csv", ["signos quitados", "pruebas", "predicciones", "cambian", "cuales"], filas)
    pred = {
        "prueba": 57, "semilla": SEED, "pruebas": sorted(igual), "predicciones_repetidas": filas[0][2],
        "medida_principal": "predicciones de las pruebas 3 a 46 que pasan de cumplirse a no, o al revés, al quitar los 17 signos ilegibles o sin código",
        "cambian_al_quitar_otros_tantos_al_azar": [f[3] for f in filas[1:]],
        "predicciones": {
            "P1": "no cambian más que al quitar otros tantos al azar: como mucho, los del sorteo en que más cambian",
            "P2": "no cambia ninguna de las pruebas de secuencias que se repiten: 7, 9, 28, 33, 39 y 41",
            "P3": "si alguna cambia, es de las que miran el sitio en el renglón: 13, 20, 40 o 42",
        },
        "que_la_refutaria": "que cambien más conclusiones que al quitar signos cualesquiera",
        "limite_conocido": "no se rehacen los controles de cada prueba, hechos con los ilegibles contados; las pruebas que ya no los contaban no se repiten",
        "ya_visto": "las pruebas 44, 45 y 47 a 56 sin ilegibles",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    pred = json.loads((RES / f"{BASE}_prediccion.json").read_text(encoding="utf-8"))
    R = {n: v for n, (v, s) in repetir("ilegibles", set(pred["pruebas"])).items()}
    base = publicados(R)
    c = cambios(R, base)
    guardar(RES / f"{BASE}.csv", ["prueba", "predicciones", "cambian", "cuales"], [[n, sum(k[0] == "P" and k[1:].isdigit() for k in base[n]), sum(a == n for a, _ in c), " ".join(f"{k}: antes {base[n][k]}, ahora {R[n][k]}" for a, k in c if a == n)] for n in sorted(R)])
    ver = {"P1": len(c) <= max(pred["cambian_al_quitar_otros_tantos_al_azar"]), "P2": not {n for n, _ in c} & {7, 9, 28, 33, 39, 41}, "P3": {n for n, _ in c} <= {13, 20, 40, 42}}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(R), "pruebas;", c, ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
