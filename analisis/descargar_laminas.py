"""Descarga las láminas de un libro plúmbeo desde figshare (CC BY 4.0) y comprueba su MD5.

Uso: python3 -I analisis/descargar_laminas.py . XVII
     python3 -I analisis/descargar_laminas.py . XVI "XVI 6a.jpg"     # solo las fotos nombradas
No sobrescribe: si el archivo ya existe, solo comprueba su huella.

La lista de fotos sale de la ficha de figshare (datos/raw/figshare/metadatos_24138933.json). Si no está, como en una copia
del repositorio, sale de datos/huellas_<libro>.csv; entonces ese archivo no se reescribe y se compara el SHA-256.
"""
import csv, hashlib, json, re, subprocess, sys
from pathlib import Path

raiz, libro, solo = Path(sys.argv[1]), sys.argv[2], set(sys.argv[3:])
base = raiz / "datos/raw/figshare"
ficha = base / "metadatos_24138933.json"
salida = raiz / f"datos/huellas_{libro}.csv"
destino = base / libro
destino.mkdir(parents=True, exist_ok=True)


def bajar(ruta, url):
    if not ruta.exists():
        subprocess.run(["curl", "-sSfL", "-m", "300", "-o", str(ruta), url], check=True)
    return ruta.read_bytes()


if not ficha.exists():
    if not salida.exists():
        sys.exit(f"Faltan la ficha de figshare y {salida.name}: no hay lista de fotos.")
    with salida.open(newline="") as h:
        esperadas = list(csv.DictReader(h))
    mal = []
    for r in esperadas:
        if hashlib.sha256(bajar(destino / r["archivo"], r["url"])).hexdigest() != r["sha256"]:
            mal.append(r["archivo"])
    print(len(esperadas), "archivos comparados con", salida.name + "; distintos:", ", ".join(mal) or "ninguno")
    sys.exit(1 if mal else 0)

meta = json.loads(ficha.read_text())
if solo - {f["name"] for f in meta["files"]}:
    sys.exit("No están en la ficha: " + ", ".join(sorted(solo - {f["name"] for f in meta["files"]})))
filas = []
for f in sorted(meta["files"], key=lambda x: x["name"]):
    if re.split(r"[ _]", f["name"])[0] != libro or (solo and f["name"] not in solo):
        continue
    ruta = destino / re.sub(r"[/:]", "_", f["name"])
    datos = bajar(ruta, f["download_url"])
    md5 = hashlib.md5(datos).hexdigest()
    filas.append([ruta.name, f["download_url"], len(datos), md5, md5 == f["computed_md5"],
                  hashlib.sha256(datos).hexdigest()])
with salida.open("w", newline="") as h:
    w = csv.writer(h)
    w.writerow(["archivo", "url", "bytes", "md5", "md5_coincide_con_figshare", "sha256"])
    w.writerows(filas)
print(len(filas), "archivos;", sum(r[2] for r in filas) / 1e6, "MB; todos coinciden:", all(r[4] for r in filas))
