# Libro Mudo del Sacromonte: registro de trabajo

Registro prueba a prueba, con cada orden, cada semilla y cada decisión. El resumen está en [`README.es.md`](README.es.md); el
estudio previo, en [`informe_viabilidad.md`](informe_viabilidad.md).

## Estado (2026-12-23)

- Hecho: estudio de viabilidad y pruebas 0 a 11.
- Transcritas dos veces las caras **3b, 8a, 4a, 5a, 4b y 5b**: 56 de los 98 renglones, unos 1.840 signos. Faltan cinco caras con renglones.
- **Los signos siguen un orden, se repiten secuencias enteras y las dos cosas valen en caras distintas** (pruebas 4, 6, 7 y 9).
- **Se parece a una lengua y no a tres inventos sencillos** (prueba 11). Pero un repertorio de palabras inventadas daría lo mismo.
- **Nada está leído.** La transcripción anota formas, no letras.
- Punto débil: todos los lectores son modelos de Claude, y uno de otro modelo coincide en el 79 % de los signos (prueba 2). Falta una
  lectura humana.
- Siguiente: las pruebas 12 a 16, al final de «Pruebas».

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

### Prueba 2 · ¿Transcribe lo mismo un lector de otro modelo? (2026-12-23)

- **Scripts:** `analisis/prueba_otros_lectores.py` `analisis/transcripcion.py`
- **Semilla:** 20270002
- **Orden:** `python3 -I analisis/prueba_otros_lectores.py . calibrar ; python3 -I analisis/prueba_otros_lectores.py . comprobar`
- **Resultados:** `resultados/prueba_otros_lectores.csv` `resultados/prueba_otros_lectores_consenso.csv` `resultados/prueba_otros_lectores_confusiones.csv` `resultados/prueba_otros_lectores_veredicto.json` `resultados/prueba_otros_lectores_3b_sonnet1.csv` `resultados/prueba_otros_lectores_8a_sonnet1.csv` `resultados/prueba_otros_lectores_8a_sonnet2.csv`
- **Predicción sellada:** `resultados/prueba_otros_lectores_prediccion.json`

**Antes de mirar.** Los cuatro lectores de la prueba 1 eran el mismo modelo (Claude Opus 5.6). Aquí lee otro, Claude Sonnet 5.6, con el
mismo protocolo y el mismo encargo: la 3b una vez y la 8a dos. Medida principal: acuerdo en la forma entre el lector nuevo y cada pasada
de Opus. Umbral, el 80 %. Las dos lecturas de la 8a separan «lee distinto» (se parece a sí mismo más que a Opus) de «lee peor».
Predicciones: P1, entre el 60 y el 80 %; P2, al menos 10 puntos menos que Opus con Opus; P3, el 85 % o más donde Opus no dudó; P4, el
lector nuevo se parece a sí mismo menos que Opus a sí mismo. Sellada en el commit `c2207f2`.

**Resultado.** Acuerdo medio del **79 % en la forma** (78,7 y 79,1 %): no llega al umbral. Las cuatro predicciones se cumplen.

| Lecturas | 3b | 8a | Las dos |
|---|:---:|:---:|:---:|
| Opus con Opus | 90 % | 95 % | 92 % |
| Sonnet con Opus (media) | 79 % | 79 % | 79 % |
| Sonnet con Sonnet | – | 74 % | – |

- El lector nuevo se parece menos a sí mismo (74 %) que a Opus (79 %): lee peor, no de otra manera. No hay señal de una manía de Opus.
- En los 415 signos en que las dos pasadas de Opus coinciden sin duda, Sonnet ve lo mismo en el 92 %. En los 129 con duda, en el 64 %.
- La confusión más frecuente (10 casos) es entre RO y CG.

**Límite.**

- Los dos modelos son de la misma familia. Que Sonnet lea peor no garantiza que Opus lea bien: hace falta una persona.
- Un acuerdo del 79 % queda en el margen de error que la prueba 0 toleraba (20 %) si los errores se reparten al azar, cosa no probada.
- La cartilla lleva ejemplos de estas dos caras con su código, así que en esos signos (unos 26) ningún lector es del todo independiente.
  Afecta también a la prueba 1, no a la 5.

### Prueba 3 · ¿Hay demasiados signos distintos para un alfabeto? (2026-12-23)

- **Scripts:** `analisis/prueba_signos_distintos.py` `analisis/orden.py`
- **Semilla:** 20270003
- **Orden:** `python3 -I analisis/prueba_signos_distintos.py . calibrar ; python3 -I analisis/prueba_signos_distintos.py . comprobar`
- **Resultados:** `resultados/prueba_signos_distintos.csv` `resultados/prueba_signos_distintos_veredicto.json`
- **Predicción sellada:** `resultados/prueba_signos_distintos_prediccion.json`

