"""Prueba 46: ¿en qué se distingue 3b: en los signos que usa, en las costumbres o en las palabras?

Uso:
  python3 -I analisis/prueba_cara_3b.py . calibrar     # solo textos de control
  python3 -I analisis/prueba_cara_3b.py . comprobar

De cada cara se aprende en las otras diez qué signo suele seguir a cuál, y se ajusta a los signos que usa esa cara. Luego se mira: cuánto se aparta en los signos;
cuánto sigue las costumbres de las demás (1, igual que ellas; 0, nada), y cuántas de sus secuencias de tres están en las otras, frente a las que
habría con los mismos signos y costumbres pero sin palabras en común. Controles, con la cara 3b hecha de otra manera: el mismo texto real, otro libro de la misma lengua,
otra lengua, y la receta con otros signos preferidos y palabras nuevas.
"""
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEED = 20270046
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_receta as pr  # noqa: E402
import receta  # noqa: E402
from secuencias import CARAS, cadenas, como_el_trazado, con_errores  # noqa: E402
from transcripcion import guardar  # noqa: E402

RES, BASE, TEXTOS, VECES = ROOT / "resultados", "prueba_cara_3b", 100, 40
CASOS = ("el mismo texto real", "otro libro de la misma lengua", "otra lengua", "receta con otros signos preferidos y palabras nuevas")
MEDIDAS = ("signos distintos", "costumbres en común", "secuencias en común")


def codificar(d):
    tabla = {s: i for i, s in enumerate(sorted({s for rs in d.values() for r in rs for s in r if s is not None}, key=str))}
    return {c: [[-1 if s is None else tabla[s] for s in r] for r in rs] for c, rs in d.items()}, len(tabla)


def cuentas(rs, k):
    J, u, t = np.zeros((k, k)), np.zeros(k), []
    for r in rs:
        for i, s in enumerate(r):
            if s >= 0:
                u[s] += 1
                if i + 1 < len(r) and r[i + 1] >= 0:
                    J[s, r[i + 1]] += 1
                    if i + 2 < len(r) and r[i + 2] >= 0:
                        t.append((s * k + r[i + 1]) * k + r[i + 2])
    return J, u, np.array(t, int)


def medir(d, cara, rng):
    E, k = codificar(d)
    J1, u1, t1 = cuentas(E[cara], k)
    J0, u0, t0 = cuentas([r for c in E if c != cara for r in E[c]], k)
    total, g = u0 + u1, 0.0
    for q in (u0, u1):
        e = total * q.sum() / total.sum()
        g += 2 * (q * np.log(np.where(q > 0, q / np.where(e > 0, e, 1), 1))).sum()
    # Cada pareja distinta cuenta una vez: así una palabra muy repetida no pesa más que otra
    V0, V1 = (J0 > 0) * 1.0, (J1 > 0) * 1.0
    # Costumbres de las demás, suavizadas y ajustadas a los signos de esta cara
    A = V0 + 0.3 * np.outer(V0.sum(1) + 0.5, V0.sum(0) + 0.5) / (V0.sum() + 1)
    A = A / A.sum()
    fa, fb = (V1.sum(1) + 0.02) / (V1.sum(1) + 0.02).sum(), (V1.sum(0) + 0.02) / (V1.sum(0) + 0.02).sum()
    for _ in range(100):
        A *= (fa / A.sum(1))[:, None]
        A *= fb / A.sum(0)
    L = np.log(A / np.outer(fa, fb))
    obs, azar, igual = (V1 * L).sum() / V1.sum(), (np.outer(fa, fb) * L).sum(), (A * L).sum()
    # Secuencias de tres con esos signos y costumbres
    p, ga, gb = (u0 + 0.5) / (u0 + 0.5).sum(), (J1.sum(1) + 0.02) / (J1.sum(1) + 0.02).sum(), (J1.sum(0) + 0.02) / (J1.sum(0) + 0.02).sum()
    B = J0 + 20 * np.outer(p, p)
    B /= B.sum()
    for _ in range(100):
        B *= (ga / B.sum(1))[:, None]
        B *= gb / B.sum(0)
    conoce, C = np.zeros(k ** 3, bool), np.cumsum(B / B.sum(1, keepdims=True), axis=1)
    conoce[t0] = True
    x = rng.choice(k, VECES * len(t1), p=ga)
    y = np.minimum((C[x] < rng.random(len(x))[:, None]).sum(1), k - 1)
    z = np.minimum((C[y] < rng.random(len(x))[:, None]).sum(1), k - 1)
    esperadas = conoce[(x * k + y) * k + z].mean()
    return [float(g / (k - 1)), float((obs - azar) / (igual - azar)), float((conoce[t1].mean() + 0.002) / (esperadas + 0.002))]


