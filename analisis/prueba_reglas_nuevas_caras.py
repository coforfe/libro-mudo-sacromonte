"""Prueba 6: ¿valen en caras nuevas las reglas de orden halladas en 3b y 8a?

Uso:
  python3 -I analisis/prueba_reglas_nuevas_caras.py . calibrar     # controles y predicción, antes de transcribir 4a y 5a
  python3 -I analisis/prueba_reglas_nuevas_caras.py . comprobar

Aprende en 3b y 8a cuánto se atraen o se evitan dos formas vecinas, y puntúa con eso las parejas de 4a y 5a. La puntuación se compara
con la de los mismos signos barajados dentro de cada renglón de 4a y 5a, y su z, con la de 1000 juegos de reglas falsas, aprendidas de
3b y 8a barajadas. Hace falta superar las dos: en los controles, la primera sola da por buenas reglas falsas entre un 5 y un 13 % de las veces.
"""
import json
import sys
from pathlib import Path

import numpy as np

SEED = 20270006
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
from orden import Trazado, codificar, consenso, textos  # noqa: E402
from transcripcion import CUERPOS, FORMA, guardar, leer  # noqa: E402

RES = ROOT / "resultados"
VECES, TROZOS, PESO, ALFA, FALSAS = 5000, 150, 2.0, 0.01, 1000


def cadena(caras, base, cuerpos=CUERPOS):
    l = {(c, p): leer(RES / f"{base}_{c}_pasada{p}.csv", c, cuerpos) for c in caras for p in (1, 2)}
    rs = [r for c in caras for r in consenso(l[c, 1], l[c, 2], FORMA)]
    # Los códigos que solo existen en la versión 2 del protocolo cortan la cadena.
    return [[None if s is None or s[0] in ("BA", "SP") else s for s in r] for r in rs]


def aprender(x, t, k):
    """Logaritmo de cuánto más sale b tras a de lo que saldría por su frecuencia; suavizado con PESO signos ficticios."""
    n = np.zeros((k, k))
    np.add.at(n, (x[t.a], x[t.b]), 1)
    p = (np.bincount(x, minlength=k) + 0.5) / (len(x) + 0.5 * k)
    return np.log2((n + PESO * p) / (n.sum(1, keepdims=True) + PESO) / p)


def aprender_borde(x, t, k):
    n = np.zeros((k, 3))
    np.add.at(n, (x, t.lugar), 1)
    p = np.bincount(t.lugar, minlength=3) / len(x)
    return np.log2((n + PESO * p) / (n.sum(1, keepdims=True) + PESO) / p)


def puntuar(regla, x, t, rng, veces, que="orden"):
    m = np.vstack([x[None], t.barajados(x, veces, rng)])
    v = regla[m[:, t.a], m[:, t.b]].mean(1) if que == "orden" else regla[m, np.broadcast_to(t.lugar, m.shape)].mean(1)
    return float(v[0]), float(v[1:].mean()), float((v[0] - v[1:].mean()) / v[1:].std()), float((1 + (v[1:] >= v[0] - 1e-12).sum()) / (veces + 1))


def control(rng, t1, t2):
    filas = []
    for nombre, s in textos(ROOT).items():
        s, k = codificar(s)
        for caso in ("reglas del mismo texto", "reglas de signos barajados"):
            zs, ps = [], []
            for _ in range(TROZOS):
                i, j = rng.integers(0, len(s) - t1.huecos - t2.huecos, 2)
                x, y = t1.rellenar(s[i:i + t1.huecos]), t2.rellenar(s[j:j + t2.huecos])
                x, y = (np.where(rng.random(len(q)) < 0.05, rng.permutation(q), q) for q in (x, y))
                if caso != "reglas del mismo texto":
                    x = t1.barajados(x, 1, rng)[0]
                _, _, z, p = puntuar(aprender(x, t1, k), y, t2, rng, 200)
                zs.append(z)
                ps.append(p)
            filas.append([nombre, caso, TROZOS, round(float(np.mean(np.array(ps) <= ALFA)), 3), *(round(float(q), 1) for q in np.percentile(zs, [5, 50, 95, 99]))])
    return filas