**Antes de mirar.** Los editores ven demasiados signos distintos para un alfabeto. Se cuentan los signos en que coinciden las dos pasadas
de la prueba 1 y se comparan con 1.000 trozos del mismo tamaño de textos reales: el Quijote y la Rihla de Ibn Battuta, esta por letras y
por la forma que toma cada letra según su posición. Predicciones: P1, las 41 formas no superan las del árabe con formas según posición,
sin puntos; P2, sí superan al castellano y al árabe por letras; P3, lo mismo que P1 contando los puntos; P4, lo mismo con el número
eficaz, que da menos peso a los signos raros. Ya visto: los recuentos 41 y 69. Sellada en el commit `eb67796`.

**Resultado.** El libro queda **entre un alfabeto contado por letras y el árabe con todas sus formas**. Las cuatro predicciones se
cumplen.

| Texto | Distintos, sin puntos | Distintos, con puntos |
|---|:---:|:---:|
| Libro Mudo (3b y 8a) | **41** | **69** |
| Castellano, por letras | 23 (21–24) | 23 (21–24) |
| Árabe, por letras | 19 (17–19) | 33 (31–35) |
| Árabe, formas según la posición | 49 (45–53) | 78 (72–85) |

Entre paréntesis, el 95 % central de los trozos. El libro queda fuera de todos los intervalos: por encima de los primeros y por debajo
del último. Tener más signos que letras el alfabeto árabe no basta, pues, para descartar que represente letras.

**Límite.**

- El recuento depende de cómo se definieron los códigos: otra lista daría otro número.
- Solo se cuentan los signos en que coinciden las dos lecturas. Los raros coinciden menos, así que el número real puede ser mayor.
- No se comparó con otras escrituras cifradas de la época, que podían usar varios signos por letra.

### Prueba 4 · ¿Depende cada signo del anterior? (2026-12-23)

- **Scripts:** `analisis/prueba_orden_signos.py` `analisis/orden.py` `analisis/anadido_orden_otro_lector.py`
- **Semilla:** 20270004
- **Orden:** `python3 -I analisis/prueba_orden_signos.py . calibrar ; python3 -I analisis/prueba_orden_signos.py . comprobar ; python3 -I analisis/anadido_orden_otro_lector.py .`
- **Resultados:** `resultados/prueba_orden_signos.csv` `resultados/prueba_orden_signos_calibracion.csv` `resultados/prueba_orden_signos_parejas.csv` `resultados/prueba_orden_signos_veredicto.json` `resultados/prueba_orden_signos_otro_lector.csv`
- **Predicción sellada:** `resultados/prueba_orden_signos_prediccion.json`

**Antes de mirar.** Se mide cuánto dice cada signo del siguiente (información mutua) en los signos de consenso de 3b y 8a, y se compara con
los mismos signos barajados 5.000 veces dentro de cada renglón. Controles con el mismo reparto y un 5 % de errores: el orden de un texto
por letras o por formas se detecta siempre (150 de 150 trozos); al azar, el 1,3 % de las veces. Predicciones: P1, hay orden (p ≤ 0,01); P2,
menos que en árabe por formas según la posición; P3, los signos de borde de renglón no son especiales; P4, un signo se repite dos veces
seguidas menos de lo esperado. Sellada en el commit `29fa9e3`.

**Resultado.** **Hay orden**: z = 6,2 y p = 0,0002, el mínimo posible con 5.000 barajados. Las cuatro predicciones se cumplen.

| Caso | z | p |
|---|:---:|:---:|
| Medida principal (forma, consenso) | 6,2 | 0,0002 |
| Sin D1 ni colas I, D y O, donde un trazo puede repartirse mal | 3,8 | 0,0002 |
| Solo 3b | 6,0 | 0,0002 |
| Solo 8a | 2,1 | 0,017 |
| A dos signos de distancia | 2,0 | 0,025 |
| A tres signos de distancia | 0,4 | 0,34 |
| Solo los puntos | −1,9 | 0,98 |
| Borde de renglón | 2,2 | 0,022 |

| Control | z mediana (5–95 %) |
|---|:---:|
| Castellano, letras | 14,3 (11,0–17,5) |
| Árabe, formas según la posición, sin puntos | 16,9 (13,6–22,2) |
| Árabe, letras | 8,6 (5,6–13,2) |
| Árabe, letras, con tres signos por letra | 3,4 (0,9–5,5) |
| Al azar, sin repetir los dos anteriores | 1,1 (−0,5–2,5) |

- El orden cabe en lo que da el árabe por letras y es menor que el del castellano o el del árabe por formas.
- Casi nunca se repite un signo dos veces seguidas: el 2,4 % de las parejas, frente al 6,4 % al barajar. Evitar repeticiones no
  basta para explicar el orden (último control).
