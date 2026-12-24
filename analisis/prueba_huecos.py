"""Prueba 52: ¿confirman las otras siete caras el indicio de derecha a izquierda de la prueba 10?

Uso:
  python3 -I analisis/prueba_huecos.py . calibrar     # solo huecos simulados, a partir de las cuatro caras de la prueba 10
  python3 -I analisis/prueba_huecos.py . comprobar

En cuatro caras, el hueco entre el borde de la lámina y el primer signo era mayor a la izquierda, como si allí acabaran los renglones. Se mide lo mismo, de la misma manera, en
las siete caras que aquella prueba no miró. Si el hueco viniera de la forma de la lámina, al darle la vuelta cambiaría de lado: por eso se separan caras a y b.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SEED = 20270052
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_receta  # noqa: E402,F401  (añade las once caras a CARAS)
from secuencias import CARAS, NUEVOS  # noqa: E402
from transcripcion import CUERPOS, guardar, leer, pares_por_renglon  # noqa: E402

RES, BASE, VECES, ENSAYOS = ROOT / "resultados", "prueba_huecos", 5000, 1000
FOTOS = {"4b": "XVII 4b = III 6b 220.jpg", "5b": "XVII 5b =5v .jpg", "6a": "XVII 6a = 4r.jpg", "6b": "XVII 6b=4v.jpg", "7a": "XVII 7a = 2v.jpg", "7b": "XVII 7b.jpg", "8b": "XVII 8b = 3v.jpg"}


def huecos():
    """[cara, renglón, hueco izquierdo, hueco derecho] como fracción del ancho de la lámina en ese renglón. Las dos últimas columnas, con el signo más exterior de cualquiera de las lecturas."""
    lineas = {(r["cara"], int(r["renglon"])): [float(r[k]) for k in ("x_izq", "y_izq", "x_der", "y_der")] for r in csv.DictReader((ROOT / "analisis/renglones.csv").open())}
    out = []
    for c, nombre in FOTOS.items():
        im = Image.open(ROOT / "datos/raw/figshare/XVII" / nombre).convert("L")
        k, foto = im.width / 1500, np.asarray(im)
        a, b = (leer(RES / f"{CARAS[c]}_{c}_pasada{p}.csv", c, CUERPOS + NUEVOS) for p in (1, 2))
        for r, ps in pares_por_renglon(a, b).items():
            x0, y0, x1, y1 = (v * k for v in lineas[c, r])
            xs = np.arange(im.width)
            ys = np.clip((y0 + (y1 - y0) / (x1 - x0) * (xs - x0)).astype(int), 0, im.height - 1)
            dentro = np.where(foto[ys, xs] > 60)[0]                # la lámina sobre el fondo negro
            pos = [(x["x"] + y["x"]) / 2 + x0 for x, y in ps if x and y]
            todas = [q["x"] + x0 for p in ps for q in p if q]
            i, d = float(dentro[0]), float(dentro[-1])
            out.append([c, r, *((v / (d - i)) for v in (pos[0] - i, d - pos[-1], min(todas) - i, d - max(todas))), (d - i) / im.width])
    return out


def medir(izq, der, rng, veces=VECES):
    """[(diferencia de medias, p), (diferencia de desviaciones, p)], de dos colas, cambiando los lados de cada renglón al azar."""
    izq, der = np.asarray(izq), np.asarray(der)
    m = rng.random((veces, len(izq))) < 0.5
    a, b = np.where(m, izq, der), np.where(m, der, izq)
    out = []
    for f in (lambda x: x.mean(-1), lambda x: x.std(-1)):
        v, n = float(f(izq) - f(der)), f(a) - f(b)
        out.append((v, float((1 + (np.abs(n) >= abs(v) - 1e-12).sum()) / (veces + 1))))
    return out


def calibrar():
    rng = np.random.default_rng(SEED)
    with (RES / "prueba_sentido_huecos.csv").open(encoding="utf-8") as h:
        V = np.array([[float(f["hueco_izquierda"]), float(f["hueco_derecha"])] for f in csv.DictReader(h)])
    # Sin el efecto: los mismos huecos con los lados al azar y las medias igualadas
    V = V - V.mean(0) + V.mean()
    n, filas = sum(1 for r in csv.DictReader((ROOT / "analisis/renglones.csv").open()) if r["cara"] in FOTOS), []
    for efecto in (0, 0.01, 0.017, 0.03):
        P = []
        for _ in range(ENSAYOS):
            w = V[rng.integers(0, len(V), n)]
            q = rng.random(n) < .5
            izq, der = np.where(q, w[:, 0], w[:, 1]), np.where(q, w[:, 1], w[:, 0])
            r = medir(izq + 2 * efecto * rng.random(n), der, rng, 500)
            P.append([r[0][1] <= .05 and r[0][0] > 0, r[1][1] <= .05 and r[1][0] > 0])
        filas.append([efecto, ENSAYOS, *np.mean(P, 0).round(3).tolist()])
        print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}_calibracion.csv", ["hueco de más a la izquierda (parte del renglón)", "ensayos", "se detecta que es mayor", "se detecta que es más desigual"], filas)
    pred = {
        "prueba": 52, "semilla": SEED, "renglones": n,
        "medida_principal": "hueco entre el borde de la lámina y el primer signo leído por las dos lecturas, a la izquierda menos a la derecha, en las siete caras que la prueba 10 no miró",
        "detectado_en_controles": {str(f[0]): f[2] for f in filas},
        "predicciones": {
            "P1": "el hueco es mayor a la izquierda: p de 0.05 o menos",
            "P2": "también es más desigual a la izquierda: p de 0.05 o menos",
            "P3": "la diferencia va hacia el mismo lado en las caras a y en las caras b",
        },
        "que_la_refutaria": "que el hueco no sea mayor a la izquierda en las siete caras nuevas",
        "limite_conocido": "los controles casi nunca detectan que un lado sea más desigual, así que P2 dice poco si falla; la luz viene siempre del mismo lado y podría ocultar signos de un borde; con renglones que no parten palabras el sobrante debería ser mayor que el visto en la prueba 10",
        "ya_visto": "la prueba 10, en otras cuatro caras; las fotos de estas siete, durante la transcripción, sin medir los huecos",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    H, filas = huecos(), []
    guardar(RES / f"{BASE}_renglones.csv", ["cara", "renglon", "hueco_izquierda", "hueco_derecha", "hueco_izquierda_cualquier_lectura", "hueco_derecha_cualquier_lectura", "ancho_de_la_lamina"], [[*h[:2], *(round(v, 4) for v in h[2:])] for h in H])
    grupos = [("las siete caras", lambda c: True), ("caras a", lambda c: c[1] == "a"), ("caras b", lambda c: c[1] == "b"), *((c, lambda q, c=c: q == c) for c in FOTOS)]
    R = {}
    for g, dentro in grupos:
        for t, j in (("las dos lecturas", 2), ("cualquier lectura", 4)):
            w = np.array([h[j:j + 2] for h in H if dentro(h[0])])
            v = medir(w[:, 0], w[:, 1], np.random.default_rng([SEED, j]))
            R[g, t] = v
            filas.append([g, t, len(w), round(float(w[:, 0].mean()), 4), round(float(w[:, 1].mean()), 4), *(round(x, 4) for q in v for x in q)])
            print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}.csv", ["caras", "signo del borde según", "renglones", "hueco_izquierda", "hueco_derecha", "diferencia", "p", "diferencia_de_desigualdad", "p_desigualdad"], filas)
    v = R["las siete caras", "las dos lecturas"]
    a, b = (R[g, "las dos lecturas"][0][0] for g in ("caras a", "caras b"))
    ver = {"P1": v[0][0] > 0 and v[0][1] <= .05, "P2": v[1][0] > 0 and v[1][1] <= .05, "P3": a * b > 0}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
