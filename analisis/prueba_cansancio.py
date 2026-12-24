"""Prueba 91: ¿cambia el dibujo de arriba abajo de la misma manera en todas las caras, como si la mano se cansara?

Uso:
  python3 -I analisis/prueba_cansancio.py . calibrar     # solo renglones barajados y cambios fingidos
  python3 -I analisis/prueba_cansancio.py . comprobar

En la prueba 86, el dibujo cambiaba algo entre la mitad de arriba y la de abajo de una cara. Aquí se mide, en cada cara, cuánto suben o bajan con el renglón el alto, el ancho, el grueso y la inclinación de los signos,
quitando lo propio de cada forma, y la distancia entre signos. Si las once caras cambian igual, la pendiente media será distinta de cero. Si cada cara cambia a su manera, las pendientes variarán de una a otra más
de lo que da el azar, que baraja los renglones dentro de cada cara. Para el cambio común, el azar da la vuelta de arriba abajo a caras enteras: así, un cambio distinto en cada cara no pasa por común.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270091
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_ajuste_espacio as aju  # noqa: E402
import prueba_dibujo as dib  # noqa: E402
import prueba_lectura_borde as bor  # noqa: E402
from PIL import Image  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, VECES, ENSAYOS = ROOT / "resultados", "prueba_cansancio", 5000, 200
MEDIDAS = ("alto", "ancho", "grueso", "inclinación", "distancia entre signos")
CASOS = ("sin cambios", "todas las caras cambian igual, poco", "todas las caras cambian igual, más", "cada cara cambia a su manera, poco", "cada cara cambia a su manera, más")
FUERZA = {0: 0, 1: .3, 2: .6, 3: .5, 4: 1.0}      # de arriba abajo, en desviaciones típicas entre renglones


def datos():
    """Por renglón, en orden: cara, lugar de arriba (-1) abajo (1) y las cinco medidas, en desviaciones típicas dentro de su cara."""
    cara, i, A, Y, ok = dib.datos()
    n, D = len(cara), np.eye(len(ok))[A]
    R = np.eye(n)[i]
    # Medida = lo propio de la forma + lo propio del renglón
    M = np.column_stack([R, D])
    B = np.linalg.solve(M.T @ M + 0.5 * np.diag(np.r_[np.zeros(n), np.ones(len(ok))]) + 1e-9 * np.eye(M.shape[1]), M.T @ Y)[:n]
    paso = []
    for c in sorted(set(cara)):
        k = Image.open(ROOT / "datos/raw/figshare/XVII" / aju.FOTOS[c]).width / 1500
        for ps in bor.lecturas(c).values():
            xs = [np.mean([q["x"] for q in p if q]) for p in ps]
            paso.append(np.log(np.median(np.diff(xs)) / k))
    if len(paso) != n:
        sys.exit(f"No casan los renglones: {len(paso)} y {n}")
    B, cara = np.column_stack([B, paso]), np.array(cara)
    lugar = np.zeros(n)
    for c in sorted(set(cara)):
        q = cara == c
        lugar[q] = np.linspace(-1, 1, q.sum())
        B[q] = (B[q] - B[q].mean(0)) / (B[q].std(0) + 1e-9)
    return cara, lugar, B


def pendientes(cara, lugar, B):
    """Una fila por cara y una columna por medida."""
    return np.array([(lugar[cara == c][:, None] * B[cara == c]).sum(0) / (lugar[cara == c] ** 2).sum() for c in sorted(set(cara.tolist()))])


def notas(P):
    """Por medida: pendiente media al cuadrado (lo común) y variación entre caras (lo propio). Al final, la suma de todas."""
    a, b = P.mean(-2) ** 2, P.var(-2)
    return np.concatenate([a, a.sum(-1, keepdims=True)], -1), np.concatenate([b, b.sum(-1, keepdims=True)], -1)


def barajar(cara, lugar, B, rng):
    B = B.copy()
    for c in sorted(set(cara.tolist())):
        q = np.where(cara == c)[0]
        B[q] = B[rng.permutation(q)]
    return B


def medir(cara, lugar, B, rng, veces):
    P = pendientes(cara, lugar, B)
    comun, propio = notas(P)
    # Las 2.048 maneras de dar la vuelta a unas caras y no a otras
    vueltas = 1 - 2 * ((np.arange(2 ** len(P))[:, None] >> np.arange(len(P))) & 1)
    a = notas(P[None] * vueltas[:, :, None])[0]
    b = np.array([notas(pendientes(cara, lugar, barajar(cara, lugar, B, rng)))[1] for _ in range(veces)])
    return None, np.concatenate([(a >= comun - 1e-12).mean(0), (1 + (b >= propio).sum(0)) / (veces + 1)])


def control(t):
    (cara, lugar, B), caso, v = t
    rng = np.random.default_rng([SEED, caso, v])
    B, caras = barajar(cara, lugar, B, rng), sorted(set(cara.tolist()))
    comun = rng.choice([-1, 1], B.shape[1])
    for c in caras:
        s = comun if caso in (1, 2) else rng.choice([-1, 1], B.shape[1])
        q = cara == c
        B[q] += FUERZA[caso] * np.outer(lugar[q], s)
    return medir(cara, lugar, B, rng, 300)[1]


def calibrar():
    d = datos()
    with ProcessPoolExecutor(4) as ex:
        X = np.array(list(ex.map(control, [(d, c, v) for c in range(5) for v in range(ENSAYOS)], chunksize=20))).reshape(5, ENSAYOS, -1)
    filas = [[c, ENSAYOS, *(round(float((x[:, q] <= .05).mean()), 2) for q in range(12))] for c, x in zip(CASOS, X)]
    guardar(RES / f"{BASE}_calibracion.csv", ["control", "ensayos", *(f"se ve un cambio común: {m}" for m in (*MEDIDAS, "todas")), *(f"se ve un cambio propio de cada cara: {m}" for m in (*MEDIDAS, "todas"))], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 91, "semilla": SEED,
        "medida_principal": "pendiente media de las once caras, de arriba abajo, frente a dar la vuelta a caras enteras; y cuánto varía de una a otra, frente a barajar los renglones de cada cara",
        "detectado_en_controles": {f[0]: {"común": f[7], "propio": f[13]} for f in filas},
        "predicciones": {
            "P1": "hay un cambio común a todas las caras: p de 0.05 o menos con las cinco medidas juntas",
            "P2": "los signos se juntan hacia abajo: la distancia entre signos baja en al menos ocho de las once caras",
            "P3": "cada cara tiene además un cambio propio: p de 0.05 o menos con las cinco medidas juntas",
        },
        "que_la_refutaria": "que las pendientes cambien de signo de una cara a otra como al barajar",
        "limite_conocido": "las fotos se hicieron todas igual: si la luz o el objetivo cambian de arriba abajo, el cambio común puede venir de ahí y no de la mano",
        "ya_visto": "que entre la mitad de arriba y la de abajo cambia algo el dibujo de unas formas respecto a otras (prueba 86); no estas pendientes",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    cara, lugar, B = datos()
    P, caras = pendientes(cara, lugar, B), sorted(set(cara.tolist()))
    _, p = medir(cara, lugar, B, np.random.default_rng(SEED), VECES)
    filas = [[m, round(float(P[:, q].mean()), 3) if q < 5 else "", int((P[:, q] < 0).sum()) if q < 5 else "", round(float(p[q]), 4), round(float(p[6 + q]), 4)] for q, m in enumerate((*MEDIDAS, "las cinco juntas"))]
    guardar(RES / f"{BASE}.csv", ["medida", "pendiente media, del centro al borde de abajo", "caras en que baja, de 11", "p de un cambio común", "p de un cambio propio de cada cara"], filas)
    guardar(RES / f"{BASE}_caras.csv", ["cara", *MEDIDAS], [[c, *(round(float(v), 3) for v in f)] for c, f in zip(caras, P)])
    ver = {"P1": filas[5][3] <= .05, "P2": filas[4][2] >= 8, "P3": filas[5][4] <= .05}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