- Añadido después de ver la prueba 2: aparece también en la lectura de Sonnet sola (z = 4,2) y en los 464 signos en que coinciden las tres
  lecturas (z = 4,3); p = 0,0002 en los dos casos.

**Límite.**

- **Orden no es lengua.** Quien inventa una escritura a mano también crea costumbres. Falta un control de ese tipo hecho por personas.
- El orden puede venir en parte del dibujo: qué formas caben bien junto a otras.
- z depende del tamaño y del número de signos distintos. Sirve para comparar con estos controles, no como medida general.

### Prueba 5 · ¿Se mantiene el acuerdo en caras nuevas? (2026-12-23)

- **Scripts:** `analisis/prueba_caras_nuevas.py` `analisis/transcripcion.py` `analisis/recortar_renglones.py`
- **Semilla:** 20270005
- **Orden:** `python3 -I analisis/prueba_caras_nuevas.py . calibrar ; python3 -I analisis/prueba_caras_nuevas.py . comprobar`
- **Resultados:** `resultados/prueba_caras_nuevas.csv` `resultados/prueba_caras_nuevas_seguros.csv` `resultados/prueba_caras_nuevas_confusiones.csv` `resultados/prueba_caras_nuevas_veredicto.json` `resultados/prueba_caras_nuevas_4a_pasada1.csv` `resultados/prueba_caras_nuevas_4a_pasada2.csv` `resultados/prueba_caras_nuevas_5a_pasada1.csv` `resultados/prueba_caras_nuevas_5a_pasada2.csv`
- **Predicción sellada:** `resultados/prueba_caras_nuevas_prediccion.json`

**Antes de mirar.** Como la prueba 1, con las caras 4a y 5a y la [versión 2 del protocolo](analisis/protocolo_transcripcion_v2.md), que
aclara las fronteras entre códigos y añade dos: BA, una barra sobre un ángulo, y SP, un par de marcas sin cuerpo. Vuelven a leer dos
lectores de Opus por cara. Predicciones: P1, el 80 % o más en la forma; P2, también en cada cara; P3, menos que el 91,7 % de la prueba 1;
P4, el 97 % o más donde nadie duda; P5, BA coincide al menos 3 veces. Sellada en el commit `744340e`.

**Resultado.** Acuerdo del **87 % en la forma** (4a, 85 %; 5a, 88 %). Las cinco predicciones se cumplen.

- Hay 597 signos emparejados y 20 que solo ve un lector. Donde nadie duda, coinciden en el 98 % (450 signos).
- El código nuevo BA funciona: coincide en 10 signos.
- La confusión más frecuente ahora es GR con HD (8 casos): una barra pegada a una vertical alta puede ser un signo o dos.

**Límite.**

- Mismo modelo en las dos lecturas: vale lo dicho en la prueba 2.
- Los dos lectores de la 5a señalan otra forma repetida sin código: una oblicua bajo la línea con dos marcas cortas encima.
- Las siete caras que faltan incluyen la peor conservada, la 7b.

### Prueba 6 · ¿Valen en caras nuevas las reglas de orden halladas en 3b y 8a? (2026-12-23)

- **Scripts:** `analisis/prueba_reglas_nuevas_caras.py` `analisis/orden.py`
- **Semilla:** 20270006
- **Orden:** `python3 -I analisis/prueba_reglas_nuevas_caras.py . calibrar ; python3 -I analisis/prueba_reglas_nuevas_caras.py . comprobar`
- **Resultados:** `resultados/prueba_reglas_nuevas_caras.csv` `resultados/prueba_reglas_nuevas_caras_calibracion.csv` `resultados/prueba_reglas_nuevas_caras_controles.csv` `resultados/prueba_reglas_nuevas_caras_veredicto.json`
- **Predicción sellada:** `resultados/prueba_reglas_nuevas_caras_prediccion.json`

**Antes de mirar.** Con 3b y 8a se aprende qué signos se atraen y cuáles se evitan, y con eso se puntúan las parejas de 4a y 5a. Tiene que
ganar a dos rivales: los signos de 4a y 5a barajados dentro de cada renglón (p) y 1.000 juegos de reglas falsas, aprendidas de 3b y 8a
barajadas (p de reglas falsas). El segundo se añadió antes de sellar, porque en los controles el primero solo daba por buenas reglas
falsas entre un 5 y un 13 % de las veces. Predicciones: P1, las reglas valen (los dos p ≤ 0,01); P2, menos que en árabe por formas; P3,
valen sin contar repeticiones; P4, las reglas de borde de renglón no valen. Sellada en el commit `2faf82d`, antes de transcribir 4a y 5a.

