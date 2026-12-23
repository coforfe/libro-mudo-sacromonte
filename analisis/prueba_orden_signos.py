"""Prueba 4: ¿depende cada signo del anterior?

Uso:
  python3 -I analisis/prueba_orden_signos.py . calibrar     # controles con textos reales y al azar, y predicción
  python3 -I analisis/prueba_orden_signos.py . comprobar

Usa los signos en que coinciden las dos pasadas de la prueba 1; donde no coinciden, la cadena se corta. Mide la información mutua entre
signos vecinos y la compara con los mismos signos barajados dentro de cada renglón. Detecta ORDEN, no lengua: un texto inventado
también puede tenerlo.
"""
import json
import sys
from pathlib import Path

import numpy as np

SEED = 20270004
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from orden import Trazado, codificar, consenso, medir, textos  # noqa: E402
from transcripcion import FORMA, guardar, leer  # noqa: E402

RES = ROOT / "resultados"
CARAS = ("3b", "8a")
VECES, TROZOS, VECES_CONTROL, ERROR, ALFA = 5000, 150, 200, 0.05, 0.01


def lecturas():
    return {(c, p): leer(RES / f"prueba_acuerdo_transcripcion_{c}_pasada{p}.csv", c) for c in CARAS for p in (1, 2)}


def renglones(medida, pasada=None):
    l = lecturas()
    return [r for c in CARAS for r in consenso(l[c, pasada or 1], l[c, pasada or 2], medida)]


def aplicar(rs):
    t = Trazado(rs)
    x, k = codificar([s for r in rs for s in r if s is not None])
    return x, k, t


def sin_repetir(p, n, rng):
    """Signos al azar con las frecuencias p, evitando repetir los dos anteriores: orden sin ningún mensaje."""
    out = []
    while len(out) < n:
        c = int(rng.choice(len(p), p=p))
        if c not in out[-2:]:
            out.append(c)
    return np.array(out)


