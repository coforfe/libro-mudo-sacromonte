# Libro Mudo del Sacromonte: registro de trabajo

Registro prueba a prueba, con cada orden, cada semilla y cada decisión. El resumen está en [`README.es.md`](README.es.md); el
estudio previo, en [`informe_viabilidad.md`](informe_viabilidad.md).

## Estado (2026-12-23)

- Hecho: estudio de viabilidad, prueba 0 (el texto es lo bastante largo) y prueba 1 (la transcripción es repetible).
- Transcritas dos veces las caras **3b y 8a**: unos 590 signos. Faltan nueve caras con renglones.
- **Nada está leído.** La transcripción anota formas, no letras.
- Siguiente: las pruebas 2 a 6, al final de «Pruebas».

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

### Prueba 1 · ¿Coinciden dos transcripciones independientes? (2026-12-23)

- **Scripts:** `analisis/prueba_acuerdo_transcripcion.py` `analisis/recortar_renglones.py`
- **Semilla:** 20270001
- **Orden:** `python3 -I analisis/prueba_acuerdo_transcripcion.py . calibrar ; python3 -I analisis/prueba_acuerdo_transcripcion.py . comprobar`
- **Resultados:** `resultados/prueba_acuerdo_transcripcion.csv` `resultados/prueba_acuerdo_transcripcion_seguros.csv` `resultados/prueba_acuerdo_transcripcion_confusiones.csv` `resultados/prueba_acuerdo_transcripcion_distintos.csv` `resultados/prueba_acuerdo_transcripcion_calibracion.csv` `resultados/prueba_acuerdo_transcripcion_veredicto.json` `resultados/prueba_acuerdo_transcripcion_3b_pasada1.csv` `resultados/prueba_acuerdo_transcripcion_3b_pasada2.csv` `resultados/prueba_acuerdo_transcripcion_8a_pasada1.csv` `resultados/prueba_acuerdo_transcripcion_8a_pasada2.csv`
- **Predicción sellada:** `resultados/prueba_acuerdo_transcripcion_prediccion.json`

**Antes de mirar.** ¿Se puede transcribir esta escritura de forma que otra lectura dé lo mismo? Cada signo se anota como cuerpo (sobre
la línea), cola (bajo la línea) y puntos, con 23 códigos de cuerpo y 7 de cola ([protocolo](analisis/protocolo_transcripcion.md),
[cartilla](figuras/cartilla_signos.png)). Cuatro lectores, dos por cara, trabajaron sin ver las otras transcripciones; el segundo de
cada cara, del último renglón al primero. Medida principal: acuerdo en la forma (cuerpo y cola), contando como fallo cada signo que
solo ve uno. Regla fijada en el estudio de viabilidad: por debajo del 80 %, parar. Predicciones: P1, entre el 60 y el 80 %; P2, al
menos el 70 % en el cuerpo; P3, menos acuerdo en los puntos que en el cuerpo; P4, más de 28 formas distintas vistas dos o más veces.
Ya visto: las 30 fotos en pequeño y 12 de los 37 recortes, con los que se hizo la cartilla. Predicción sellada en el commit `d8b3626`.
Control positivo: en renglones inventados con errores conocidos, la medida da el valor exacto (84, 74 y 62 %).

**Resultado.** Acuerdo del **92 % en la forma** (3b, 90 %; 8a, 95 %), con un 6 % esperable por azar. Se supera el umbral.

| Medida | 3b | 8a | Las dos | Azar |
|---|:---:|:---:|:---:|:---:|
| Cuerpo | 91 % | 96 % | 93 % | 8 % |
| Forma (cuerpo y cola) | 90 % | 95 % | 92 % | 6 % |
| Puntos | 92 % | 91 % | 92 % | 47 % |
| Todo | 85 % | 88 % | 86 % | 4 % |

- Los lectores encontraron casi los mismos signos: 584 emparejados y 9 que solo ve uno.
- La marca de duda funciona. Donde ninguno dudó, coinciden en 415 de 416 signos; donde dudó alguno, en 129 de 168.
- **P1 falló:** se esperaba no llegar al 80 %. P2, P3 y P4 se cumplen, P3 por muy poco (91,6 % frente a 93,1 %).
- Formas distintas en que coinciden los dos lectores: 41, y 33 aparecen dos o más veces. Con los puntos, 69 y 47.
- Añadido después de ver los datos: la confusión más frecuente (7 casos) es una barra sobre un ángulo, que no tenía código. Los cuatro
  lectores señalaron además la frontera entre RO y CG o la de TE y GR.