**Resultado.** **Las reglas valen en las caras nuevas.** Las cuatro predicciones se cumplen.

| Caso | z | p | p de reglas falsas |
|---|:---:|:---:|:---:|
| Reglas de orden, 4a y 5a | 5,6 | 0,0002 | 0,001 |
| Sin contar repeticiones | 4,1 | 0,0002 | 0,009 |
| Solo 4a | 4,1 | 0,0002 | 0,004 |
| Solo 5a | 3,6 | 0,0002 | 0,003 |
| Reglas de borde de renglón | 0,8 | 0,22 | 0,21 |

Con el mismo reparto, el árabe por letras da una z de 5,7 (3,6–8,0) y el castellano, de 12,1. El libro se comporta en esto como el árabe
por letras.

**Límite.**

- Dice que las cuatro caras siguen las mismas costumbres, no que esas costumbres sean de una lengua. Una sola persona inventando signos
  también sería constante.
- Quedar cerca del árabe por letras no indica que sea árabe: otras lenguas y otros tamaños de alfabeto pueden dar lo mismo.
- Sin contar repeticiones, el margen frente a las reglas falsas es justo (0,009).

### Prueba 7 · ¿Se repiten secuencias de tres signos más de lo esperable? (2026-12-23)

- **Scripts:** `analisis/prueba_secuencias.py` `analisis/secuencias.py` `analisis/orden.py` `analisis/anadido_secuencias_por_cara.py`
- **Semilla:** 20270007
- **Orden:** `python3 -I analisis/prueba_secuencias.py . calibrar ; python3 -I analisis/prueba_secuencias.py . comprobar ; python3 -I analisis/anadido_secuencias_por_cara.py .`
- **Resultados:** `resultados/prueba_secuencias.csv` `resultados/prueba_secuencias_lista.csv` `resultados/prueba_secuencias_calibracion.csv` `resultados/prueba_secuencias_veredicto.json` `resultados/prueba_secuencias_por_cara.csv`
- **Predicción sellada:** `resultados/prueba_secuencias_prediccion.json`

**Antes de mirar.** La prueba 4 mide el orden entre un signo y el siguiente. Aquí se cuentan las secuencias de tres signos (ternas) que se
repiten en 3b, 8a, 4a y 5a, y se comparan con las que saldrían cambiando el tercer signo entre ternas con el mismo signo central: ese cambio
conserva todas las parejas de vecinos. Controles: con textos reales del mismo tamaño, la prueba responde que sí entre el 96 y el 100 % de las
veces; con textos simulados que solo siguen las parejas del libro, el 0,7 %. Predicciones: P1, el libro repite más de lo que explican las
parejas (p ≤ 0,01); P2, menos que el árabe por letras; P3, alguna terna sale cinco veces o más, en tres caras o más. Ya visto: un lector de
la 4a había señalado una secuencia repetida en cinco renglones. Sellada en el commit `850b026`.

**Resultado.** **Sí: 174 repeticiones, frente a unas 132 esperadas.** Las tres predicciones se cumplen.

| Caso | Ternas | Repetidas | Esperadas | z | p |
|---|:---:|:---:|:---:|:---:|:---:|
| Las cuatro caras | 822 | 174 | 131,9 | 6,5 | 0,0002 |
| Solo 3b | 249 | 45 | 32,4 | 3,9 | 0,0002 |
| Solo 8a | 192 | 13 | 6,2 | 3,8 | 0,0012 |
| Solo 4a | 201 | 15 | 10,9 | 1,5 | 0,092 |
| Solo 5a | 180 | 17 | 12,4 | 1,7 | 0,064 |
| Sin D1 ni colas I, D y O | 271 | 60 | 46,4 | 4,1 | 0,0004 |

- En los textos reales, z tiene una mediana de entre 5,5 y 9,1 según el texto; el árabe por letras, 8,2.
- La terna más repetida sale 7 veces. La cara 3b repite además una secuencia de cuatro signos seis veces.
- Añadido después de verlo: no se debe a mezclar caras distintas (z = 6,2 comparando cada cara solo consigo misma) ni a la 3b (z = 4,7 sin
  ella).
- Añadido después de verlo: la secuencia más larga que comparten dos caras tiene 6 signos. No basta para decidir: los textos reales
  comparten entre 7 y 8, y los que solo siguen las parejas, unos 5 (p = 0,13).

**Límite.**

- Repetir secuencias es lo que hace una lengua con sus palabras, pero también quien rellena una lámina copiando trozos anteriores. La
  prueba 11 compara las dos cosas.
- En 4a y 5a, por separado, la señal no llega al umbral.
- La lista de secuencias no es una lista de palabras: no se sabe dónde empiezan ni acaban.

### Prueba 8 · ¿Se mantiene el acuerdo en otras dos caras? (2026-12-23)