def calibrar():
    rng = np.random.default_rng(SEED)
    x, k, t = aplicar(renglones(FORMA))
    p = np.bincount(x, minlength=k) / len(x)
    fuentes = {n: codificar(s) for n, s in textos(ROOT).items()}
    filas = []

    def anotar(nombre, sacar, ks):
        zs, ps = [], []
        for _ in range(TROZOS):
            y = sacar()
            mal = rng.random(len(y)) < ERROR
            y = np.where(mal, rng.permutation(y), y)
            y = t.rellenar(y)
            _, _, z, pv = medir(y, ks, t, rng, VECES_CONTROL)
            zs.append(z)
            ps.append(pv)
        filas.append([nombre, TROZOS, round(float(np.mean(np.array(ps) <= ALFA)), 3), *(round(float(q), 1) for q in np.percentile(zs, [5, 50, 95]))])
        print(*filas[-1], sep=" | ")

    for nombre, (s, ks) in fuentes.items():
        def trozo(s=s):
            i = rng.integers(0, len(s) - t.huecos)
            return s[i:i + t.huecos].copy()
        anotar(nombre, trozo, ks)
        if nombre == "árabe, letras":
            anotar("árabe, letras, tres signos por letra", lambda: trozo() * 3 + rng.integers(0, 3, t.huecos), ks * 3)
    anotar("al azar", lambda: rng.choice(k, t.huecos, p=p), k)
    anotar("al azar, sin repetir los dos anteriores", lambda: sin_repetir(p, t.huecos, rng), k)
    guardar(RES / "prueba_orden_signos_calibracion.csv", ["texto", "trozos", "detectado_p01", "z_5", "z_mediana", "z_95"], filas)
    pred = {
        "prueba": 4, "semilla": SEED, "signos_utilizables": t.n, "parejas_vecinas": len(t.a),
        "medida_principal": "información mutua entre formas vecinas (cuerpo y cola) en los signos de consenso, frente a 5000 barajados dentro de cada renglón",
        "predicciones": {
            "P1": "hay orden: p de 0.01 o menos",
            "P2": "es más débil que en un texto árabe: z por debajo de la mediana del árabe por formas según la posición, sin puntos",
            "P3": "los signos de principio y final de renglón no son especiales: p mayor que 0.01",
            "P4": "se repite el mismo signo dos veces seguidas menos que en los barajados: z menor que cero",
        },
        "que_la_refutaria": "p mayor que 0.01 en la medida principal: con este tamaño, un texto con orden de letras se habría detectado casi siempre",
        "comprobacion_de_artefactos": "se repite sin las parejas en que un signo es D1 o tiene cola I, D u O, porque ahí un mismo trazo puede haberse repartido entre dos signos",
        "ya_visto": "las transcripciones y sus recuentos; ninguna medida de orden",
    }
    (RES / "prueba_orden_signos_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    rng = np.random.default_rng(SEED)
    filas, val = [], {}

    def anotar(nombre, rs, que="orden", salto=1, quitar=None):
        x, k = codificar([s for r in rs for s in r if s is not None])
        t = Trazado(rs, salto)
        if quitar:
            s = [s for r in rs for s in r if s is not None]
            ok = np.array([not (quitar(s[i]) or quitar(s[j])) for i, j in zip(t.a, t.b)])
            # Los signos quitados tampoco se barajan: se sacan de la cadena y se corta en ellos.
            return anotar(nombre, [[None if (q is None or quitar(q)) else q for q in r] for r in rs], que, salto) if not ok.all() else None
        r = medir(x, k, t, rng, VECES, que)
        val[nombre] = r
        filas.append([nombre, que, len(x), k, len(t.a) if que != "borde" else int((t.lugar != 1).sum()), *(round(v, 4) for v in r[:2]), round(r[2], 2), round(r[3], 4)])

    forma = renglones(FORMA)
    anotar("consenso, forma", forma)
    anotar("consenso, forma, sin D1 ni colas I, D, O", forma, quitar=lambda s: s[0] == "D1" or s[1] in "IDO")
    anotar("consenso, cuerpo", renglones("cuerpo"))
    anotar("consenso, forma y puntos", renglones("todo (forma y puntos)"))
    anotar("consenso, solo puntos", renglones("puntos"))
    anotar("pasada 1 sola, forma", renglones(FORMA, 1))
    anotar("pasada 2 sola, forma", renglones(FORMA, 2))
    anotar("solo 3b, forma", forma[:10])
    anotar("solo 8a, forma", forma[10:])
    anotar("consenso, forma, a dos signos", forma, salto=2)
    anotar("consenso, forma, a tres signos", forma, salto=3)
    anotar("borde de renglón", forma, "borde")
    anotar("repetidos seguidos", forma, "repetidos")
    guardar(RES / "prueba_orden_signos.csv", ["caso", "medida", "signos", "tipos", "parejas", "real", "barajado", "z", "p"], filas)

    # Parejas que más se apartan de lo esperado al barajar.
    x, k, t = aplicar(forma)
    nombres = sorted(set(s for r in forma for s in r if s is not None))
    m = t.barajados(x, 2000, rng)
    esp = np.zeros((k, k))
    np.add.at(esp, (m[:, t.a].ravel(), m[:, t.b].ravel()), 1 / 2000)
    obs = np.zeros((k, k))
    np.add.at(obs, (x[t.a], x[t.b]), 1)
    dif = (obs - esp) / np.sqrt(esp + 0.5)
    orden = np.argsort(-np.abs(dif), axis=None)[:30]
    guardar(RES / "prueba_orden_signos_parejas.csv", ["signo", "siguiente", "veces", "esperadas", "desvio"],
            [["".join(nombres[i][0]) + "." + nombres[i][1], nombres[j][0] + "." + nombres[j][1], int(obs[i, j]), round(float(esp[i, j]), 2), round(float(dif[i, j]), 2)]
             for i, j in (divmod(int(o), k) for o in orden)])
    import csv
    ref = {f["texto"]: float(f["z_mediana"]) for f in csv.DictReader((RES / "prueba_orden_signos_calibracion.csv").open(encoding="utf-8"))}
    ver = {"P1": val["consenso, forma"][3] <= ALFA, "P2": val["consenso, forma"][2] < ref["árabe, formas según posición, sin puntos"],
           "P3": val["borde de renglón"][3] > ALFA, "P4": val["repetidos seguidos"][2] < 0}
    (RES / "prueba_orden_signos_veredicto.json").write_text(json.dumps(ver, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


{"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