def calibrar():
    rng = np.random.default_rng(SEED)
    t = Trazado(cadena(("3b", "8a"), "prueba_acuerdo_transcripcion"))
    filas = control(rng, t, t)       # se supone que 4a y 5a tendrán un tamaño parecido
    guardar(RES / "prueba_reglas_nuevas_caras_calibracion.csv", ["texto", "caso", "trozos", "detectado_p01", "z_5", "z_mediana", "z_95", "z_99"], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 6, "semilla": SEED,
        "medida_principal": "puntuación media de las parejas vecinas de 4a y 5a con las reglas aprendidas en 3b y 8a, frente a 5000 barajados dentro de cada renglón (p) y a 1000 juegos de reglas falsas (p_falsas)",
        "predicciones": {
            "P1": "las reglas de orden valen en las caras nuevas: p y p_falsas de 0.01 o menos",
            "P2": "z queda por debajo de la mediana del árabe por formas según la posición, sin puntos, con el mismo reparto",
            "P3": "siguen valiendo sin contar las repeticiones de un mismo signo: p y p_falsas de 0.01 o menos",
            "P4": "las reglas de principio y final de renglón no valen en las caras nuevas: p o p_falsas mayor que 0.01",
        },
        "que_la_refutaria": "p o p_falsas mayor que 0.01 en la medida principal: el orden visto en 3b y 8a sería propio de esas dos caras",
        "ya_visto": "el orden de 3b y 8a (prueba 4) y las fotos de 4a y 5a; ninguna transcripción de 4a o 5a",
    }
    (RES / "prueba_reglas_nuevas_caras_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    rng = np.random.default_rng(SEED)
    r1 = cadena(("3b", "8a"), "prueba_acuerdo_transcripcion")
    por_cara = {c: cadena((c,), "prueba_caras_nuevas", CUERPOS + ["BA", "SP"]) for c in ("4a", "5a")}
    r2 = por_cara["4a"] + por_cara["5a"]
    tabla = {s: i for i, s in enumerate(sorted({s for r in r1 + r2 for s in r if s is not None}))}
    k = len(tabla)

    def pasar(rs):
        return np.array([tabla[s] for r in rs for s in r if s is not None]), Trazado(rs)
    (x, t1), (y, t2) = pasar(r1), pasar(r2)
    regla, borde = aprender(x, t1, k), aprender_borde(x, t1, k)
    sin = regla.copy()
    np.fill_diagonal(sin, 0)
    casos = {"reglas de orden": (regla, y, t2, "orden"), "reglas de orden, sin repeticiones": (sin, y, t2, "orden"),
             "solo 4a": (regla, *pasar(por_cara["4a"]), "orden"), "solo 5a": (regla, *pasar(por_cara["5a"]), "orden"),
             "reglas de borde": (borde, y, t2, "borde")}
    barajadas = t1.barajados(x, FALSAS, rng)

    def falsas(n, s, t, que):
        zs = []
        for b in barajadas:
            r = aprender(b, t1, k) if que == "orden" else aprender_borde(b, t1, k)
            if "sin repeticiones" in n:
                np.fill_diagonal(r, 0)
            zs.append(puntuar(r, s, t, rng, 200, que)[2])
        return np.array(zs)
    filas, val = [], {}
    for n, (r, s, t, que) in casos.items():
        v = puntuar(r, s, t, rng, VECES, que)
        zs = falsas(n, s, t, que)
        pf = float((1 + (zs >= v[2]).sum()) / (FALSAS + 1))
        val[n] = (*v, pf)
        filas.append([n, len(s), len(t.a), round(v[0], 4), round(v[1], 4), round(v[2], 2), round(v[3], 4), round(float(np.percentile(zs, 99)), 2), round(pf, 4)])
    guardar(RES / "prueba_reglas_nuevas_caras.csv", ["caso", "signos", "parejas", "real", "barajado", "z", "p", "z_99_reglas_falsas", "p_falsas"], filas)
    ctl = control(rng, t1, t2)
    guardar(RES / "prueba_reglas_nuevas_caras_controles.csv", ["texto", "caso", "trozos", "detectado_p01", "z_5", "z_mediana", "z_95", "z_99"], ctl)
    ref = next(f[5] for f in ctl if f[0] == "árabe, formas según posición, sin puntos" and f[1] == "reglas del mismo texto")
    ver = {"P1": max(val["reglas de orden"][3:]) <= ALFA, "P2": val["reglas de orden"][2] < ref, "P3": max(val["reglas de orden, sin repeticiones"][3:]) <= ALFA,
           "P4": max(val["reglas de borde"][3:]) > ALFA}
    (RES / "prueba_reglas_nuevas_caras_veredicto.json").write_text(json.dumps(ver, indent=1) + "\n", encoding="utf-8")
    for f in filas + ctl:
        print(*f, sep=" | ")
    print(ver)


{"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