- **Scripts:** `analisis/prueba_otras_dos_caras.py` `analisis/transcripcion.py` `analisis/recortar_renglones.py`
- **Semilla:** 20270008
- **Orden:** `python3 -I analisis/prueba_otras_dos_caras.py . calibrar ; python3 -I analisis/prueba_otras_dos_caras.py . comprobar`
- **Resultados:** `resultados/prueba_otras_dos_caras.csv` `resultados/prueba_otras_dos_caras_seguros.csv` `resultados/prueba_otras_dos_caras_confusiones.csv` `resultados/prueba_otras_dos_caras_veredicto.json` `resultados/prueba_otras_dos_caras_4b_pasada1.csv` `resultados/prueba_otras_dos_caras_4b_pasada2.csv` `resultados/prueba_otras_dos_caras_5b_pasada1.csv` `resultados/prueba_otras_dos_caras_5b_pasada2.csv`
- **Predicción sellada:** `resultados/prueba_otras_dos_caras_prediccion.json`

**Antes de mirar.** Como la prueba 5, con las caras 4b y 5b y la [versión 3 del protocolo](analisis/protocolo_transcripcion_v3.md), que añade
los códigos OB y SL y aclara cuándo una barra junto a una vertical alta es un signo o dos. Leen dos lectores de Opus por cara, cada uno en su
carpeta. Predicciones: P1, el 80 % o más en la forma; P2, también en cada cara; P3, más que el 86,5 % de la prueba 5; P4, el 97 % o más donde
nadie duda; P5, la confusión de GR con HD baja de 8 casos a 4 o menos. Sellada en el commit `26ab892`.

**Resultado.** Acuerdo del **90 % en la forma** (4b, 90 %; 5b, 89 %). Las cinco predicciones se cumplen.

- Hay 635 signos emparejados y 11 que solo ve un lector. Donde nadie duda, coinciden en el 99 % (471 signos).
- La confusión de GR con HD desaparece. La más frecuente es ahora GR con UN, con 4 casos.
- En la 4b los dos lectores cuentan los mismos signos en los diez renglones. Se revisó qué archivos abrió cada uno: ninguno vio la lectura del
  otro. Discrepan en la forma de uno de cada diez.
- **Hallazgo:** en la 5b hay tres signos grabados entre dos renglones, encima del cuarto, con su propia línea. Los dos lectores los vieron por
  separado. Parecen un añadido o una corrección; no se sabe cuál de las dos cosas.

**Límite.**

- Todos los lectores son del mismo modelo: vale lo dicho en la prueba 2.
- Las caras son distintas de las de la prueba 5, así que la mejora puede deberse en parte a que se lean mejor.
- El protocolo no prevé los signos entre renglones. Se anotaron en el renglón 4 según su posición.

### Prueba 9 · ¿Reaparecen en 4b y 5b las secuencias de las otras caras? (2026-12-23)

- **Scripts:** `analisis/prueba_secuencias_nuevas.py` `analisis/secuencias.py` `analisis/orden.py`
- **Semilla:** 20270009
- **Orden:** `python3 -I analisis/prueba_secuencias_nuevas.py . calibrar ; python3 -I analisis/prueba_secuencias_nuevas.py . comprobar`
- **Resultados:** `resultados/prueba_secuencias_nuevas.csv` `resultados/prueba_secuencias_nuevas_controles.csv` `resultados/prueba_secuencias_nuevas_calibracion.csv` `resultados/prueba_secuencias_nuevas_lista.csv` `resultados/prueba_secuencias_nuevas_veredicto.json`
- **Predicción sellada:** `resultados/prueba_secuencias_nuevas_prediccion.json`

**Antes de mirar.** En 3b, 8a, 4a y 5a se aprende cuánto ayuda conocer los dos signos anteriores, y no solo uno, para acertar el siguiente.
Después se mide esa ayuda en 4b y 5b. Tiene que ganar a dos rivales que conservan las parejas de vecinos: las ternas de 4b y 5b con el tercer
signo cambiado (p) y 1.000 aprendizajes con ternas falsas (p de ternas falsas). La medida se eligió con los controles, antes de transcribir:
contar solo ternas ya vistas detectaba bastantes menos textos reales. Aun así, con este tamaño solo se detecta entre el 40 y el 82 % de los
textos reales, así que un «no» habría dicho poco; con textos que solo siguen las parejas no hubo ningún falso aviso en 100. Predicciones: P1,
reaparecen (los dos p ≤ 0,01); P2, al menos la mitad de las 7 ternas más repetidas sale en 4b o 5b; P3, con menos fuerza que en el árabe por
letras. Sellada en el commit `f1384a3`, antes de transcribir 4b y 5b.

