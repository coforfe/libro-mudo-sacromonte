"""Prueba 78: ¿cambia el dibujo de los signos entre las láminas?

Uso:
  python3 -I analisis/prueba_dibujo.py . calibrar     # solo dibujos barajados entre caras y con cambios fingidos
  python3 -I analisis/prueba_dibujo.py . comprobar

La prueba 76 mide el espacio; esta, el dibujo. Alrededor de cada signo visto por las dos lecturas se recorta la foto y se busca el trazo, más oscuro que el plomo de al lado. Se mide hasta dónde sube sobre la línea,
lo ancho que es, lo grueso del trazo y lo inclinado que está. Cada foto tiene su tamaño y su luz: por eso solo se compara cada forma con las demás de su mismo renglón. Si cambió la mano, unas formas
serán más altas o más anchas respecto a las otras en unas láminas que en otras. El azar reparte los renglones entre las caras.
"""
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

SEED = 20270078
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import csv  # noqa: E402
import prueba_ajuste_espacio as aju  # noqa: E402
from secuencias import CARAS, NUEVOS  # noqa: E402
from transcripcion import CUERPOS, guardar, leer, pares_por_renglon  # noqa: E402

RES, BASE, VECES, ENSAYOS, MINIMO = ROOT / "resultados", "prueba_dibujo", 2000, 200, 40
MEDIDAS = ("alto", "ancho", "grueso", "inclinación")
CAMBIOS = (0, .05, .10, .20)
ARRIBA, ABAJO = 62, 46      # como en recortar_renglones.py


def dibujos(c):
    """[(cara, renglón, cuerpo, cuatro medidas)] de una cara."""
    im = Image.open(ROOT / "datos/raw/figshare/XVII" / aju.FOTOS[c]).convert("L")
    k = im.width / 1500
    suave, fondo = (np.asarray(im.filter(ImageFilter.GaussianBlur(r * k)), float) for r in (0.7, 25))
    gris, out = Image.fromarray(np.clip(128 + 1.3 * (suave - fondo), 0, 255).astype(np.uint8)), []
    lineas = {int(r["renglon"]): [float(r[q]) * k for q in ("x_izq", "y_izq", "x_der", "y_der")] for r in csv.DictReader((ROOT / "analisis/renglones.csv").open()) if r["cara"] == c}
    a, b = (leer(RES / f"{CARAS[c]}_{c}_pasada{p}.csv", c, CUERPOS + NUEVOS) for p in (1, 2))
    for r, ps in pares_por_renglon(a, b).items():
        x0, y0, x1, y1 = lineas[r]
        ang = math.atan2(y1 - y0, x1 - x0)
        co, s, arriba = math.cos(ang), math.sin(ang), ARRIBA * k
        tira = np.asarray(gris.transform((int(math.hypot(x1 - x0, y1 - y0)), int((ARRIBA + ABAJO) * k)), Image.AFFINE, (co, -s, x0 + s * arriba, s, co, y0 - co * arriba), Image.BICUBIC), float)
        # Trazo: lo que baja de la luz corriente del plomo en este renglón
        T = np.clip(np.median(tira) - 1.0 * tira.std() - tira, 0, None)
        xs = [np.mean([q["x"] for q in p if q]) for p in ps]
        paso = float(np.median(np.diff(xs)))
        for j, (u, v) in enumerate(ps):
            if not (u and v and u["cuerpo"] == v["cuerpo"]):
                continue
            i0 = max(xs[j] - 0.75 * paso, (xs[j] + xs[j - 1]) / 2 if j else 0)
            i1 = min(xs[j] + 0.75 * paso, (xs[j] + xs[j + 1]) / 2 if j + 1 < len(ps) else tira.shape[1])
            # Solo el cuerpo: desde un poco por encima de la línea grabada hasta algo menos que el borde de arriba
            t = T[int(6 * k):int((ARRIBA - 5) * k), int(i0):int(i1)]
            if t.shape[1] < 6 or t.sum() < 1:
                continue
            fil, col = t.sum(1), t.sum(0)
            y, x = np.arange(len(fil)), np.arange(len(col))
            my, mx = (fil * y).sum() / t.sum(), (col * x).sum() / t.sum()
            sx, sy = math.sqrt((col * (x - mx) ** 2).sum() / t.sum()), math.sqrt((fil * (y - my) ** 2).sum() / t.sum())
            alto = (len(fil) - my) / k
            borde = np.abs(np.diff((t > 0).astype(int), axis=1)).sum() + np.abs(np.diff((t > 0).astype(int), axis=0)).sum()
            incl = float((t * np.outer(y - my, x - mx)).sum() / t.sum() / (sx * sy + 1e-6))
            out.append((c, r, u["cuerpo"], math.log(alto + 1), math.log(sx / k + 1), math.log((t > 0).sum() / max(borde, 1) / k), incl))
    return out


