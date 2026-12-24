"""Prueba 64: ¿sigue marcado el borde derecho al releerlo?

Uso:
  python3 -I analisis/prueba_releer_bordes.py . calibrar     # recorta y baraja los trozos
  python3 -I analisis/prueba_releer_bordes.py . comprobar    # con las dos lecturas nuevas hechas

El borde derecho se lee peor (prueba 58) y sus signos preferidos (prueba 50) podrían venir de ahí. Dos lectores nuevos leen trozos de unos cinco signos: el final derecho de los 98
renglones, mezclado con 49 principios izquierdos y 49 trozos del centro, en orden barajado y sin decir de dónde sale cada uno. Los trozos van muy ampliados, con la luz igualada.
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SEED = 20270064
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_ajuste_espacio as aju  # noqa: E402
import prueba_lectura_borde as bor  # noqa: E402
from secuencias import CARAS, NUEVOS  # noqa: E402
from transcripcion import CUERPOS, emparejar, guardar, leer  # noqa: E402

RES, BASE, SALIDA = ROOT / "resultados", "prueba_releer_bordes", ROOT / "datos/derivados/renglones_z4"
SIGNOS, MARGEN, AMPLIA, LADO = 5, 55, 1.6, 1500
SITIOS = ("derecha", "izquierda", "centro")
MAL = (*NUEVOS, "XX", "OT")


def trozos():
    """[(cara, renglón, sitio, desde, hasta)] en píxeles del recorte del renglón, barajados. El centro nunca toca los cinco signos de los bordes."""
    rng, todos = np.random.default_rng(SEED), []
    for c in CARAS:
        for r, ps in bor.lecturas(c).items():
            todos.append((c, r, [np.mean([q["x"] for q in p if q]) for p in ps]))
    out = []
    mitad = set(rng.permutation(len(todos))[:len(todos) // 2].tolist())
    for i, (c, r, x) in enumerate(todos):
        v = {"derecha": x[-SIGNOS:]}
        if i in mitad:
            v["izquierda"] = x[:SIGNOS]
        else:
            a = int(rng.integers(SIGNOS, max(SIGNOS + 1, len(x) - 2 * SIGNOS)))
            v["centro"] = x[a:a + SIGNOS]
        out += [(c, r, s, w[0] - MARGEN, w[-1] + MARGEN) for s, w in v.items()]
    return [out[i] for i in rng.permutation(len(out))]


def calibrar():
    SALIDA.mkdir(parents=True, exist_ok=True)
    lineas = {(q["cara"], int(q["renglon"])): [float(q[k]) for k in ("x_izq", "y_izq", "x_der", "y_der")] for q in csv.DictReader((ROOT / "analisis/renglones.csv").open())}
    grises, T, piezas = {}, trozos(), []
    letra, grande = ImageFont.load_default(20), ImageFont.load_default(34)
    for c in sorted({t[0] for t in T}):
        im = Image.open(ROOT / "datos/raw/figshare/XVII" / aju.FOTOS[c]).convert("L")
        suave, fondo = (np.asarray(im.filter(ImageFilter.GaussianBlur(s)), dtype=float) for s in (1, 40))
        grises[c] = Image.fromarray(np.clip(128 + 1.5 * (suave - fondo), 0, 255).astype(np.uint8))
    for n, (c, r, s, a, b) in enumerate(T, 1):
        im = grises[c]
        k = im.width / 1500
        x0, y0, x1, y1 = (v * k for v in lineas[c, r])
        ang = math.atan2(y1 - y0, x1 - x0)
        co, se, arriba, alto = math.cos(ang), math.sin(ang), 62 * k, int(108 * k)
        ancho = int(b - a)
        # Como en recortar_renglones.py, empezando en «a»
        t = im.transform((ancho, alto), Image.AFFINE, (co, -se, x0 + se * arriba + co * a, se, co, y0 - co * arriba + se * a), Image.BICUBIC)
        w, h = int(ancho * AMPLIA), int(alto * AMPLIA)
        p = Image.new("RGB", (w, h + 76), "white")
        p.paste(t.resize((w, h), Image.BICUBIC), (0, 42))
        d = ImageDraw.Draw(p)
        d.text((4, 0), f"trozo {n}", fill=(0, 0, 160), font=grande)
        for x in range(0, ancho, 50):
            d.line([(x * AMPLIA, h + 42), (x * AMPLIA, h + 52)], fill=(220, 0, 0), width=3)
            d.text((x * AMPLIA + 4, h + 50), str(x), fill=(220, 0, 0), font=letra)
        piezas.append(p)
    # Se colocan en orden, por filas, en hojas de LADO de alto
    ancha = max(LADO, *(p.width for p in piezas))
    hojas, x, y, fila, hoja = 0, 0, 0, 0, None
    for p in piezas:
        if hoja is not None and x + p.width > ancha:
            x, y, fila = 0, y + fila + 20, 0
        if hoja is None or y + p.height > LADO:
            if hoja is not None:
                hoja.save(SALIDA / f"z4_hoja{hojas:02d}.png")
            hoja, hojas, x, y, fila = Image.new("RGB", (ancha, LADO), "white"), hojas + 1, 0, 0, 0
        hoja.paste(p, (x, y))
        x, fila = x + p.width + 24, max(fila, p.height)
    hoja.save(SALIDA / f"z4_hoja{hojas:02d}.png")
    guardar(RES / f"{BASE}_trozos.csv", ["trozo", "cara", "renglon", "sitio", "desde", "hasta"], [[n, c, r, s, round(a, 1), round(b, 1)] for n, (c, r, s, a, b) in enumerate(T, 1)])
    print(len(T), "trozos en", hojas, "hojas,", max(p.width for p in piezas), "de ancho máximo,", {s: sum(t[2] == s for t in T) for s in SITIOS})
    pred = {
        "prueba": 64, "semilla": SEED, "trozos": len(T),
        "medida_principal": "si los signos del último sitio, leídos de nuevo, siguen siendo los que prefiere ese borde (medida de la prueba 50)",
        "predicciones": {
            "P1": "los lectores nuevos también coinciden menos en los dos últimos signos de la derecha que en los trozos del centro: p de 0.05 o menos",
            "P2": "con los últimos signos releídos, el borde derecho no se ve marcado: p de más de 0.05",
            "P3": "donde coinciden los dos lectores nuevos, dan lo mismo que las lecturas antiguas en al menos el 85 % de los últimos signos en que estas coincidían",
        },
        "que_la_refutaria": "que con la lectura nueva el borde siga marcado: no vendría de leer mal",
        "limite_conocido": "los lectores son del mismo tipo que los anteriores y pueden repetir sus errores; al ver el trozo se puede adivinar que es un final si aparece el canto de la lámina",
        "ya_visto": "las pruebas 50, 54 y 58; ninguna lectura de estos trozos",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def forma(s):
    return s["cuerpo"], s["cola"]


def comprobar():
    T = {int(f["trozo"]): f for f in csv.DictReader((RES / f"{BASE}_trozos.csv").open(encoding="utf-8"))}
    L = [leer(RES / f"{BASE}_z4_lector{p}.csv", "z4", CUERPOS + NUEVOS) for p in (1, 2)]
    # Signos de cada trozo según las lecturas antiguas, y lo que da cada lectura nueva en ese sitio
    viejas, casos = {c: bor.lecturas(c) for c in CARAS}, []
    for n, t in T.items():
        ps, a = viejas[t["cara"]][int(t["renglon"])], float(t["desde"])
        v = [(float(np.mean([q["x"] for q in p if q])) - a, p) for p in ps]
        v = [(x, i, p) for i, (x, p) in enumerate(v) if MARGEN - 2 <= x <= float(t["hasta"]) - a - MARGEN + 2]
        guia = [{"x": x, "cuerpo": (p[0] or p[1])["cuerpo"]} for x, _, p in v]
        nuevos = []
        for lec in L:
            s = sorted(lec.get(n, []), key=lambda q: q["x"])
            m = {j: s[i] for i, j in emparejar(s, guia) if i is not None and j is not None}
            nuevos.append(m)
        for j, (_, i, p) in enumerate(v):
            casos.append({"trozo": n, "sitio": t["sitio"], "cara": t["cara"], "renglon": int(t["renglon"]), "indice": i, "del_final": len(ps) - 1 - i, "del_principio": i, "viejo": p, "nuevo": (nuevos[0].get(j), nuevos[1].get(j))})
    igual = lambda p: bool(p[0] and p[1] and forma(p[0]) == forma(p[1]))  # noqa: E731
    grupos = {"dos últimos de la derecha": [q for q in casos if q["sitio"] == "derecha" and q["del_final"] < 2], "dos primeros de la izquierda": [q for q in casos if q["sitio"] == "izquierda" and q["del_principio"] < 2],
              "trozos del centro": [q for q in casos if q["sitio"] == "centro"]}
    rng, filas = np.random.default_rng(SEED), []
    centro = np.array([not igual(q["nuevo"]) for q in grupos["trozos del centro"]])
    ps = {}
    for g, qs in grupos.items():
        x = np.array([not igual(q["nuevo"]) for q in qs])
        junto = np.r_[x, centro]
        nulo = np.array([(lambda z: z[:len(x)].mean() - z[len(x):].mean())(rng.permutation(junto)) for _ in range(5000)])
        ps[g] = float((1 + (nulo >= x.mean() - centro.mean() - 1e-12).sum()) / 5001)
        ambos = [q for q in qs if igual(q["nuevo"]) and igual(q["viejo"])]
        filas.append([g, len(qs), round(float(x.mean()), 3), "" if g == "trozos del centro" else round(ps[g], 4), round(float(np.mean([not igual(q["viejo"]) for q in qs])), 3), len(ambos), round(float(np.mean([forma(q["nuevo"][0]) == forma(q["viejo"][0]) for q in ambos])), 3)])
    guardar(RES / f"{BASE}.csv", ["signos", "cuantos", "no coinciden las lecturas nuevas", "p frente al centro", "no coincidían las antiguas", "coinciden en las dos parejas de lecturas", "de ellos, dan lo mismo"], filas)
    # Renglones con el último signo releído
    limpio = lambda p: forma(p[0]) if igual(p) and p[0]["cuerpo"] not in MAL else None  # noqa: E731
    marca = []
    ult = {(q["cara"], q["renglon"]): q["nuevo"] for q in casos if q["sitio"] == "derecha" and q["del_final"] == 0}
    pares = [(c, r, x) for c in CARAS for r, x in viejas[c].items()]
    viejo = [[limpio(p) for p in x] for _, _, x in pares]
    nuevo = [[*s[:-1], limpio(ult.get((c, r), (None, None)))] for s, (c, r, _) in zip(viejo, pares)]

    def mayoria(p):
        v = [forma(s) for s in p if s and s["cuerpo"] not in MAL]
        u = sorted(set(v), key=lambda f: (-v.count(f), f))
        return u[0] if u and v.count(u[0]) >= 2 and (len(u) == 1 or v.count(u[0]) > v.count(u[1])) else None
    cuatro = [[*s[:-1], mayoria((*x[-1], *ult.get((c, r), ())))] for s, (c, r, x) in zip(viejo, pares)]
    for n, rs in (("lecturas antiguas", viejo), ("último signo de las lecturas nuevas", nuevo), ("último signo por mayoría de las cuatro", cuatro)):
        z, p = bor.ext.medir(rs, np.random.default_rng(bor.ext.SEED))[2]
        marca.append([n, sum(r[-1] is not None for r in rs), round(z, 2), round(p, 4)])
    guardar(RES / f"{BASE}_marca.csv", ["renglones con", "últimos signos leídos", "z", "p"], marca)
    ver = {"P1": ps["dos últimos de la derecha"] <= .05, "P2": marca[1][3] > .05}
    u = [q for q in casos if q["sitio"] == "derecha" and q["del_final"] == 0 and igual(q["nuevo"]) and igual(q["viejo"])]
    ver["P3"] = float(np.mean([forma(q["nuevo"][0]) == forma(q["viejo"][0]) for q in u])) >= .85
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas + marca:
        print(*f, sep=" | ")
    print(len(u), "últimos signos con acuerdo en las dos parejas;", ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