**Resultado.** **Sí, y con más fuerza de la esperada.** Se cumplen P1 y P2 (salen 5 de las 7 ternas); **falla P3**.

| Caso | Ternas | z | p | p de ternas falsas |
|---|:---:|:---:|:---:|:---:|
| 4b y 5b | 426 | 8,0 | 0,0002 | 0,001 |
| Solo 4b | 228 | 6,5 | 0,0002 | 0,001 |
| Solo 5b | 198 | 4,5 | 0,0002 | 0,001 |

- En textos reales del mismo tamaño, z tiene una mediana de entre 2,9 y 4,8, y el 95 % queda por debajo de 7,7. El libro la supera: repite
  las mismas secuencias más que un trozo corriente de esos textos.
- Añadido después de verlo (script de la prueba 11): 4b y 5b comparten con las otras caras 8 secuencias de cinco signos o más, la mayor de 7.
  Es lo habitual en castellano (7,7 de media) y más que en el árabe por letras (2,9; solo el 4 % llega a 8). Con las parejas de vecinos solas
  saldrían 2.

**Límite.**

- Que un texto se repita más que la prosa corriente encaja con fórmulas religiosas, con un tema único y también con alguien que recicla los
  mismos trozos. La prueba no los separa.
- Parte del orden puede venir de la transcripción: si un signo del grabador se anota como dos o tres códigos, esos códigos irán siempre juntos.
- Las secuencias no son palabras: no se sabe dónde empiezan ni acaban.

### Prueba 10 · ¿En qué sentido se grabaron los renglones? (2026-12-23)

- **Scripts:** `analisis/prueba_sentido.py` `analisis/secuencias.py`
- **Semilla:** 20270010
- **Orden:** `python3 -I analisis/prueba_sentido.py . calibrar ; python3 -I analisis/prueba_sentido.py . comprobar`
- **Resultados:** `resultados/prueba_sentido.csv` `resultados/prueba_sentido_huecos.csv` `resultados/prueba_sentido_calibracion.csv` `resultados/prueba_sentido_veredicto.json`
- **Predicción sellada:** `resultados/prueba_sentido_prediccion.json`

**Antes de mirar.** Dos huellas del final de un renglón: los signos se aprietan porque falta sitio, o sobra un hueco desigual hasta el borde.
Se comparan los dos lados de los 37 renglones de 3b, 8a, 4a y 5a, descontando lo que suele ocupar cada forma. Controles: si los signos
estuvieran un 10 % más apretados en un lado, se vería el 87 % de las veces; barajando los huecos, sale un falso aviso el 1,5 %. Predicciones:
P1, no se ven apretados en ningún lado; P2, el hueco al borde es mayor a la izquierda (p ≤ 0,01); P3, y también más desigual. Se fijó antes
que un hueco mayor y más desigual a la izquierda apoya que se grabó de derecha a izquierda. Ya visto: las fotos, con huecos a la izquierda en
varios renglones de 4a y 5a. Sellada en el commit `6867fb7`.

**Resultado.** **Un indicio débil de derecha a izquierda.** Las tres predicciones se cumplen, aunque la tercera solo pedía el signo de la
diferencia.

| Medida | Valor | p |
|---|:---:|:---:|
| Signos más apretados en un lado (derecha menos izquierda, logaritmo) | 0,007 | 0,86 |
| Hueco al borde, izquierda menos derecha (fracción del renglón) | 0,017 | 0,003 |
| Desigualdad del hueco, izquierda menos derecha | 0,011 | 0,08 |

- El hueco medio es del 5,5 % del renglón a la izquierda y del 3,8 % a la derecha.
- La diferencia viene de 4a (p = 0,005) y 5a (p = 0,04). En 3b no es clara (p = 0,21) y en 8a no existe (p = 0,56).

**Límite.**

- La predicción se hizo después de ver las fotos: los huecos de 4a y 5a ya se habían notado.
- El hueco puede deberse a otra cosa: el agujero de la lámina, la forma del borde o la luz, que siempre viene del mismo lado.
- El sentido de la escritura sigue **sin verificar**.

### Prueba 11 · ¿Se parece más a una lengua o a un texto inventado con reglas sencillas? (2026-12-23)

- **Scripts:** `analisis/prueba_lengua_o_invento.py` `analisis/secuencias.py` `analisis/orden.py` `analisis/anadido_otros_inventos.py`
- **Semilla:** 20270011
- **Orden:** `python3 -I analisis/prueba_lengua_o_invento.py . calibrar ; python3 -I analisis/prueba_lengua_o_invento.py . comprobar ; python3 -I analisis/anadido_otros_inventos.py .`
- **Resultados:** `resultados/prueba_lengua_o_invento.csv` `resultados/prueba_lengua_o_invento_sin_un_rasgo.csv` `resultados/prueba_lengua_o_invento_calibracion.csv` `resultados/prueba_lengua_o_invento_veredicto.json` `resultados/prueba_lengua_o_invento_otros.csv` `resultados/prueba_secuencias_nuevas_largas.csv`
- **Predicción sellada:** `resultados/prueba_lengua_o_invento_prediccion.json`