def datos():
    with ProcessPoolExecutor(6) as ex:
        D = [f for c in ex.map(dibujos, sorted(aju.FOTOS)) for f in c]
    rs = sorted({f[:2] for f in D})
    n = {q: k for k, q in enumerate(rs)}
    cods, m = np.unique([f[2] for f in D], return_counts=True)
    ok = [str(c) for c in cods[m >= MINIMO]]
    D = [f for f in D if f[2] in ok]
    Y = np.array([f[3:] for f in D])
    return [q[0] for q in rs], np.array([n[f[:2]] for f in D]), np.array([ok.index(f[2]) for f in D]), Y, ok


def restos(i, A, Y, k):
    """Lo que queda de cada medida al quitar la media de su renglón y lo propio de su forma, en desviaciones típicas; y qué parte explica la forma."""
    nr, E, parte = i.max() + 1, [], []
    D = np.eye(k)[A]
    n = np.maximum(np.bincount(i, minlength=nr), 1)

    def centrar(v):
        return v - (np.stack([np.bincount(i, q, nr) for q in v.T], 1) / n[:, None])[i]
    D = centrar(D)
    for q in range(Y.shape[1]):
        y = centrar(Y[:, q:q + 1])[:, 0]
        e = y - D @ np.linalg.solve(D.T @ D + np.eye(k), D.T @ y)
        parte.append(1 - e.var() / y.var())
        E.append(np.clip(e / e.std(), -4, 4))
    return np.array(E).T, parte


def medir(grupo, i, A, E, k, rng, veces):
    """[(z, p)] por medida y, al final, de todas juntas."""
    g0, nr = np.unique(grupo, return_inverse=True)[1], len(grupo)
    S, N = np.zeros((nr, k, E.shape[1])), np.zeros((nr, k))
    np.add.at(S, (i, A), E), np.add.at(N, (i, A), 1)

    def nota(g):
        G = np.eye(g0.max() + 1)[g].T
        s = np.einsum("gr,rkm->gkm", G, S)
        return (s ** 2 / ((G @ N)[:, :, None] + 3)).sum((0, 1))
    real, nulo = nota(g0), np.array([nota(rng.permutation(g0)) for _ in range(veces)])
    m, s = nulo.mean(0), nulo.std(0)
    zr, zn = (real - m) / s, (nulo - m) / s
    zr, zn = np.append(zr, zr.sum() / 2), np.column_stack([zn, zn.sum(1) / 2])
    return [(float(a), float((1 + (b >= a).sum()) / (veces + 1))) for a, b in zip(zr, zn.T)]


def control(t):
    """Los renglones se reparten al azar entre las caras; después, en tres láminas, otra mano hace unas formas más altas y anchas que otras."""
    (cara, i, A, Y, ok), cambio, v = t
    rng, k = np.random.default_rng([SEED, int(100 * cambio), v]), len(ok)
    nueva = [cara[q] for q in rng.permutation(len(cara))]
    otra = set(rng.permutation(list("345678"))[:3].tolist())
    es = np.array([nueva[q][0] in otra for q in i])
    f = rng.normal(0, 1, (k, Y.shape[1])) * cambio
    E, _ = restos(i, A, Y + es[:, None] * f[A], k)
    return [p for _, p in medir([c[0] for c in nueva], i, A, E, k, rng, 200)]


