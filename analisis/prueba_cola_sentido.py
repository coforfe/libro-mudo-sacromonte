"""Prueba 84: ¿por qué la cola informa tanto sobre el segundo signo de la derecha? ¿Dice algo del sentido de la escritura?

Uso:
  python3 -I analisis/prueba_cola_sentido.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_cola_sentido.py . comprobar

En la prueba 79, la cola de un signo informa mucho sobre el segundo signo de su derecha (z 7) y poco sobre el segundo de su izquierda (z 2,8). Si en un texto eso pasara más hacia delante que hacia atrás, la
diferencia diría en qué sentido se escribió. Se miden textos de los dos modelos leídos en su sentido y al revés. En el libro se mira además qué cuerpos y qué caras dan esa diferencia.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270084
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_cola_distingue as dis  # noqa: E402
import textos_renglones as tr  # noqa: E402
from prueba_memoria import regla  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS = ROOT / "resultados", "prueba_cola_sentido", 100
CASOS = ("escrito hacia la derecha", "escrito hacia la izquierda")


def medir(caras, rng, veces=300):
    """Las cuatro z de la prueba 79, en este orden: anterior, siguiente, segundo anterior, segundo siguiente."""
    return dis.medir(caras, rng, veces)


def control(t):
    L, d, par, modelo, i = t
    return medir(tr.texto((L, d, par, modelo, i), SEED), np.random.default_rng([SEED, 9, modelo, i]))


def al_reves(X):
    return X[..., [1, 0, 3, 2]]


def calibrar():
    T = tr.tareas(tr.libro(), TEXTOS)
    with ProcessPoolExecutor(4) as ex:
        X = np.array(list(ex.map(control, T, chunksize=5)))
    modelo, filas = np.array([t[3] for t in T]), []
    guardar(RES / f"{BASE}_controles.csv", ["modelo", *dis.MEDIDAS], [[tr.CASOS[m], *(round(v, 3) for v in x)] for m, x in zip(modelo, X.tolist())])
    for m, n in enumerate(tr.CASOS):
        Y, ok = X[modelo == m], []
        for k in range(5):
            q = np.arange(TEXTOS) % 5 != k
            f = regla(np.vstack([Y[q], al_reves(Y[q])]), np.repeat([0, 1], q.sum()))
            ok += (f(Y[~q]).argmax(1) == 0).tolist() + (f(al_reves(Y[~q])).argmax(1) == 1).tolist()
        dif = Y[:, 3] - Y[:, 2]
        filas.append([n, TEXTOS, round(float(np.mean(ok)), 2), " a ".join(f"{u:.1f}" for u in np.percentile(dif, [5, 50, 95])), round(float((np.abs(dif) >= 6.95 - 2.77).mean()), 2)])
        print(*filas[-1], sep=" | ")
    guardar(RES / f"{BASE}_calibracion.csv", ["modelo", "textos", "acierta el sentido", "segundo siguiente menos segundo anterior, del 5 al 95 %", "textos con una diferencia tan grande como la del libro, en cualquier sentido"], filas)
    pred = {
        "prueba": 84, "semilla": SEED,
        "medida_principal": "voto de una regla por el sentido de la escritura, con las cuatro z de la prueba 79, y qué cuerpos y caras dan la diferencia",
        "acierto_en_controles": {f[0]: f[2] for f in filas},
        "predicciones": {
            "P1": "la regla no dice el sentido: en los controles acierta menos del 65 % con los dos modelos",
            "P2": "la diferencia viene de un solo cuerpo: al quitarlo, la z del segundo siguiente baja a menos de 4",
            "P3": "la diferencia no viene de una sola cara: al quitar cualquiera, la z del segundo siguiente sigue por encima de 4",
        },
        "que_la_refutaria": "que los controles acierten el sentido y el libro dé un voto claro",
        "limite_conocido": "P1 ya se puede leer en la calibración, así que solo P2 y P3 se comprueban a ciegas; en una lengua, la diferencia entre los dos sentidos depende de cómo se repartieron los signos entre las letras",
        "ya_visto": "las cuatro z del libro (prueba 79); no por cuerpos ni por caras",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def sin_cola(caras, cuerpo):
    """Quita la cola a un cuerpo: deja de contar, pero sigue como vecino."""
    return [[[(s[0], "0") if s and s[0] == cuerpo else s for s in r] for r in rs] for rs in caras]


def uno(t):
    n, caras = t
    return [n, *(round(v, 2) for v in medir(caras, np.random.default_rng(SEED), 3000))]


def comprobar():
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        F = list(csv.reader(h))[1:]
    L = tr.libro()
    T = [("todo", L)] + [(f"sin la cola de {c}", sin_cola(L, c)) for c in ("CH", "D1", "LI", "PI", "TE")] + [(f"sin la cara {c}", L[:i] + L[i + 1:]) for i, c in enumerate(tr.ORDEN)]
    with ProcessPoolExecutor(4) as ex:
        filas = list(ex.map(uno, T))
    guardar(RES / f"{BASE}.csv", ["libro", *(f"z: {m}" for m in dis.MEDIDAS)], filas)
    votos, x = [], np.array(filas[0][1:])
    for n in tr.CASOS:
        Y = np.array([[float(v) for v in f[1:]] for f in F if f[0] == n])
        v = regla(np.vstack([Y, al_reves(Y)]), np.repeat([0, 1], len(Y)))(x)[0]
        votos.append([n, *(round(float(q), 3) for q in v)])
    guardar(RES / f"{BASE}_votos.csv", ["modelo", *CASOS], votos)
    cal = json.loads((RES / f"{BASE}_prediccion.json").read_text(encoding="utf-8"))["acierto_en_controles"]
    ver = {"P1": max(cal.values()) < .65, "P2": min(f[4] for f in filas[1:6]) < 4, "P3": min(f[4] for f in filas[6:]) > 4}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas + votos:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
