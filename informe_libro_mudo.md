# Libro Mudo del Sacromonte: registro de trabajo

Registro prueba a prueba, con cada orden, cada semilla y cada decisión. El resumen está en [`README.es.md`](README.es.md); el
estudio previo, en [`informe_viabilidad.md`](informe_viabilidad.md).

## Estado (2026-12-23)

- Hecho: estudio de viabilidad y la prueba 0, que mide si el texto es lo bastante largo.
- **Nada está transcrito.** No hay lista de signos ni recuento real: los 2.800 signos son una estimación a ojo.
- Siguiente paso, sin empezar: transcripción de prueba de las caras 3b y 8a.

## Cómo se lee cada prueba

Cada prueba tiene una ficha (scripts, semilla, orden, resultados y predicción sellada) y tres bloques:

- **Antes de mirar:** pregunta, predicción, qué la refutaría, controles positivo y negativo, y lo que ya se había visto.
- **Resultado:** cifras de los archivos finales. Lo añadido después de ver los datos va marcado.
- **Límite:** lo que la prueba no permite afirmar.

Sellar una predicción es guardarla en un commit propio, con su huella SHA-256, antes de comprobarla
(`analisis/sellar_prediccion.py`). Lo que cualquiera puede comprobar es el orden de los commits y la huella; la fecha la pone quien
hace el commit.

## Pruebas

### Prueba 0 · ¿Basta el texto para detectar orden entre signos? (2026-12-23)

- **Scripts:** `analisis/potencia.py`
- **Semilla:** 20261223
- **Orden:** `python3 -I analisis/potencia.py .`
- **Resultados:** `resultados/potencia.csv`
- **Predicción sellada:** no; es una medida previa sobre otros textos, hecha antes de que existiera el repositorio

**Antes de mirar.** No usa ningún signo del Libro Mudo. Pregunta si unos 2.800 signos bastan para notar que un signo depende del
anterior. Toma trozos de dos textos reales, la *Rihla* de Ibn Battuta en árabe y el *Quijote*, les añade errores de transcripción
y compara la información mutua entre vecinos con la de 200 barajados (40 trozos por caso, umbral del 1 %). Control positivo: esos
textos con un signo por letra y con tres. Control negativo: los mismos trozos ya barajados.

**Resultado.** Con 2.800 signos se detecta el orden en todos los trozos si los errores de transcripción no pasan del 20 %. Con un
30 % de errores, el caso más difícil (árabe, tres signos por letra) baja al 90 %. El control al azar da entre el 0 % y el 2,5 %.
Con 500 signos y tres signos por letra ya no basta: con un 20 % de errores se detecta en el 28 % de los trozos en árabe y en
el 38 % en castellano.

**Límite.** Orden no es lengua: un texto inventado a mano también puede tenerlo. Los errores se simulan al azar; los de una
transcripción real pueden ser sistemáticos. Y 2.800 es una estimación (entre 2.300 y 3.300).

## Decisiones

| Fecha | Decisión | Motivo |
|:---:|---|---|
| 2026-12-23 | Fotos, PDF y textos de referencia fuera de git | Pesan unos 135 MB y ya están publicados; quedan la URL y la huella de cada uno |
| 2026-12-23 | Numerar las pruebas desde la 0 | La medida previa se distingue de las pruebas sobre el Libro Mudo, que empezarán en la 1 |
| 2026-12-23 | Sin informes HTML por ahora | Con una sola prueba bastan este registro y los README |

## Reproducir

Desde la raíz del repositorio, con Python 3.11 y numpy 2.4. Antes hay que tener los archivos de
[`datos/PROCEDENCIA.md`](datos/PROCEDENCIA.md).

```bash
python3 -I analisis/descargar_laminas.py . XVII          # fotos: 115,6 MB; si ya están, solo comprueba las huellas
python3 -I analisis/potencia.py .                        # prueba 0, alrededor de un minuto
python3 -I analisis/construir_indice_pruebas.py .        # docs/pruebas.csv
python3 -I analisis/verificar_resultados.py . comprobar  # compara resultados/ con sus huellas
python3 -I analisis/verificar_resultados.py . repetir 0  # repite la prueba en una carpeta temporal y compara
```