def calibrar():
    d = datos()
    _, parte = restos(*d[1:4], len(d[4]))
    with ProcessPoolExecutor(5) as ex:
        X = np.array(list(ex.map(control, [(d, c, v) for c in CAMBIOS for v in range(ENSAYOS)], chunksize=10))).reshape(len(CAMBIOS), ENSAYOS, -1)
    filas = [["una sola mano" if c == 0 else f"otra mano en tres láminas, con un {round(100 * c)} % de diferencia en cada forma", *(round(float((X[j, :, q] <= .05).mean()), 2) for q in range(X.shape[2]))] for j, c in enumerate(CAMBIOS)]
    filas.append(["parte de la medida que explica la forma del signo", *(round(float(p), 2) for p in parte), ""])
    guardar(RES / f"{BASE}_calibracion.csv", ["control", *(f"se detecta en: {m}" for m in MEDIDAS), "se detecta en las cuatro juntas"], filas)
    print(len(d[1]), "signos;", d[4])
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 78, "semilla": SEED, "signos": len(d[1]), "cuerpos": d[4],
        "medida_principal": "cuánto cambia el dibujo de cada forma, respecto a las demás de su renglón, entre las láminas 3 a 5 y las 6 a 8, con las cuatro medidas juntas",
        "detectado_en_controles": {f[0]: f[1:] for f in filas},
        "predicciones": {
            "P1": "el dibujo cambia entre las láminas 3 a 5 y las 6 a 8: p de 0.05 o menos con las cuatro medidas juntas",
            "P2": "de las diez maneras de partir las seis láminas en tres y tres, esa es la que más separa",
            "P3": "dentro de cada mitad no se ve cambio entre láminas: p de más de 0.05 en las dos",
        },
        "que_la_refutaria": "que el dibujo cambie tanto dentro de cada mitad como entre las dos",
        "limite_conocido": "cada foto tiene su luz, y un trazo puede verse más o menos según por dónde venga: comparar solo dentro del renglón lo reduce, pero no lo quita",
        "ya_visto": "la prueba 76, con el espacio; ninguna medida del dibujo por láminas",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    from itertools import combinations
    cara, i, A, Y, ok = datos()
    k, filas = len(ok), []
    E, _ = restos(i, A, Y, k)

    def uno(n, grupo, q=None):
        q = np.ones(len(cara), bool) if q is None else q
        de = np.cumsum(q) - 1
        m = q[i]
        r = medir([g for g, s in zip(grupo, q) if s], de[i[m]], A[m], E[m], k, np.random.default_rng(SEED), VECES)
        filas.append([n, *(x for z, p in r for x in (round(z, 2), round(p, 4)))])
        print(*filas[-1], sep=" | ")
        return r[-1]
    h = np.array([c[0] in "345" for c in cara])
    a = uno("láminas 3 a 5 frente a 6 a 8", h)
    otras = [uno("láminas 3, " + ", ".join(g) + " frente a las demás", [c[0] in ("3", *g) for c in cara])[0] for g in combinations("45678", 2) if g != ("4", "5")]
    b = uno("solo láminas 3, 4 y 5", [c[0] for c in cara], h)
    c = uno("solo láminas 6, 7 y 8", [c[0] for c in cara], ~h)
    # Las dos caras de una misma lámina: mismo plomo, distinta foto
    uno("las dos caras de cada lámina: a frente a b", [c[1] for c in cara])
    guardar(RES / f"{BASE}.csv", ["comparación", *(f"{q} {m}" for m in (*MEDIDAS, "las cuatro juntas") for q in ("z", "p"))], filas)
    ver = {"P1": a[1] <= .05, "P2": a[0] > max(otras), "P3": b[1] > .05 and c[1] > .05}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