**Antes de mirar.** Un clasificador aprende a separar dos grupos con cinco medidas de orden y repetición, ninguna de las cuales mira qué signo
es cada uno. Lenguas: árabe y castellano, también con dos signos por letra. Inventos hechos por ordenador: signos al azar sin repetirse,
costumbres entre vecinos y copia de trozos anteriores con cambios. En la calibración acierta el 99 %. Los textos con dos signos por letra y el
modelo con una nube por fuente se añadieron antes de sellar, porque un clasificador lineal fallaba con ellos. Predicciones: P1, acierta el 90 %
o más de los controles; P2, el libro queda del lado de la lengua; P3, y dentro de lo normal en ese grupo. Sellada en el commit `d3fa1f3`,
antes de transcribir 4b y 5b.

**Resultado.** **El libro se parece a una lengua y no a esos tres inventos**, pero **la prueba no descarta otros más elaborados**. Las tres
predicciones se cumplen.

| Texto | Vecinos (z) | A dos signos (z) | Ternas (z) | Repetidos seguidos, entre los esperados |
|---|:---:|:---:|:---:|:---:|
| **Libro Mudo, seis caras** | **18,2** | **6,2** | **10,3** | **0,35** |
| Árabe, letras | 20,4 | 7,5 | 10,9 | 0,32 |
| Árabe, letras, dos signos por letra | 10,7 | 3,1 | 3,9 | 0,30 |
| Castellano, letras | 38,4 | 12,8 | 7,4 | 0,34 |
| Inventado: azar sin repetirse | 3,0 | 1,8 | 0,7 | 0,11 |
| Inventado: costumbres entre vecinos | 19,6 | 1,0 | 0,2 | 0,97 |
| Inventado: copia con cambios | 6,1 | 2,9 | 5,1 | 0,32 |

*Para los controles, mediana de 120 textos con el mismo trazado que el libro.*

- El clasificador acierta el 99,6 % de los controles y da al libro una probabilidad de lengua de 1,00, redondeada. El 89 % de los textos de lengua queda
  más lejos de su grupo que el libro; de los inventados, ninguno queda tan lejos del suyo. No cambia al quitar una medida cualquiera.
- De los textos probados, el que más se le parece en estas medidas es el **árabe contado por letras**. No es una identificación: no se han
  probado otras lenguas.
- Añadido después de verlo: tampoco cambia sin la cara 3b ni con la primera lectura sola.
- **Añadido después de verlo, y lo más importante:** si alguien inventa un repertorio de entre 30 y 300 palabras sin sentido y las repite, el
  clasificador lo toma por lengua el 99 % de las veces. Si sigue costumbres que miran los dos signos anteriores, el 96 %.

**Límite.**

- La probabilidad de 1,00 solo compara los dos grupos que se le enseñaron. **No es la probabilidad de que el libro tenga un mensaje.**
- Un falsario que repitiera palabras inventadas daría lo mismo. Eso es lo que hay que separar ahora (prueba 12).
- Los inventos son de ordenador; faltan textos inventados por personas.

### Pruebas preparadas (12 a 16)

Diseñadas el 2026-12-23. No necesitan descargas. Cada una sellará su predicción antes de comprobarla.

| N | Pregunta | Controles | Qué la refutaría | Datos |
|:---:|---|---|---|---|
| 12 | ¿Se distingue una lengua de un repertorio de palabras inventadas que se repiten? | Positivo: textos reales, a los que siguen apareciendo palabras nuevas y variantes de las ya vistas. Negativo: repertorios inventados, también evitando repetirse | Que los dos controles no se separen con este tamaño, o que el libro quede entre ambos | Las seis caras |
| 13 | ¿Se puede cortar el texto en unidades parecidas a palabras? | Positivo: textos reales sin espacios, cuyos cortes se conocen. Negativo: textos que solo siguen las parejas de vecinos | Que los cortes no acierten en los textos reales, o que no se repitan en caras no usadas | Las seis caras |
| 14 | ¿Hay signos que sean variantes de uno mismo? | Positivo: formas árabes de una misma letra y textos con dos signos por letra. Negativo: letras distintas | Que no se recuperen las variantes conocidas de los controles | Las seis caras |
| 15 | ¿Se mantiene el acuerdo en otras dos caras, la 6a y la 6b? | Como en las pruebas 5 y 8 | Un acuerdo menor del 80 % | Fotos ya guardadas |
| 16 | ¿Encaja una clave sencilla, un signo por letra, en árabe o en castellano? | Positivo: textos reales escritos con signos cambiados, del mismo tamaño. Negativo: textos inventados y claves al azar | Que la clave hallada en cuatro caras no valga en las demás. Sin eso no se propondrá ninguna lectura | Resultados de la 14 y la 15 |

