"""Prueba 25: ¿de qué dependen los puntos: del cuerpo, de los signos vecinos o de nada?

Uso:
  python3 -I analisis/prueba_puntos.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_puntos.py . comprobar

Primero mide si los puntos dependen de la forma del signo (cuerpo y cola). Después, a forma igual, si dependen de los vecinos y del lugar en el
renglón, con la misma medida de la prueba 20. Los controles son los puntos de las letras árabes, puntos que forman parte de la letra pero
repartidos como en el libro, puntos de adorno que solo dependen de la forma, y puntos al azar.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270025
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_cola as cola  # noqa: E402
from orden import consenso, esqueleto, textos  # noqa: E402
from secuencias import CARAS, NUEVOS, como_el_trazado, con_errores  # noqa: E402
from transcripcion import CUERPOS, guardar, leer  # noqa: E402

RES = ROOT / "resultados"
CARAS.update({c: "prueba_ultimas_caras" for c in ("7a", "7b", "8b")})
RASGOS = ("forma del signo", "forma anterior", "forma siguiente", "puntos en el anterior", "puntos en el siguiente", "lugar en el renglón")
CASOS = ("puntos de letras árabes", "parte de la letra, con los signos del libro", "adorno según la forma", "puntos al azar")
PUNTOS = {**dict.fromkeys("بج", "0,1"), **dict.fromkeys("خذزضظغفن", "1,0"), **dict.fromkeys("تقة", "2,0"), **dict.fromkeys("ثش", "3,0"), "ي": "0,2", "ئ": "0,2"}
TEXTOS, VECES = 80, 500


def libro(caras=tuple(CARAS)):
    """Renglones de (forma, puntos), con None donde las dos lecturas no coinciden en todo."""
    out = []
    for c in caras:
        a, b = (leer(RES / f"{CARAS[c]}_{c}_pasada{p}.csv", c, CUERPOS + NUEVOS) for p in (1, 2))
        for r in consenso(a, b, "todo (forma y puntos)"):
            out.append([None if s is None or s[0] in NUEVOS or s[0] in ("XX", "OT") else (f"{s[0]}.{s[1]}", "0" if s[2:] == (0, 0) else f"{s[2]},{s[3]}") for s in r])
    return out


def con_forma(rs, rng):
    """z y p de la información entre puntos y forma, frente a barajar los puntos entre todos los signos."""
    v = [s for r in rs for s in r if s]
    f, p = (np.unique([s[q] for s in v], return_inverse=True)[1] for q in (0, 1))
    nada = np.zeros(len(f), int)
    real = cola.mi_condicional(p[None], f, nada)[0]
    nulo = cola.mi_condicional(p[np.argsort(rng.random((VECES, len(p))), axis=1)], f, nada)
    return float((real - nulo.mean()) / nulo.std()), float((1 + (nulo >= real - 1e-12).sum()) / (VECES + 1))


def perfil(rs, rng):
    z0, p0 = con_forma(rs, rng)
    z, p = cola.perfil(rs, rng)
    return [z0, *z], [p0, *p]


def control(t):
    rs, caso, i = t
    rng, T, n = np.random.default_rng([SEED, i]), textos(ROOT), sum(map(len, rs))
    if caso == CASOS[0]:
        s = T["árabe, formas según posición"]
        j = int(rng.integers(0, len(s) - n))
        v = [(esqueleto(f), PUNTOS.get(f[0], "0")) for f in s[j:j + n]]
    else:
        s = T[("árabe, letras", "castellano, letras")[i % 2]]
        j = int(rng.integers(0, len(s) - n))
        x, usadas = s[j:j + n], [c for r in rs for c in r if c]
        frec = sorted(set(usadas), key=lambda c: (-usadas.count(c), c))
        letras = sorted(set(x), key=lambda c: (-x.count(c), c))
        o = sorted(range(len(frec)), key=lambda q: q + 6 * rng.random())
        a = {c: frec[o[q]] for q, c in enumerate(letras)}
        v = [a[c] for c in x]
        if caso != CASOS[1]:
            grupo = [c[0] for c in v] if caso == CASOS[2] else ["todos"] * n
            for b in sorted(set(grupo)):
                w = [q for q in range(n) if grupo[q] == b]
                for q, d in zip(w, [v[u][1] for u in rng.permutation(w)]):
                    v[q] = (v[q][0], d)
    if i % 4 > 1:
        v = v[::-1]
    y = np.empty(n, dtype=object)
    y[:] = v
    return perfil(como_el_trazado(list(con_errores(y, rng, 0.10)), rs), rng)


def lado(z):
    return [z[0], *cola.lado(z[1:])]


def calibrar():
    rs = libro()
    t = [(rs, c, 1000 * q + i) for q, c in enumerate(CASOS) for i in range(TEXTOS)]
    with ProcessPoolExecutor(8) as ex:
        V = list(ex.map(control, t, chunksize=5))
    y, X, filas = np.repeat(np.arange(len(CASOS)), TEXTOS), np.array([lado(z) for z, _ in V]), []
    np.savetxt(RES / "prueba_puntos_perfiles.csv", np.column_stack([y, X]), delimiter=",", header="caso,forma,vecina_lado_fuerte,puntos_lado_fuerte,vecina_otro_lado,puntos_otro_lado,lugar", comments="", fmt="%.4g")
    for q, c in enumerate(CASOS):
        z, p = np.array([v[0] for v in V])[y == q], np.array([v[1] for v in V])[y == q]
        filas.append([c, TEXTOS, *(round(float(a), 1) for a in np.median(z, 0)), *(round(float(a), 2) for a in (p <= 0.01).mean(0))])
        print(*filas[-1], sep=" | ")
    guardar(RES / "prueba_puntos_calibracion.csv", ["control", "textos", *(f"z, {r}" for r in RASGOS), *(f"detectado, {r}" for r in RASGOS)], filas)
    pred = {
        "prueba": 25, "semilla": SEED,
        "medida_principal": "información entre los puntos y la forma del signo, y a forma igual, entre los puntos y los signos vecinos, en las once caras",
        "predicciones": {
            "P1": "los puntos dependen de la forma del signo: p de 0.005 o menos",
            "P2": "a forma igual, dependen de la forma anterior o de la siguiente: p de 0.005 o menos en una de las dos",
            "P3": "no dependen del lugar en el renglón: p mayor que 0.01",
        },
        "que_la_refutaria": "que los puntos no dependan ni de la forma ni de los vecinos: serían adorno puesto al azar",
        "limite_conocido": "solo entran los signos en que las dos lecturas coinciden también en los puntos, que son menos en 7b; un punto borrado no se nota",
        "ya_visto": "el número total de puntos por signo y el acuerdo de cada cara en los puntos; ninguna relación con la forma",
    }
    (RES / "prueba_puntos_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    A = np.loadtxt(RES / "prueba_puntos_perfiles.csv", delimiter=",", skiprows=1)
    filas, ver = [], {}
    for g, caras in {"once caras": tuple(CARAS), "sin 7b": tuple(c for c in CARAS if c != "7b")}.items():
        z, p = perfil(libro(caras), np.random.default_rng(SEED))
        filas += [[g, r, round(a, 2), round(b, 4)] for r, a, b in zip(RASGOS, z, p)]
        if g == "once caras":
            X, m = A[:, 1:], np.array(lado(z))
            mu, s = X.mean(0), X.std(0)
            cerca = A[np.argsort((((X - m) / s) ** 2).sum(1))[:15], 0]
            ver = {**{c: round(float((cerca == q).mean()), 3) for q, c in enumerate(CASOS)}, "P1": p[0] <= .005, "P2": min(p[1:3]) <= .005, "P3": p[5] > .01}
    guardar(RES / "prueba_puntos.csv", ["caras", "los_puntos_dependen_de", "z", "p"], filas)
    v, n = [s for r in libro() for s in r if s], {}
    for f, q in v:
        n.setdefault(f, []).append(q)
    guardar(RES / "prueba_puntos_por_forma.csv", ["forma", "signos", "con_puntos", "arriba", "abajo", "disposiciones"],
            [[f, len(q), round(sum(a != "0" for a in q) / len(q), 3), round(sum(a != "0" and a[0] != "0" for a in q) / len(q), 3),
              round(sum(a != "0" and a[-1] != "0" for a in q) / len(q), 3), len(set(q))] for f, q in sorted(n.items(), key=lambda t: (-len(t[1]), t[0]))])
    (RES / "prueba_puntos_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
