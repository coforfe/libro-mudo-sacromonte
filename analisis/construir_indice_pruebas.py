"""Construye docs/pruebas.csv: una fila por prueba, legible por programa.

Uso:  python3 -I analisis/construir_indice_pruebas.py <carpeta_proyecto>

Lee los apartados «### Prueba N · título (AAAA-MM-DD)» de informe_libro_mudo.md, con su ficha:
  - **Scripts:** `analisis/...`
  - **Semilla:** 20270001
  - **Orden:** `python3 -I analisis/... .`      (varias órdenes, separadas por « ; »)
  - **Resultados:** `resultados/...`
  - **Predicción sellada:** `resultados/..._prediccion.json`, o «no» y el motivo
y el título y el veredicto de las tablas de pruebas de README.es.md y README.md. No ejecuta ninguna prueba. Se detiene si
falta una ficha, un archivo o una fila, si la semilla no está en el script o si la predicción no está en el registro de sellos.
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
LINEAS = (ROOT / "informe_libro_mudo.md").read_text(encoding="utf-8").splitlines()
CAMPOS = ("Scripts", "Semilla", "Orden", "Resultados", "Predicción sellada")
SELLOS = ROOT / "resultados" / "PREDICCIONES_SELLADAS.tsv"


def tabla_readme(nombre, encabezado):
    """Filas «| N | título | veredicto |» del apartado de pruebas."""
    filas, dentro = {}, False
    for l in (ROOT / nombre).read_text(encoding="utf-8").splitlines():
        if l.startswith("## "):
            dentro = l == encabezado
        m = re.match(r"^\|\s*(\d+)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$", l)
        if dentro and m:
            if int(m.group(1)) in filas:
                sys.exit(f"{nombre}: la prueba {m.group(1)} está dos veces")
            filas[int(m.group(1))] = [x.replace("**", "") for x in m.group(2, 3)]
    return filas


def fichas():
    salida, actual = {}, None
    for l in LINEAS:
        if l.startswith(("## ", "### ")):
            m = re.match(r"^### Prueba (\d+) · (.+) \((\d{4}-\d{2}-\d{2})\)$", l)
            if l.startswith("### Prueba ") and not m:
                sys.exit(f"Encabezado mal escrito: {l}")
            actual = None
            if m:
                n = int(m.group(1))
                if n in salida:
                    sys.exit(f"La prueba {n} tiene dos apartados")
                actual = salida[n] = {"apartado": l.lstrip("# "), "fecha": m.group(3)}
        elif actual is not None:
            m = re.match(r"^- \*\*(.+?):\*\* (.+)$", l)
            if m and m.group(1) in CAMPOS:
                actual[m.group(1)] = m.group(2).strip()
    return salida


def rutas(texto, n):
    out = re.findall(r"`([^`]+)`", texto)
    for r in out:
        if not (ROOT / r).is_file():
            sys.exit(f"Prueba {n}: no existe {r}")
    return out


ES = tabla_readme("README.es.md", "## Todas las pruebas, en orden")
EN = tabla_readme("README.md", "## All the tests, in order")
FICHAS = fichas()
if not set(ES) == set(EN) == set(FICHAS):
    sys.exit(f"No coinciden las pruebas: registro {sorted(FICHAS)}, README.es {sorted(ES)}, README {sorted(EN)}")
sellados = SELLOS.read_text(encoding="utf-8") if SELLOS.exists() else ""

filas = []
for n in sorted(FICHAS):
    f = FICHAS[n]
    faltan = [c for c in CAMPOS if c not in f]
    if faltan:
        sys.exit(f"Prueba {n}: faltan en la ficha {', '.join(faltan)}")
    scripts, resultados = rutas(f["Scripts"], n), rutas(f["Resultados"], n)
    prediccion = rutas(f["Predicción sellada"], n)
    for s in re.findall(r"\d+", f["Semilla"]):
        if not any(s in (ROOT / p).read_text(encoding="utf-8") for p in scripts):
            sys.exit(f"Prueba {n}: la semilla {s} no está en sus scripts")
    for p in prediccion:
        if f"{n}\t{p}\t" not in sellados:
            sys.exit(f"Prueba {n}: {p} no está en {SELLOS.name}")
    filas.append({
        "prueba": n, "titulo_es": ES[n][0], "title_en": EN[n][0], "veredicto_es": ES[n][1], "verdict_en": EN[n][1],
        "fecha": f["fecha"], "scripts": " ".join(scripts), "semillas": " ".join(re.findall(r"\d+", f["Semilla"])),
        "resultados": " ".join(resultados), "prediccion_registrada": " ".join(prediccion),
        "orden": f["Orden"].strip("`"), "apartado_registro": f["apartado"],
    })

if not filas:
    sys.exit("No hay ninguna prueba en el registro")
(ROOT / "docs").mkdir(exist_ok=True)
with open(ROOT / "docs" / "pruebas.csv", "w", newline="", encoding="utf-8") as h:
    w = csv.DictWriter(h, fieldnames=list(filas[0]))
    w.writeheader()
    w.writerows(filas)
print(f"docs/pruebas.csv: {len(filas)} prueba(s)")