Pendiente de la persona usuaria:

- permiso para descargar la foto del renglón del libro 16, que según su propio texto tiene 22 letras;
- una lectura humana de unos renglones, el mejor control que falta.

## Decisiones

| Fecha | Decisión | Motivo |
|:---:|---|---|
| 2026-12-23 | Fotos, PDF y textos de referencia fuera de git | Pesan unos 135 MB y ya están publicados; quedan la URL y la huella de cada uno |
| 2026-12-23 | Numerar las pruebas desde la 0 | La medida previa se distingue de las pruebas sobre el Libro Mudo, que empezarán en la 1 |
| 2026-12-23 | Anotar cuerpo, cola y puntos por separado | El número de signos distintos se puede contar con varias definiciones sin volver a transcribir |
| 2026-12-23 | Seguir con la transcripción | El acuerdo de la prueba 1 (92 %) supera el umbral del 80 % |
| 2026-12-23 | Trabajar con los signos en que coinciden dos lecturas y cortar la cadena en los demás | El otro lector coincide en el 92 % de los signos seguros y en el 64 % de los dudosos (prueba 2) |
| 2026-12-23 | Versión 2 del protocolo, en archivo aparte | La 1 quedó sellada con la prueba 1 |
| 2026-12-23 | Versión 3 del protocolo, también en archivo aparte | La 2 quedó sellada con la prueba 5 |
| 2026-12-23 | Medir en la prueba 9 cuánto ayudan dos signos anteriores, en vez de contar ternas ya vistas | Con los controles, la primera medida detectaba bastantes menos textos reales |
| 2026-12-23 | Introducción en HTML; el resto, sin informes HTML por ahora | Con pocas pruebas bastan este registro y los README |

## Reproducir

Desde la raíz del repositorio, con Python 3.11 y numpy 2.4. Antes hay que tener los archivos de
[`datos/PROCEDENCIA.md`](datos/PROCEDENCIA.md).

```bash
python3 -I analisis/descargar_laminas.py . XVII          # fotos: 115,6 MB; si ya están, solo comprueba las huellas
python3 -I analisis/potencia.py .                        # prueba 0, alrededor de un minuto
python3 -I analisis/recortar_renglones.py .              # recortes de las seis caras, unos segundos
python3 -I analisis/generar_cartilla.py .                # figuras/cartilla_signos.png; con «. _v2» o «. _v3», las otras versiones
python3 -I analisis/prueba_acuerdo_transcripcion.py . calibrar
python3 -I analisis/prueba_acuerdo_transcripcion.py . comprobar   # prueba 1, unos 40 s
python3 -I analisis/prueba_otros_lectores.py . comprobar          # prueba 2, un minuto
python3 -I analisis/prueba_signos_distintos.py . comprobar        # prueba 3, unos segundos
python3 -I analisis/prueba_orden_signos.py . calibrar             # prueba 4, 15 s; después, «comprobar»
python3 -I analisis/anadido_orden_otro_lector.py .                # añadido a la prueba 4
python3 -I analisis/prueba_caras_nuevas.py . comprobar            # prueba 5, unos segundos
python3 -I analisis/prueba_reglas_nuevas_caras.py . comprobar     # prueba 6, 20 s
python3 -I analisis/prueba_secuencias.py . comprobar              # prueba 7, unos segundos; «calibrar», 12 s
python3 -I analisis/anadido_secuencias_por_cara.py .              # añadido a la prueba 7
python3 -I analisis/prueba_otras_dos_caras.py . comprobar         # prueba 8, unos segundos
python3 -I analisis/prueba_secuencias_nuevas.py . comprobar       # prueba 9, 20 s
python3 -I analisis/prueba_sentido.py . comprobar                 # prueba 10, unos segundos
python3 -I analisis/prueba_lengua_o_invento.py . comprobar        # prueba 11, 25 s
python3 -I analisis/anadido_otros_inventos.py .                   # añadido a las pruebas 9 y 11, un minuto
python3 -I analisis/generar_intro.py .                   # informes/intro_es.html e intro_en.html
python3 -I analisis/construir_indice_pruebas.py .        # docs/pruebas.csv
python3 -I analisis/verificar_resultados.py . comprobar  # compara resultados/ con sus huellas
python3 -I analisis/verificar_resultados.py . repetir 0  # repite la prueba en una carpeta temporal y compara
```
