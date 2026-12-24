"""Prueba 61: ¿se apretaban o ensanchaban los signos para no partir palabras?

Uso:
  python3 -I analisis/prueba_ajuste_espacio.py . calibrar     # espacio entre signos y largos de palabra simulados
  python3 -I analisis/prueba_ajuste_espacio.py . comprobar

Quien no parte palabras deja al final del renglón un sobrante muy distinto de uno a otro, salvo que ajuste el espacio entre signos. Se miran dos huellas: si el espacio medio cambia de un
renglón a otro (en los renglones apretados lo estarán sus dos mitades), y cuánto varía el sitio sobrante, contado en signos, frente al que dejaría copiar palabras
enteras sin ajustar nada. El espacio se mide entre signos vecinos vistos por las dos lecturas, descontando lo que suele ocupar cada forma.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SEED = 20270061
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import ajustados  # noqa: E402
import prueba_huecos as hue  # noqa: E402
import receta_enteras  # noqa: E402
from claves import _arabe, _latin  # noqa: E402
from secuencias import CARAS, NUEVOS  # noqa: E402
from transcripcion import CUERPOS, guardar, leer, palabras_castellano, pares_por_renglon  # noqa: E402

RES, BASE, VECES, ENSAYOS = ROOT / "resultados", "prueba_ajuste_espacio", 5000, 400
FOTOS = {**hue.FOTOS, "3b": "XVII 3b = 7b.jpg", "8a": "XVII 8a = 3r.jpg", "4a": "XVII 4a =III 6a.jpg", "5a": "XVII 5a = 5r.jpg"}
AJUSTES = (0, 0.03, 0.06, 0.10)


def renglones():
    """Por renglón: cara, posiciones y formas de los signos que ven las dos lecturas, y anchura de la lámina, todo en anchuras de la foto."""
    lineas = {(r["cara"], int(r["renglon"])): [float(r[k]) for k in ("x_izq", "y_izq", "x_der", "y_der")] for r in csv.DictReader((ROOT / "analisis/renglones.csv").open())}
    out = []
    for c in sorted(FOTOS):
        im = Image.open(ROOT / "datos/raw/figshare/XVII" / FOTOS[c]).convert("L")
        k, foto = im.width / 1500, np.asarray(im)
        a, b = (leer(RES / f"{CARAS[c]}_{c}_pasada{p}.csv", c, CUERPOS + NUEVOS) for p in (1, 2))
        for r, ps in pares_por_renglon(a, b).items():
            x0, y0, x1, y1 = (v * k for v in lineas[c, r])
            xs = np.arange(im.width)
            ys = np.clip((y0 + (y1 - y0) / (x1 - x0) * (xs - x0)).astype(int), 0, im.height - 1)
            dentro = np.where(foto[ys, xs] > 60)[0]
            out.append({"cara": c, "renglon": r, "n": len(ps), "ancho": float(dentro[-1] - dentro[0]) / im.width, "de": min(q["x"] for z in ps for q in z if q) / im.width, "a": max(q["x"] for z in ps for q in z if q) / im.width,
                        "x": [((x["x"] + y["x"]) / 2 / im.width if x and y else None) for x, y in ps], "cod": [x["cuerpo"] if x and y else None for x, y in ps]})
    return out


def espacios(rs):
    """(cara, renglón, lugar de 0 a 1, resto): logaritmo del espacio entre vecinos, quitando lo que suele ocupar cada forma en esa cara."""
    cods, caras = sorted({c for r in rs for c in r["cod"] if c}), sorted({r["cara"] for r in rs})
    A, y, de = [], [], []
    for i, r in enumerate(rs):
        for j in range(r["n"] - 1):
            if r["x"][j] is None or r["x"][j + 1] is None or r["x"][j + 1] - r["x"][j] < 0.004:
                continue
            v = np.zeros(2 * len(cods) + len(caras))
            v[cods.index(r["cod"][j])] = v[len(cods) + cods.index(r["cod"][j + 1])] = v[2 * len(cods) + caras.index(r["cara"])] = 1
            A.append(v), y.append(np.log(r["x"][j + 1] - r["x"][j])), de.append((i, j / max(r["n"] - 2, 1)))
    A, y = np.array(A), np.array(y)
    e = y - A @ np.linalg.solve(A.T @ A + np.eye(A.shape[1]), A.T @ y)
    return np.array([d[0] for d in de]), np.array([d[1] for d in de]), e


def mitades(rs, i, u, e, rng, veces=VECES):
    """Correlación entre las dos mitades de cada renglón, quitando la media de su cara, y p frente a emparejar mitades de renglones distintos de la misma cara."""
    cara, M = np.array([r["cara"] for r in rs]), np.full((len(rs), 2), np.nan)
    for q in range(len(rs)):
        for h in (0, 1):
            s = e[(i == q) & ((u >= 0.5) == bool(h))]
            if len(s) >= 4:
                M[q, h] = s.mean()
    b = ~np.isnan(M).any(1)
    M, c = M[b], cara[b]
    for k in np.unique(c):
        M[c == k] -= M[c == k].mean(0)
    real, nulo = float((M[:, 0] * M[:, 1]).mean()), np.zeros(veces)
    for v in range(veces):
        nulo[v] = (M[:, 0] * M[np.lexsort((rng.random(len(c)), c)), 1]).mean() if (np.diff(np.searchsorted(np.unique(c), c)) >= 0).all() else np.nan
    # Parte de lo que varía el espacio de un renglón a otro que comparten sus dos mitades, como desviación del ancho
    return float(np.corrcoef(M.T)[0, 1]), float(np.sqrt(max(real, 0))), float((1 + (nulo >= real - 1e-15).sum()) / (veces + 1))


def sobrante(rs):
    """Sitio libre de cada renglón (los dos lados), en signos de ancho medio de su cara, quitando la media de la cara."""
    paso = {c: np.median([(r["x"][j + 1] - r["x"][j]) for r in rs if r["cara"] == c for j in range(r["n"] - 1) if r["x"][j] is not None and r["x"][j + 1] is not None]) for c in {r["cara"] for r in rs}}
    s = []
    for r in rs:
        s.append((r["ancho"] - (r["a"] - r["de"])) / paso[r["cara"]])      # del primer al último signo que ve cualquiera de las lecturas
    s, c = np.array(s), np.array([r["cara"] for r in rs])
    for k in np.unique(c):
        s[c == k] -= s[c == k].mean()
    return float(s.std())


def simular(palabras, rs, resto, rng, enteras=True):
    """Desviación del sitio sobrante al copiar palabras de esos largos hasta que no cabe otra, con signos de anchura desigual y sin ajustar nada."""
    w, s, falta = iter(palabras), [], None
    for r in rs:
        libre, sitio = r["n"] + 1.0, 0.0
        while True:
            n = falta if falta is not None else next(w) if enteras else 1
            falta = None
            a = np.exp(resto[rng.integers(0, len(resto), n)]).sum() if enteras else np.exp(resto[rng.integers(0, len(resto))])
            if sitio + a > libre:
                falta = n if enteras else None
                break
            sitio += a
        s.append(libre - sitio)
    s, c = np.array(s), np.array([r["cara"] for r in rs])
    for k in np.unique(c):
        s[c == k] -= s[c == k].mean()
    return float(s.std())


def largos_de(i, rng, d, A):
    """Largos de palabra de un texto real (tres de cada cuatro) o de la receta."""
    if i % 4 == 3:
        _, p, _ = ajustados.pr.datos(d)
        return [len(w) for c in receta_enteras.palabras(A[i % len(A)], [6000], p, rng) for w in c]
    if not hasattr(largos_de, "T"):
        largos_de.T = [_arabe(ROOT, "openiti_ar_ibnbattuta_rihla.txt"), palabras_castellano(ROOT), _latin(ROOT, "pg218_latin_caesar.txt")]
    P = largos_de.T[i % 4]
    j = int(rng.integers(0, len(P) - 6000))
    return [len(w) for w in P[j:j + 6000]]


def calibrar():
    rng, rs = np.random.default_rng(SEED), renglones()
    i, u, e = espacios(rs)
    filas = []
    for a in AJUSTES:
        P = []
        for _ in range(ENSAYOS // 2):
            # Restos barajados dentro de cada cara, y cada renglón apretado o ensanchado por igual
            cara, f = np.array([rs[q]["cara"] for q in i]), e.copy()
            for c in np.unique(cara):
                f[cara == c] = rng.permutation(f[cara == c])
            f += a * rng.normal(size=len(rs))[i]
            P.append(mitades(rs, i, u, f, rng, 300)[2] <= .05)
        filas.append([f"renglones con un {round(100 * a)} % de ajuste", ENSAYOS // 2, round(float(np.mean(P)), 2), "se detecta"])
        print(*filas[-1], sep=" | ")
    d, A = ajustados.pr.libro(), ajustados.ajustes()[0]
    S = {n: np.array([simular(largos_de(q, rng, d, A), rs, e, rng, n) for q in range(ENSAYOS)]) for n in (True, False)}
    tipo = np.arange(ENSAYOS) % 4
    for n, t in ((True, "palabras enteras, sin ajustar"), (False, "partiendo palabras, sin ajustar")):
        for k, l in enumerate(("árabe", "castellano", "latín", "receta")):
            x = S[n][tipo == k]
            filas.append([f"{t}: {l}", len(x), " a ".join(f"{v:.2f}" for v in np.percentile(x, [5, 50, 95])), "desviación del sobrante, en signos"])
            print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}_simulado.csv", ["caso", *("árabe", "castellano", "latín", "receta")], [[t, *(round(float(v), 4) for v in f)] for n, t in ((True, "enteras"), (False, "partidas")) for f in S[n].reshape(-1, 4)])
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "casos", "valor", "que es"], filas)
    pred = {
        "prueba": 61, "semilla": SEED, "renglones": len(rs),
        "medida_principal": "si las dos mitades de un renglón están igual de apretadas, frente a mitades de renglones distintos de la misma cara; y cuánto varía el sitio sobrante",
        "controles": {f[0]: f[2] for f in filas},
        "predicciones": {
            "P1": "las dos mitades de cada renglón van igual de apretadas: p de 0.05 o menos",
            "P2": "el sitio sobrante varía menos que en el 95 % de los renglones simulados con palabras enteras y sin ajustar, en las cuatro clases de texto",
            "P3": "varía más que en la mitad de los simulados partiendo palabras",
        },
        "que_la_refutaria": "que el espacio no cambie de un renglón a otro, o que el sobrante varíe tanto como sin ajustar",
        "limite_conocido": "la forma ovalada de la lámina hace que los renglones de arriba y abajo sean más cortos, y podrían ir más apretados por eso; los largos de palabra del libro no se conocen",
        "ya_visto": "las pruebas 10 y 52: el hueco de cada lado es de un 5 % del renglón, algo más de un signo; no cuánto varía en signos ni el espacio por renglón",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    rng, rs = np.random.default_rng(SEED), renglones()
    i, u, e = espacios(rs)
    r, sd, p = mitades(rs, i, u, e, rng)
    with (RES / f"{BASE}_simulado.csv").open(encoding="utf-8") as h:
        F = list(csv.DictReader(h))
    S = {t: {l: np.array([float(f[l]) for f in F if f["caso"] == t]) for l in ("árabe", "castellano", "latín", "receta")} for t in ("enteras", "partidas")}
    s = sobrante(rs)
    filas = [["espacios entre signos vecinos", len(e)], ["correlación entre las dos mitades de un renglón", round(r, 3)], ["p", round(p, 4)], ["cambio de espacio de un renglón a otro (desviación)", round(sd, 3)], ["desviación del sitio sobrante, en signos", round(s, 2)]]
    filas += [[f"simulados con palabras {t} que varían menos: {l}", round(float((x <= s).mean()), 3)] for t, q in S.items() for l, x in q.items()]
    # Sin el primer y el último renglón de cada cara, los más cortos
    m = [q for q, r_ in enumerate(rs) if r_["renglon"] not in (min(x["renglon"] for x in rs if x["cara"] == r_["cara"]), max(x["renglon"] for x in rs if x["cara"] == r_["cara"]))]
    w = [rs[q] for q in m]
    r2, sd2, p2 = mitades(w, *espacios(w), rng)
    filas += [["sin el primer y el último renglón: correlación", round(r2, 3)], ["sin el primer y el último renglón: p", round(p2, 4)], ["sin el primer y el último renglón: desviación del sobrante", round(sobrante(w), 2)]]
    guardar(RES / f"{BASE}.csv", ["medida", "valor"], filas)
    ver = {"P1": p <= .05, "P2": all(bool((x <= s).mean() <= .05) for x in S["enteras"].values()), "P3": all(bool((x <= s).mean() > .5) for x in S["partidas"].values())}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