**Límite.**

- Los cuatro lectores son el mismo modelo (Claude). Pueden compartir sesgos, así que el 92 % mide que el protocolo se puede repetir, no
  que la lectura sea la correcta. La prueba 2 lo pone a prueba con otros lectores.
- Más de 28 formas **no** da la razón a los editores todavía. Las letras árabes cambian según su posición en la palabra, y el número
  de formas depende también de cómo se definieron los códigos. La prueba 3 hace esa comparación.
- Son 2 de las 11 caras con renglones, elegidas por claras. Las peores pueden dar menos acuerdo.
- Los lectores compartieron una carpeta temporal y alguno vio nombres de recortes ajenos. Se revisaron sus registros: ninguno abrió la
  transcripción de otro.

### Pruebas preparadas (2 a 6)

Diseñadas el 2026-12-23. No necesitan descargas. Cada una sellará su predicción antes de comprobarla.

| N | Pregunta | Controles | Qué la refutaría | Datos |
|:---:|---|---|---|---|
| 2 | ¿Transcribe lo mismo un lector que no sea el mismo modelo? | Positivo: el acuerdo de la prueba 1. Negativo: códigos barajados | Un acuerdo menor del 80 %: el 92 % sería en parte sesgo compartido | Recortes de 3b y 8a |
| 3 | ¿Son demasiados signos distintos para un alfabeto? | Árabe con sus formas según la posición, árabe por letras y castellano, en trozos del mismo tamaño | Que el recuento caiga dentro de lo que da el árabe con sus formas: el argumento de los editores no bastaría | Signos en que coinciden las dos pasadas |
| 4 | ¿Depende cada signo del anterior? | Positivo: textos reales del mismo tamaño y con los mismos errores. Negativo: signos barajados dentro de cada renglón | Que el orden no supere al de los barajados | Los mismos |
| 5 | ¿Se mantiene el acuerdo en caras nuevas, con el protocolo corregido? | Como en la prueba 1 | Un acuerdo menor del 80 % en 4a y 5a | Fotos de 4a y 5a, ya guardadas |
| 6 | ¿Valen en caras nuevas las reglas de orden y de borde halladas en 3b y 8a? | Positivo: un texto real partido igual. Negativo: reglas sacadas de signos barajados | Que las reglas no acierten en 4a y 5a más que las barajadas | Resultado de la 4 y la 5 |

Pendiente de permiso: contar los signos del renglón del libro 16, que según su propio texto tiene 22 letras. Hace falta descargar esa
foto.

## Decisiones

| Fecha | Decisión | Motivo |
|:---:|---|---|
| 2026-12-23 | Fotos, PDF y textos de referencia fuera de git | Pesan unos 135 MB y ya están publicados; quedan la URL y la huella de cada uno |
| 2026-12-23 | Numerar las pruebas desde la 0 | La medida previa se distingue de las pruebas sobre el Libro Mudo, que empezarán en la 1 |
| 2026-12-23 | Anotar cuerpo, cola y puntos por separado | El número de signos distintos se puede contar con varias definiciones sin volver a transcribir |
| 2026-12-23 | Seguir con la transcripción | El acuerdo de la prueba 1 (92 %) supera el umbral del 80 % |
| 2026-12-23 | Introducción en HTML; el resto, sin informes HTML por ahora | Con pocas pruebas bastan este registro y los README |

## Reproducir

Desde la raíz del repositorio, con Python 3.11 y numpy 2.4. Antes hay que tener los archivos de
[`datos/PROCEDENCIA.md`](datos/PROCEDENCIA.md).

```bash
python3 -I analisis/descargar_laminas.py . XVII          # fotos: 115,6 MB; si ya están, solo comprueba las huellas
python3 -I analisis/potencia.py .                        # prueba 0, alrededor de un minuto
python3 -I analisis/recortar_renglones.py .              # recortes de 3b y 8a, unos segundos
python3 -I analisis/generar_cartilla.py .                # figuras/cartilla_signos.png
python3 -I analisis/prueba_acuerdo_transcripcion.py . calibrar
python3 -I analisis/prueba_acuerdo_transcripcion.py . comprobar   # prueba 1, unos 40 s
python3 -I analisis/generar_intro.py .                   # informes/intro_es.html e intro_en.html
python3 -I analisis/construir_indice_pruebas.py .        # docs/pruebas.csv
python3 -I analisis/verificar_resultados.py . comprobar  # compara resultados/ con sus huellas
python3 -I analisis/verificar_resultados.py . repetir 0  # repite la prueba en una carpeta temporal y compara
```
