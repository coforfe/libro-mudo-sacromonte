"""Prueba 40: ¿es falta de sitio lo que pasa en el borde derecho del renglón?

Uso:
  python3 -I analisis/prueba_sitio.py . calibrar     # mide el sitio y simula; no mira qué signos hay en el borde
  python3 -I analisis/prueba_sitio.py . comprobar

La prueba 34 vio que la cola P, un pie hacia la derecha, falta casi siempre en el último signo. Aquí se mide en las fotos cuánto queda hasta el borde de la
lámina y cuánto ocupa ese pie dentro del renglón. Si es falta de sitio, el pie saldrá con normalidad en los renglones donde cabe de sobra.
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

SEED = 20270040
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_caras_iguales as pi  # noqa: E402
from secuencias import CARAS, NUEVOS  # noqa: E402
from transcripcion import CUERPOS, guardar, leer  # noqa: E402

RES, BASE, VECES, OSCURO = ROOT / "resultados", "prueba_sitio", 20000, 40
# Mismos nombres de foto que en recortar_renglones.py
FOTOS = eval("{" + (ROOT / "analisis/recortar_renglones.py").read_text(encoding="utf-8").split("FOTOS = {")[1].split("}")[0] + "}")
HACIA_DERECHA = ("P", "D", "B")


def bordes():
    """{(cara, renglón): x del borde derecho de la lámina}, en la misma escala que las lecturas. El fondo de las fotos es negro."""
    out = {}
    with (ROOT / "analisis/renglones.csv").open(encoding="utf-8") as h:
        R = list(csv.DictReader(h))
    for cara in CARAS:
        im = Image.open(ROOT / "datos/raw/figshare/XVII" / FOTOS[cara]).convert("L").filter(ImageFilter.GaussianBlur(4))
        A = np.asarray(im)
        k = im.width / 1500
        for r in R:
            if r["cara"] != cara:
                continue
            x0, y0, x1, y1 = (float(r[c]) * k for c in ("x_izq", "y_izq", "x_der", "y_der"))
            ang, largo = math.atan2(y1 - y0, x1 - x0), math.hypot(x1 - x0, y1 - y0)
            # Desde el centro hacia fuera: primer punto con 15 píxeles oscuros seguidos, a la altura de la línea y algo por debajo, donde va el pie
            sale = []
            for baja in (0, 20):
                u = np.arange(int(largo / 2), int(largo / 2) + A.shape[1])
                xs = (x0 + u * math.cos(ang) - baja * math.sin(ang)).astype(int)
                ys = (y0 + u * math.sin(ang) + baja * math.cos(ang)).astype(int)
                ok = (xs < A.shape[1]) & (ys < A.shape[0]) & (ys >= 0)
                v = np.where(ok, A[np.clip(ys, 0, A.shape[0] - 1), np.clip(xs, 0, A.shape[1] - 1)], 0) < OSCURO
                corrido = np.convolve(v, np.ones(15), "valid") == 15
                sale.append(u[int(np.argmax(corrido))] if corrido.any() else u[-1])
            out[cara, int(r["renglon"])] = float(min(sale))
    return out


def lecturas():
    """Por lectura, renglones con posición y signo."""
    return [{(c, r): s for c in CARAS for r, s in leer(RES / f"{CARAS[c]}_{c}_pasada{p}.csv", c, CUERPOS + NUEVOS).items()} for p in (1, 2)]


def situacion(L, B):
    """Sitio que queda tras el último signo, hueco que hay tras cada cola dentro del renglón, y parte de cada cola sin contar los últimos."""
    sitio = {k: B[k] - L[k][-1]["x"] for k in L}
    tras, n = {}, {}
    for s in L.values():
        for a, b in zip(s, s[1:]):
            tras.setdefault(a["cola"], []).append(b["x"] - a["x"])
            n[a["cola"]] = n.get(a["cola"], 0) + 1
    t = sum(n.values())
    return sitio, tras, {c: v / t for c, v in n.items()}


def calibrar():
    B, filas, ren = bordes(), [], []
    for p, L in enumerate(lecturas(), 1):
        sitio, tras, parte = situacion(L, B)
        cabe = float(np.percentile(tras["P"], 75))
        amplios = sum(v >= cabe for v in sitio.values())
        ren += [[p, *k, round(v)] for k, v in sitio.items()]
        rng, q = np.random.default_rng([SEED, p]), parte["P"]
        # Si solo es falta de sitio, en los renglones amplios la cola P sale con su frecuencia normal
        sale = rng.binomial(amplios, q, VECES)
        filas.append([p, len(sitio), round(float(np.median(sitio_ := list(sitio.values())))), round(min(sitio_)), round(float(np.median(tras["P"]))), round(cabe), amplios, round(q, 3), round(amplios * q, 1),
                      round(float((sale == 0).mean()), 4), int(np.percentile(sale, 5))])
        print(*filas[-1], sep=" | ")
        print({c: (len(v), round(float(np.median(v)))) for c, v in sorted(tras.items())})
    guardar(RES / f"{BASE}_calibracion.csv", ["lectura", "renglones", "sitio_mediano", "sitio_minimo", "hueco_mediano_tras_P", "sitio_que_basta", "renglones_amplios", "parte_de_P_dentro", "esperadas_en_amplios",
                                              "probabilidad_de_ninguna", "minimo_probable"], filas)
    guardar(RES / f"{BASE}_renglones.csv", ["lectura", "cara", "renglon", "pixeles_hasta_el_borde"], ren)
    pred = {
        "prueba": 40, "semilla": SEED,
        "medida_principal": "colas P en el último signo de los renglones amplios (con más sitio que el que hay tras el 75 % de las colas P de dentro), frente a su frecuencia normal",
        "renglones_amplios": [f[6] for f in filas], "esperadas": [f[8] for f in filas],
        "predicciones": {
            "P1": "también faltan donde hay sitio: p de 0.05 o menos en las dos lecturas, así que no es solo falta de sitio",
            "P2": "las otras colas que van hacia la derecha, D y B, no faltan en el borde: salen al menos lo esperado en las dos lecturas",
            "P3": "el sitio no cambia lo que hay en el borde: en la mitad de renglones con menos sitio no hay menos colas P, D y B que en la otra mitad, p de más de 0.05 en las dos lecturas",
        },
        "que_la_refutaria": "que en los renglones amplios la cola P salga con normalidad",
        "limite_conocido": "quien escribe puede dejar de poner el pie por costumbre al acercarse al borde, aunque quepa; son muy pocos casos",
        "ya_visto": "la prueba 34: una sola cola P al final, y D y B no faltan. Al preparar esta se vieron por encima las colas de los últimos signos y una medida menos exacta del sitio: P1 y P2 no son a ciegas",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    B, filas, P = bordes(), [], {"P1": [], "P2": [], "P3": []}
    for p, L in enumerate(lecturas(), 1):
        sitio, tras, parte = situacion(L, B)
        cabe, rng, ult = float(np.percentile(tras["P"], 75)), np.random.default_rng([SEED, 10 + p]), {k: L[k][-1]["cola"] for k in L}
        amplio = [k for k in L if sitio[k] >= cabe]
        n = sum(ult[k] == "P" for k in amplio)
        pv = float((rng.binomial(len(amplio), parte["P"], VECES) <= n).mean())
        filas.append([p, "cola P en renglones amplios", len(amplio), n, round(len(amplio) * parte["P"], 1), round(pv, 4)])
        P["P1"].append(pv <= .05)
        resto = [k for k in L if k not in amplio]
        filas.append([p, "cola P en los demás", len(resto), sum(ult[k] == "P" for k in resto), round(len(resto) * parte["P"], 1), ""])
        db, e = sum(ult[k] in ("D", "B") for k in L), len(L) * (parte["D"] + parte["B"])
        filas.append([p, "colas D y B en todos", len(L), db, round(e, 1), ""])
        P["P2"].append(db >= e)
        s, v = np.array([sitio[k] for k in L]), np.array([ult[k] in HACIA_DERECHA for k in L])
        poco = s < np.median(s)
        dif = v[~poco].mean() - v[poco].mean()
        nulo = np.array([(lambda w: w[~poco].mean() - w[poco].mean())(rng.permutation(v)) for _ in range(VECES)])
        pd = float((nulo >= dif - 1e-9).mean())
        filas += [[p, "colas hacia la derecha, renglones con menos sitio", int(poco.sum()), int(v[poco].sum()), "", ""],
                  [p, "colas hacia la derecha, renglones con más sitio", int((~poco).sum()), int(v[~poco].sum()), "", round(pd, 4)]]
        P["P3"].append(pd > .05)
    guardar(RES / f"{BASE}.csv", ["lectura", "que", "renglones", "hay", "esperadas", "p"], filas)
    ver = {k: all(v) for k, v in P.items()}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
