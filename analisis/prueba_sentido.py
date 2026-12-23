"""Prueba 10: ¿en qué sentido se grabó cada renglón?

Uso:
  python3 -I analisis/prueba_sentido.py . calibrar
  python3 -I analisis/prueba_sentido.py . comprobar

Dos huellas físicas del final de un renglón, en 3b, 8a, 4a y 5a: (1) quien graba se queda sin sitio y aprieta los signos; (2) el principio
queda alineado cerca del borde y el final deja un hueco desigual. Se comparan los dos lados de cada renglón.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SEED = 20270010
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from secuencias import CARAS, NUEVOS  # noqa: E402
from transcripcion import CUERPOS, guardar, leer, pares_por_renglon  # noqa: E402

RES = ROOT / "resultados"
LAS4 = ("3b", "8a", "4a", "5a")
FOTOS = {"3b": "XVII 3b = 7b.jpg", "8a": "XVII 8a = 3r.jpg", "4a": "XVII 4a =III 6a.jpg", "5a": "XVII 5a = 5r.jpg"}
VECES, ALFA, ENSAYOS = 5000, 0.01, 200


def renglones():
    """Por renglón: posiciones medias, códigos y bordes de la lámina, en píxeles del recorte."""
    lineas = {(r["cara"], int(r["renglon"])): [float(r[k]) for k in ("x_izq", "y_izq", "x_der", "y_der")]
              for r in csv.DictReader((ROOT / "analisis/renglones.csv").open())}
    out = []
    for c in LAS4:
        im = Image.open(ROOT / "datos/raw/figshare/XVII" / FOTOS[c]).convert("L")
        k, foto = im.width / 1500, np.asarray(im)
        a, b = (leer(RES / f"{CARAS[c]}_{c}_pasada{p}.csv", c, CUERPOS + NUEVOS) for p in (1, 2))
        for r, ps in pares_por_renglon(a, b).items():
            x0, y0, x1, y1 = (v * k for v in lineas[c, r])
            pend = (y1 - y0) / (x1 - x0)
            xs = np.arange(im.width)
            ys = np.clip((y0 + pend * (xs - x0)).astype(int), 0, im.height - 1)
            dentro = np.where(foto[ys, xs] > 60)[0]                # la lámina sobre el fondo negro
            pos = [(x["x"] + y["x"]) / 2 + x0 for x, y in ps if x and y]
            out.append({"cara": c, "renglon": r, "x": np.array(pos), "cod": [x["cuerpo"] for x, y in ps if x and y],
                        "izq": float(dentro[0]), "der": float(dentro[-1])})
    return out


def huecos(rs):
    """Logaritmo de la distancia entre signos vecinos, descontando lo que suele ocupar cada forma. Devuelve por renglón (u, resto)."""
    cods = sorted({c for r in rs for c in r["cod"]})
    n, filas, y, u, l = len(cods), [], [], [], []
    for i, r in enumerate(rs):
        g, medio = np.diff(r["x"]), (r["x"][1:] + r["x"][:-1]) / 2
        for j in range(len(g)):
            v = np.zeros(2 * n)
            v[cods.index(r["cod"][j])], v[n + cods.index(r["cod"][j + 1])] = 1, 1
            filas.append(v)
            y.append(np.log(np.clip(g[j], 15, 250)))
            u.append(2 * (medio[j] - r["izq"]) / (r["der"] - r["izq"]) - 1)
            l.append(i)
    A, y = np.array(filas), np.array(y)
    w = np.linalg.solve(A.T @ A + np.eye(2 * n), A.T @ (y - y.mean()))
    return np.array(u), y - y.mean() - A @ w, np.array(l)


def lados(u, e, l):
    """Por renglón: hueco medio en el quinto derecho menos el izquierdo (negativo = más apretado a la derecha)."""
    out = []
    for i in np.unique(l):
        d, z = e[(l == i) & (u > 0.6)], e[(l == i) & (u < -0.6)]
        if len(d) and len(z):
            out.append(d.mean() - z.mean())
    return np.array(out)


def signos(v, rng, veces=VECES):
    """Prueba de dos colas: cambiar el signo al azar equivale a dar la vuelta al renglón."""
    nulo = (rng.choice([-1, 1], (veces, len(v))) * v).mean(1)
    return float(v.mean()), float((1 + (np.abs(nulo) >= abs(v.mean()) - 1e-12).sum()) / (veces + 1))


def calibrar():
    rng = np.random.default_rng(SEED)
    u, e, l = huecos(renglones())
    filas = []
    for apretar in (0, 0.1, 0.2, 0.3):
        ps = []
        for _ in range(ENSAYOS):
            b = e.copy()
            for i in np.unique(l):
                b[l == i] = rng.permutation(b[l == i])
            b += np.log(1 - apretar) * (u > 0.6)
            ps.append(signos(lados(u, b, l), rng, 500)[1])
        filas.append([apretar, ENSAYOS, round(float(np.mean(np.array(ps) <= ALFA)), 3)])
        print(*filas[-1], sep=" | ")
    guardar(RES / "prueba_sentido_calibracion.csv", ["signos_mas_apretados_al_final", "ensayos", "detectado_p01"], filas)
    pred = {
        "prueba": 10, "semilla": SEED,
        "medida_principal": "distancia entre signos en el quinto derecho menos en el quinto izquierdo de cada renglón, descontando lo que ocupa cada forma",
        "predicciones": {
            "P1": "no se ven signos más apretados en ningún lado: p mayor que 0.01",
            "P2": "el hueco entre el borde y el primer signo es mayor a la izquierda que a la derecha: p de 0.01 o menos",
            "P3": "ese hueco es también más desigual a la izquierda",
        },
        "lectura_fijada_de_antemano": "apretados a la izquierda, o hueco mayor y más desigual a la izquierda, apoya que se grabó de derecha a izquierda; lo contrario, de izquierda a derecha",
        "que_la_refutaria": "ninguna diferencia entre lados, o señales que se contradigan: el sentido seguiría sin saberse",
        "ya_visto": "las fotos, incluidos los huecos a la izquierda de varios renglones de 4a y 5a; ninguna medida",
    }
    (RES / "prueba_sentido_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    rng = np.random.default_rng(SEED)
    rs = renglones()
    v = lados(*huecos(rs))
    ap = signos(v, rng)
    izq = np.array([(r["x"][0] - r["izq"]) / (r["der"] - r["izq"]) for r in rs])
    der = np.array([(r["der"] - r["x"][-1]) / (r["der"] - r["izq"]) for r in rs])
    mg = signos(izq - der, rng)
    cambio = rng.random((VECES, len(rs))) < 0.5
    a, b = np.where(cambio, izq, der), np.where(cambio, der, izq)
    dv = izq.std() - der.std()
    pv = float((1 + (np.abs(a.std(1) - b.std(1)) >= abs(dv) - 1e-12).sum()) / (VECES + 1))
    filas = [["apretamiento, derecha menos izquierda (logaritmo)", len(v), round(ap[0], 3), round(ap[1], 4)],
             ["hueco al borde, izquierda menos derecha (fracción del renglón)", len(rs), round(mg[0], 4), round(mg[1], 4)],
             ["desigualdad del hueco, izquierda menos derecha", len(rs), round(float(dv), 4), round(pv, 4)]]
    for c in LAS4:
        s = [i for i, r in enumerate(rs) if r["cara"] == c]
        filas.append([f"hueco al borde en {c}", len(s), *(round(q, 4) for q in signos((izq - der)[s], rng))])
    guardar(RES / "prueba_sentido.csv", ["medida", "renglones", "valor", "p"], filas)
    guardar(RES / "prueba_sentido_huecos.csv", ["cara", "renglon", "hueco_izquierda", "hueco_derecha"],
            [[r["cara"], r["renglon"], round(float(i), 4), round(float(d), 4)] for r, i, d in zip(rs, izq, der)])
    ver = {"P1": ap[1] > ALFA, "P2": mg[0] > 0 and mg[1] <= ALFA, "P3": bool(dv > 0)}
    (RES / "prueba_sentido_veredicto.json").write_text(json.dumps(ver, indent=1) + "\n", encoding="utf-8")
    print("hueco medio izquierda", izq.mean().round(3), "derecha", der.mean().round(3), "| desviación", izq.std().round(3), der.std().round(3))
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


{"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
