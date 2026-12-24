"""Prueba 38: ¿mejora la lectura de 3b y 8a con la versión 5 del protocolo, y siguen siendo tan distintas de las demás?

Uso:
  python3 -I analisis/prueba_relectura.py . calibrar     # solo guarda la predicción
  python3 -I analisis/prueba_relectura.py . comprobar    # con las cuatro lecturas nuevas hechas

3b y 8a se leyeron con la primera versión del protocolo, y las demás caras con la segunda o la tercera. Aquí se releen con la quinta. Se compara el acuerdo
entre lectores, la diferencia de cada cara con las otras nueve y las secuencias de tres signos que comparten con ellas.
"""
import json
import sys
from pathlib import Path

import numpy as np

SEED = 20270038
ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / "analisis"))
import prueba_caras_iguales as pi  # noqa: E402
from secuencias import CARAS, NUEVOS, cadenas  # noqa: E402
from transcripcion import CUERPOS, FORMA, MEDIDAS, acuerdo, emparejar, guardar, leer  # noqa: E402

RES, BASE, DOS, VECES = ROOT / "resultados", "prueba_relectura", ("3b", "8a"), 2000
VIEJA = "prueba_acuerdo_transcripcion"


def calibrar():
    viejo = {c: acuerdo(*(leer(RES / f"{VIEJA}_{c}_pasada{p}.csv", c, CUERPOS + NUEVOS) for p in (1, 2)))[1][FORMA] for c in DOS}
    ref = distintas(cadenas(RES, tuple(CARAS)))
    comunes = compartidas(cadenas(RES, tuple(CARAS)))
    print(viejo, ref, comunes)
    pred = {
        "prueba": 38, "semilla": SEED,
        "medida_principal": "acuerdo en la forma entre dos lecturas nuevas, y diferencia de cada cara con las otras nueve frente a cambiar renglones enteros de cara",
        "con_las_lecturas_anteriores": {"acuerdo": {c: round(a, 3) for c, a in viejo.items()}, "z": {c: round(z, 1) for c, (z, _) in ref.items()}, "compartidas": {c: round(a, 3) for c, a in comunes.items()}},
        "predicciones": {
            "P1": "el acuerdo sube en las dos caras",
            "P2": "las dos siguen siendo distintas de las demás: p de 0.01 o menos en cada una",
            "P3": "la parte de sus secuencias de tres signos que está en las otras nueve caras sube en las dos",
        },
        "que_la_refutaria": "que la diferencia desaparezca al releerlas: vendría del protocolo y no del texto",
        "limite_conocido": "las otras nueve caras se leyeron con las versiones 2 y 3; el cambio de lector también cuenta",
        "ya_visto": "las lecturas anteriores y la prueba 26; ninguna lectura con la versión 5",
    }
    (RES / f"{BASE}_prediccion.json").write_text(json.dumps(pred, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def distintas(d):
    """{cara: (z, p)} de cada una de las dos frente a las otras nueve, cambiando renglones enteros."""
    tabla = {s: i for i, s in enumerate(sorted({s for rs in d.values() for r in rs for s in r if s is not None}, key=str))}

    def filas(c):
        F = np.zeros((len(d[c]), len(tabla)))
        for i, r in enumerate(d[c]):
            for s in r:
                if s is not None:
                    F[i, tabla[s]] += 1
        return F
    resto, out = np.vstack([filas(c) for c in d if c not in DOS]), {}
    for c in DOS:
        rng, F = np.random.default_rng([SEED, DOS.index(c)]), np.vstack([filas(c), resto])
        n, total = len(d[c]), F.sum(0)

        def g(o):
            a = F[o].sum(0)
            t = 0.0
            for q in (a, total - a):
                e = total * q.sum() / total.sum()
                t += 2 * (q * np.log(np.where(q > 0, q / np.where(e > 0, e, 1), 1))).sum()
            return t
        real = g(np.arange(n))
        nulo = np.array([g(rng.choice(len(F), n, replace=False)) for _ in range(VECES)])
        out[c] = (float((real - nulo.mean()) / nulo.std()), float((1 + (nulo >= real).sum()) / (VECES + 1)))
    return out


def compartidas(d):
    """Parte de las secuencias de tres signos de cada cara que también está en las otras nueve."""
    def ternas(c):
        return [tuple(r[j:j + 3]) for r in d[c] for j in range(len(r) - 2) if None not in r[j:j + 3]]
    resto = {g for c in d if c not in DOS for g in ternas(c)}
    return {c: float(np.mean([g in resto for g in ternas(c)])) for c in DOS}


def comprobar():
    viejas = {(c, p): leer(RES / f"{VIEJA}_{c}_pasada{p}.csv", c, CUERPOS + NUEVOS) for c in DOS for p in (1, 2)}
    nuevas = {(c, p): leer(RES / f"{BASE}_{c}_pasada{p}.csv", c, CUERPOS + NUEVOS) for c in DOS for p in (1, 2)}
    a0, a1 = ({c: acuerdo(L[c, 1], L[c, 2])[1] for c in DOS} for L in (viejas, nuevas))
    d0 = cadenas(RES, tuple(CARAS))
    CARAS.update({c: BASE for c in DOS})
    d1 = cadenas(RES, tuple(CARAS))
    z0, z1, s0, s1 = distintas(d0), distintas(d1), compartidas(d0), compartidas(d1)
    filas = []
    for c in DOS:
        filas += [[c, f"acuerdo: {m}", round(a0[c][m], 3), round(a1[c][m], 3)] for m in MEDIDAS]
        filas += [[c, "z frente a las otras nueve", round(z0[c][0], 2), round(z1[c][0], 2)], [c, "p", round(z0[c][1], 4), round(z1[c][1], 4)],
                  [c, "secuencias que están en las otras nueve", round(s0[c], 3), round(s1[c], 3)],
                  [c, "signos en que coinciden las dos lecturas", *(sum(s is not None for r in d[c] for s in r) for d in (d0, d1))]]
    # Qué cambia: consenso viejo frente a consenso nuevo, emparejados por posición
    f, cambios = MEDIDAS[FORMA], {}
    for c in DOS:
        for r in nuevas[c, 1]:
            v, n = viejas[c, 1].get(r, []), nuevas[c, 1][r]
            for i, j in emparejar(v, n):
                k = (".".join(f(v[i])) if i is not None else "nada", ".".join(f(n[j])) if j is not None else "nada")
                if k[0] != k[1]:
                    cambios[k] = cambios.get(k, 0) + 1
    guardar(RES / f"{BASE}.csv", ["cara", "medida", "lecturas_anteriores", "lecturas_nuevas"], filas)
    guardar(RES / f"{BASE}_cambios.csv", ["antes", "ahora", "veces"], [[*k, n] for k, n in sorted(cambios.items(), key=lambda q: (-q[1], q[0]))])
    ver = {"P1": all(a1[c][FORMA] > a0[c][FORMA] for c in DOS), "P2": all(z1[c][1] <= .01 for c in DOS), "P3": all(s1[c] > s0[c] for c in DOS)}
    (RES / f"{BASE}_veredicto.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for q in filas:
        print(*q, sep=" | ")
    print(sorted(cambios.items(), key=lambda q: -q[1])[:12], ver)


if __name__ == "__main__":
    {"calibrar": calibrar, "comprobar": comprobar}[sys.argv[2]]()