def control(t):
    L, caras_rs, ajustes, caso, i = t
    rng, C = np.random.default_rng([SEED, caso, i]), list(caras_rs)
    largos = [sum(map(len, caras_rs[c])) for c in C]
    q = C.index("3b")
    if caso < 3:
        T = pr.pi.libros()
        l = [a for a in sorted(T) if len(T[a]) > 1 and (caso < 2 or a != "árabe")]
        l = l[i % len(l)]
        s = T[l][0]
        j = int(rng.integers(0, len(s) - 2 * sum(largos)))
        caras = []
        for n in largos:
            caras.append(list(s[j:j + n]))
            j += n
        if caso:
            otra = [a for a in sorted(T) if a != l and a != "árabe"]
            s = T[l][1] if caso == 1 else T[otra[int(rng.integers(len(otra)))]][0]
            j = int(rng.integers(0, len(s) - largos[q]))
            caras[q] = list(s[j:j + largos[q]])
    else:
        formas, p, puntos = pr.datos(L)
        a, semilla = ajustes[int(rng.integers(len(ajustes)))], int(rng.integers(2 ** 31))

        def con(**fijo):
            v = [{"cambio": 0.0, **fijo}.get(k, x) for k, x in zip(receta.NOMBRES, a)]
            return [[formas[f] for f, _ in c] for c in receta.escribir(v, largos, p, puntos, np.random.default_rng(semilla))]
        caras = con(deriva=0.0, olvido=0.0)
        caras[q] = con(deriva=1.0, olvido=1.0)[q]
    out = {}
    for c, x in zip(C, caras):
        y = np.empty(len(x), dtype=object)
        y[:] = x
        out[c] = como_el_trazado(list(con_errores(y, rng, 0.10)), caras_rs[c])
    m3 = medir(out, "3b", rng)
    # Las otras caras del mismo texto dan la referencia
    resto = np.array([medir(out, c, rng) for c in C if c not in ("3b", "8b")])
    return [*m3, *(m3 - resto.mean(0)) / (resto.std(0) + 1e-9)]


def libro():
    CARAS["3b"] = "prueba_relectura"      # la lectura nueva
    return cadenas(RES, tuple(CARAS))


def calibrar():
    caras_rs, L = libro(), pr.libro()
    Z = np.load(pr.BANCO_NPZ)
    v = np.array(pr.medir(L, np.random.default_rng(pr.SEED)))
    o = np.argsort((np.clip((Z["X"] - v) / pr.escala(Z["X"])[1], -6, 6) ** 2).sum(1))[:pr.ELEGIDOS]
    ajustes = [list(map(float, Z["P"][q])) for q in o]
    with ProcessPoolExecutor(8) as ex:
        X = np.array(list(ex.map(control, [(L, caras_rs, ajustes, c, i) for c in range(4) for i in range(TEXTOS)], chunksize=5))).reshape(4, TEXTOS, 6)
    guardar(RES / f"{BASE}_controles.csv", ["control", *MEDIDAS, *(f"desvío: {m}" for m in MEDIDAS)], [[CASOS[c], *(round(float(q), 4) for q in x)] for c in range(4) for x in X[c]])
    filas = [[c, n, *(round(float(u), 2) for u in np.percentile(X[j, :, q], [5, 50, 95]))] for j, c in enumerate(CASOS) for q, n in enumerate((*MEDIDAS, *(f"desvío: {m}" for m in MEDIDAS)))]
    guardar(RES / f"{BASE}_calibracion.csv", ["como_es_3b", "medida", "5 %", "mediana", "95 %"], filas)
    for f in filas:
        print(*f, sep=" | ")
    pred = {
        "prueba": 46, "semilla": SEED,
        "medida_principal": "de 3b frente a las otras: signos que usa, costumbres en común y secuencias en común, descontando los signos",
        "predicciones": {
            "P1": "3b es la cara que más se aparta en los signos que usa",
            "P2": "sigue las costumbres de las demás: su valor queda entre los de las otras caras",
            "P3": "descontados los signos y las costumbres, comparte menos secuencias que cualquier otra cara: tiene palabras propias",
        },
        "que_la_refutaria": "para P2, que 3b sea la que menos sigue las costumbres: sería otro sistema u otra lengua, y no solo otras palabras",
        "limite_conocido": "la medida de costumbres distingue mal los controles (el mismo texto y otra lengua se solapan), así que solo vale un valor extremo; las caras de referencia son nueve, sin 8b",
        "ya_visto": "las pruebas 26, 38 y 41: 3b se aparta en los signos y comparte algo menos de secuencias, sin descontar una cosa de la otra",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def comprobar():
    d = libro()
    M = {c: medir(d, c, np.random.default_rng([SEED, 9, i])) for i, c in enumerate(d)}
    ref = np.array([v for c, v in M.items() if c not in ("3b", "8b")])
    desv = (np.array(M["3b"]) - ref.mean(0)) / ref.std(0)
    with (RES / f"{BASE}_controles.csv").open(encoding="utf-8") as h:
        X = {c: [] for c in CASOS}
        for f in csv.DictReader(h):
            X[f["control"]].append([float(f[f"desvío: {m}"]) for m in MEDIDAS])
    filas = [[c, *(round(x, 3) for x in v)] for c, v in M.items()]
    guardar(RES / f"{BASE}.csv", ["cara", *MEDIDAS], filas)
    comp = [[m, round(float(desv[q]), 2), *(" a ".join(str(round(float(u), 1)) for u in np.percentile(np.array(X[c])[:, q], [5, 95])) for c in CASOS)] for q, m in enumerate(MEDIDAS)]
    guardar(RES / f"{BASE}_desvios.csv", ["medida", "3b", *CASOS], comp)
    v = M["3b"]
    ver = {"P1": v[0] > ref[:, 0].max(), "P2": bool(ref[:, 1].min() <= v[1] <= ref[:, 1].max()), "P3": v[2] < ref[:, 2].min()}
    ver = {k: bool(x) for k, x in ver.items()}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for f in filas + comp:
        print(*f, sep=" | ")
    print(ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
