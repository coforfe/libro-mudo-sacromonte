# Libro Mudo del Sacromonte: un estudio reproducible

[English](README.md) · **Español**

> **Estado: transcritas las once caras con texto. Se parece a una lengua más que a los inventos que hemos probado, pero no encaja en él
> ninguna clave sencilla.** Nada está leído ni descifrado.

**[Introducción: qué es el Libro Mudo, quién ha intentado leerlo y dónde estamos](informes/intro_es.html)** (HTML: hay que
descargarlo y abrirlo en el navegador)

**Ir a:** [Cambios recientes](#cambios-recientes-y-conclusiones) · [Pruebas](#todas-las-pruebas-en-orden) ·
[Lo siguiente](#lo-siguiente) · [Límites](#límites) · [Cómo reproducirlo](#cómo-reproducirlo)

## Resumen

*Última actualización: 24 de diciembre de 2026.*

![Mitad superior de la cara 3b: cinco renglones de signos geométricos con puntos, grabados sobre líneas incisas](figuras/xvii_3b_detalle.jpg)

*Cara 3b, mitad superior. Foto: G. A. Wiegers y P. S. van Koningsveld (Brill, 2023),
[figshare 24138933](https://doi.org/10.6084/m9.figshare.24138933.v1), CC BY 4.0; recortada y con el contraste ajustado.*

- **Qué es.** Uno de los libros plúmbeos del Sacromonte: láminas de plomo grabadas, casi todas en árabe, que aparecieron en
  Granada a finales del siglo XVI y que el papa Inocencio XI condenó en 1682. Este, el número 17, se halló a finales de 1597. Lo
  llamaron «mudo» porque casi todo está en una escritura que nadie ha sabido leer.
- **Quién lo hizo.** Los plomos se consideran una falsificación de la época, ligada a los moriscos granadinos. Los editores de
  2024 creen muy probable que su autor principal fuera el traductor morisco Miguel de Luna. Es su conclusión, no un hecho
  probado.
- **La hipótesis de partida es que no haya mensaje.** Los editores se inclinan por una falsa escritura cifrada, sin
  significado, porque tiene muchos más signos distintos que letras el alfabeto árabe. No dan el recuento, así que se puede
  comprobar. Si se confirma, «no hay mensaje» será un resultado tan válido como otro.
- **Cuánto hay.** 98 renglones en 11 caras, contados en las 30 fotos publicadas. Son unos 3.050 signos, según las dos
  lecturas.
- **Se puede transcribir, con cautela.** Dos lecturas del mismo modelo coinciden en el 89 % de los signos, entre el 81 y el 98 % según la cara; un
  modelo distinto, en el 79 % (prueba 2).
- **Cada signo depende del anterior, y con las mismas reglas en caras distintas** (pruebas 4 y 6). Es un orden parecido al del árabe
  contado por letras.
- **También se repiten secuencias enteras, y reaparecen en caras nuevas** (pruebas 7, 9, 13 y 21). Así se comporta una lengua. Un
  repertorio sencillo de palabras inventadas da otra cosa; uno hecho a medida podría pasar (prueba 12).
- **No encaja una clave sencilla.** No funciona cambiar cada signo por una letra en ninguna de las seis lenguas probadas, ni en dos maneras de
  escribir castellano con letras árabes (pruebas 16, 18 y 23). Tampoco si algunos signos no dicen nada (prueba 19) o si cada uno vale por
  una sílaba (prueba 24).
- **Los puntos no son al azar.** Unas formas los llevan casi siempre y otras casi nunca (prueba 25).
- **El texto cambia de una cara a otra** más que un solo texto seguido (prueba 26).
- **El número de signos no descarta un alfabeto.** Hay más signos distintos que letras, pero menos que formas tienen las letras árabes
  según su posición (prueba 3).
- **Es viable.** Con ese tamaño se puede detectar si hay orden entre signos vecinos, incluso con un 20 % de errores de
  transcripción (prueba 0). **Orden no quiere decir lengua:** un texto inventado a mano también puede tenerlo.

Es un proyecto hermano de las [pruebas del manuscrito Voynich](https://github.com/coforfe/voynich-decipherment-tests) y sigue el
mismo método: controles positivos y negativos, predicciones selladas antes de comprobarlas, semillas fijas y procedencia de cada
archivo externo.

## Cambios recientes y conclusiones

*Lo último, arriba. Los apartados anteriores se conservan debajo, tal como se escribieron.*

---

### Pruebas 22 a 26 · 24 de diciembre de 2026

**En una frase:** los puntos siguen reglas y el texto cambia de una cara a otra, pero ninguna clave aguanta, ni con letras ni con sílabas.

- **Los lectores fallan en uno de cada diez signos, y casi siempre en los mismos** (prueba 22). Se midió con renglones dibujados, de solución
  conocida. En los poco gastados fallan un 2 %; en los muy gastados, entre un 20 y un 24 %.
- **Ninguna clave se sostiene con las once caras** (prueba 23). Ahora el método detecta casi todas las claves de los controles, también con dos
  signos por letra. Tres combinaciones pasaron el umbral por poco, y las tres cayeron al buscar la clave con otras caras.
- **Tampoco encajan sílabas** (prueba 24), en cinco lenguas.
- **Los puntos dependen de la forma del signo** (prueba 25). De las 24 formas más usadas, 11 no los llevan casi nunca y 5 los llevan más del 80 % de
  las veces. En árabe también hay letras con puntos y letras sin ellos.
- **El texto no es igual en todas las caras** (prueba 26). La diferencia es mayor que en un solo texto seguido y no parece venir de la lectura.

**Predicciones que fallaron.** Ocho de 14. Tres en la 22: los lectores coinciden más de lo esperado, también en los errores. Dos en la 23, por las tres
falsas alarmas. Una en la 25: los puntos dependen un poco del lugar en el renglón. Dos en la 26: no se esperaba tanta diferencia entre caras.

**Lo que no se puede afirmar.** Que los puntos distingan letras: una regla de adorno daría casi lo mismo. Ni por qué cambia el texto entre caras: puede
ser el asunto, unas fórmulas repetidas, otra mano u otra manera de inventar. Tampoco que no haya mensaje.

---

### Pruebas 17 a 21 · 23 de diciembre de 2026

**En una frase:** las once caras con texto están transcritas, y sigue sin aparecer una clave, tampoco con más lenguas ni con signos de relleno.

- **Transcripción completa** (prueba 21): 98 renglones y unos 3.050 signos. En las tres últimas caras las lecturas coinciden en el 87 %; en la
  7b, muy gastada, en el 81 %.
- **Las secuencias repetidas vuelven a aparecer en caras nuevas** (prueba 21), por tercera vez: 54 veces, frente a unas 37 esperadas.
- **No encaja una clave en castellano con letras árabes, italiano, catalán ni hebreo** (prueba 18). En las 30 combinaciones, la clave predice peor
  que no tener ninguna.
- **Tampoco si hay signos de relleno**, que no digan nada (prueba 19).
- **¿Son de fiar esos noes?** (prueba 17). Con un signo por letra, sí: el método aguanta un 10 % de errores de lectura y casi siempre un 20 %.
  Con dos signos por letra, mucho menos.
- **La cola depende de los signos vecinos** (prueba 20). No queda claro si es parte de la letra o si cambia según la posición, como en árabe.

**Predicciones que fallaron.** Cinco de 17. Tres en la prueba 17: el método aguanta algo menos de lo esperado, y el otro modelo se aparta más de
nuestra lectura. Una en la 18: varias búsquedas llegaron a la misma clave, aunque la clave no servía. Una en la 20: la cola también depende
un poco del lugar en el renglón, quizá porque el borde no deja verla bien.

**Lo que no se puede afirmar.** Que no haya mensaje. Quedan por probar las sílabas y varios signos por letra con más texto. El castellano con letras
árabes solo se ha probado con una ortografía, y con otra el método casi no lo detecta. Tampoco se sabe cuántos errores comparten los lectores.

---

### Pruebas 12 a 16 · 23 de diciembre de 2026

**En una frase:** el texto sigue pareciéndose a una lengua cuando se compara con inventos más elaborados, pero cambiar cada signo por una letra
no funciona en ninguna de las lenguas probadas.

- **Se parece a una lengua más que a seis tipos de invento** (prueba 12), incluidos los repertorios de palabras sin sentido que engañaban a la prueba
  11. Los 15 textos más parecidos son árabes. Añadido después: dos inventos hechos a medida sí se le acercan a veces.
- **No encaja una clave sencilla** (prueba 16). En las 24 combinaciones probadas, la mejor clave predice peor que no tener ninguna. En
  textos reales del mismo tamaño, el método recupera casi todas las letras.
- **La cola cambia el uso del signo** (prueba 14). Los signos con el mismo cuerpo y distinta cola no son dos maneras de escribir lo mismo.
- **No se puede cortar en palabras** (prueba 13): en textos reales, dos de cada tres cortes salen mal. Las secuencias repetidas sí reaparecen
  en las dos caras nuevas.
- **La transcripción aguanta** (prueba 15): un 89 % de acuerdo en 6a y 6b.

**Predicciones que fallaron.** Tres de 17. Dos en la prueba 14: se esperaba que los signos de igual cuerpo se usaran de forma parecida. Una en la
16: una de las 24 claves pasó el umbral por muy poco. Al repetir la búsqueda sale cada vez una clave distinta, así que se explica por azar.

**Lo que no se puede afirmar.** Que no haya mensaje: quedan por probar signos que no digan nada, sílabas, otras lenguas y castellano escrito con
letras árabes. Tampoco que lo haya, ni que la lengua sea el árabe. Y si los lectores comparten muchos errores, la prueba 16 podría no ver una
clave que existe.

---

### Pruebas 7 a 11 · 23 de diciembre de 2026

**En una frase:** el texto repite secuencias como una lengua y no como los inventos más sencillos, pero todavía no se puede distinguir de
unas palabras inventadas que se repiten.

- **Se repiten secuencias de tres signos** (prueba 7): 174 veces, frente a unas 132 que explicaría el orden entre vecinos.
- **Reaparecen en caras nuevas** (prueba 9). Lo aprendido en cuatro caras sirve en 4b y 5b, transcritas después de sellar la predicción, y con
  más fuerza que en casi todos los textos de comparación.
- **Se parece a una lengua y no a tres inventos sencillos** (prueba 11): signos al azar, costumbres entre vecinos y copia con cambios. De lo
  que se ha probado, lo más parecido es el árabe contado por letras. No es una identificación: solo se ha comparado con árabe y castellano.
- **Esa prueba tiene un agujero.** Añadido después: un repertorio de palabras sin sentido que se repiten pasa por lengua el 99 % de las veces.
- **La transcripción mejora** (prueba 8): un 90 % de acuerdo en 4b y 5b. En la 5b aparecen tres signos grabados entre dos renglones.
- **El sentido sigue sin saberse** (prueba 10). Los huecos junto al borde dan un indicio débil de derecha a izquierda, solo en dos caras.

**Predicciones que fallaron.** Una de 17: se esperaba que las secuencias reaparecieran con menos fuerza que en árabe, y fue con más.

**Lo que no se puede afirmar.** Que haya un mensaje, ni que la lengua sea el árabe. Tampoco que las secuencias repetidas sean palabras.

---

### Pruebas 2 a 6 · 23 de diciembre de 2026

**En una frase:** los signos siguen un orden, y ese orden se repite en caras que no se habían mirado; no se sabe si es el de una lengua.

- **Hay orden entre signos vecinos** (prueba 4). Al barajarlos 5.000 veces, nunca salió tanto. Aparece también en la lectura de otro modelo.
- **El orden es del libro, no de dos caras** (prueba 6). Las reglas aprendidas en 3b y 8a valen en 4a y 5a, transcritas después de sellar
  la predicción. Tienen una fuerza parecida a la del árabe por letras y menor que la del castellano.
- **El recuento de signos queda en medio** (prueba 3). Hay 41 formas sin contar los puntos; en trozos iguales, el árabe tiene unas 19 por
  letras y unas 49 según la posición. Tener más signos que letras no basta para descartar un alfabeto.
- **La transcripción aguanta en caras nuevas** (prueba 5): un 87 % de acuerdo en 4a y 5a.
- **Pero depende del lector** (prueba 2). Otro modelo de Claude coincide en el 79 %, por debajo del 80 % fijado. En los signos sin duda
  sube al 92 %.

**Predicciones que fallaron.** Ninguna de las 21.

**Lo que no se puede afirmar.** Que haya una lengua, ni que sea árabe: quien inventa una escritura a mano también coge costumbres. Tampoco
que la lectura sea la correcta, porque todos los lectores son modelos de Claude. Falta una lectura humana.

---

### Prueba 1 · 23 de diciembre de 2026

![Cartilla con un ejemplo real de cada forma: 21 cuerpos y 5 colas](figuras/cartilla_signos.png)

*Las formas con que se transcribe: cuerpos sobre la línea y colas bajo ella. Son códigos descriptivos, no letras. Fotos: Wiegers y Van
Koningsveld (Brill, 2023), CC BY 4.0; recortadas y con la luz igualada.*

**En una frase:** dos lecturas independientes de las caras 3b y 8a dan casi lo mismo, así que se puede seguir transcribiendo.

- **Coinciden en el 92 % de los signos** (cuerpo y cola). El mínimo para seguir era el 80 %, y por azar saldría un 6 %.
- **Donde ningún lector dudó, coinciden:** 415 de 416 signos. Las diferencias están casi todas donde alguno dudó.
- **Hay más formas que letras árabes:** 33 vistas dos o más veces, frente a 28 letras. Todavía no da la razón a los editores, porque las
  letras árabes cambian de forma según su posición. Lo mide la prueba 3.

**Predicciones que fallaron.** Una de cuatro: se esperaba un acuerdo de entre el 60 y el 80 %, y fue mayor.

**Lo que no se puede afirmar.** Que la lectura sea la correcta. Los cuatro lectores son el mismo modelo de Claude y pueden compartir
errores; la prueba 2 lo comprobará con otros. Las dos caras son, además, de las más claras.

---

### Estudio de viabilidad · 23 de diciembre de 2026

**En una frase:** hay texto suficiente y las fotos se leen bien, pero hay que transcribirlo desde cero.

- **Las 30 fotos, revisadas una a una.** 11 caras tienen renglones de esta escritura, 11 tienen sellos de Salomón y 8 están lisas.
- **La edición de 2024 no transcribe la escritura.** Solo edita la cara 1a, un poema en árabe legible sobre un sello.
- **Hay otras dos muestras cortas** de la misma escritura: una línea en el libro 16 y seis en un sello del libro 18.
- **Hay una pista que se puede medir.** El propio libro 16 dice que su línea tiene 22 letras; se pueden contar en la foto.

**Lo que no se puede afirmar.** Nada sobre su contenido: ni que haya un mensaje ni que no lo haya.

El detalle, con las páginas de la edición, está en [`informe_viabilidad.md`](informe_viabilidad.md).

## Todas las pruebas, en orden

La prueba 0 es una medida previa hecha con otros textos. Las pruebas sobre el Libro Mudo empiezan en la 1.

| Prueba | Pregunta | Veredicto |
|:---:|---|---|
| 0 | ¿Basta el texto para detectar orden entre signos? | **Sí**, si la transcripción no pasa de un 20 % de errores |
| 1 | ¿Coinciden dos transcripciones independientes? | **Sí**, en el 92 % de los signos; con otro modelo baja (prueba 2) |
| 2 | ¿Transcribe lo mismo un lector de otro modelo? | **No del todo**: el 79 %, y el 92 % en los signos sin duda |
| 3 | ¿Hay demasiados signos distintos para un alfabeto? | **No está claro**: más que letras, menos que formas tiene el árabe |
| 4 | ¿Depende cada signo del anterior? | **Sí**, con claridad; no demuestra que haya una lengua |
| 5 | ¿Se mantiene el acuerdo en caras nuevas? | **Sí**, en el 87 % de los signos de 4a y 5a |
| 6 | ¿Valen en caras nuevas las reglas de orden de 3b y 8a? | **Sí**, en las dos caras nuevas |
| 7 | ¿Se repiten secuencias de tres signos más de lo esperable? | **Sí**: 174 veces, frente a unas 132 |
| 8 | ¿Se mantiene el acuerdo en otras dos caras? | **Sí**, en el 90 % de los signos de 4b y 5b |
| 9 | ¿Reaparecen en 4b y 5b las secuencias de las otras caras? | **Sí**, y más de lo que se esperaba |
| 10 | ¿En qué sentido se grabaron los renglones? | **No está claro**: indicio débil de derecha a izquierda |
| 11 | ¿Se parece más a una lengua o a un texto inventado con reglas sencillas? | **A una lengua**, pero unas palabras inventadas que se repiten darían lo mismo |
| 12 | ¿Se distingue una lengua de un repertorio de palabras inventadas? | **Sí, y el libro se parece a una lengua**; un invento a medida puede pasar |
| 13 | ¿Se puede cortar el texto en unidades parecidas a palabras? | **No con fiabilidad**; las secuencias repetidas sí reaparecen en 6a y 6b |
| 14 | ¿Hay signos que sean variantes de uno mismo? | **No se han encontrado**: cambiar la cola cambia el uso del signo |
| 15 | ¿Se mantiene el acuerdo en 6a y 6b? | **Sí**, en el 89 % de los signos |
| 16 | ¿Encaja una clave sencilla? | **No**, ni en árabe, ni en castellano, ni en latín |
| 17 | ¿Cuántos errores de lectura aguanta la prueba de la clave? | **Un 10 %, y casi siempre un 20 %**, con un signo por letra; con dos, bastante menos |
| 18 | ¿Encaja una clave en castellano escrito con letras árabes, o en otras lenguas? | **No**; con otra ortografía el método casi no lo detectaría |
| 19 | ¿Hay signos que no digan nada? | **No se han encontrado**: con ellos tampoco encaja ninguna clave |
| 20 | ¿De qué depende la cola? | **De los signos vecinos**; no está claro si es parte de la letra |
| 21 | ¿Se mantienen el acuerdo y las repeticiones en 7a, 7b y 8b? | **Sí**: el 87 % de acuerdo, y las secuencias reaparecen |
| 22 | ¿Cuántos errores cometen de verdad los lectores? | **Uno de cada diez signos**, y casi siempre los dos en lo mismo |
| 23 | ¿Encaja una clave usando las once caras, también con dos signos por letra? | **No**: hubo tres falsas alarmas, descartadas con otras caras |
| 24 | ¿Puede cada signo valer por una sílaba? | **No** en las lenguas en que el método lo detecta |
| 25 | ¿De qué dependen los puntos? | **De la forma del signo**; no están puestos al azar |
| 26 | ¿Es igual el texto en todas las caras? | **No**: cambia más que un solo texto seguido |

## Lo siguiente

1. Prueba 27: buscar una clave distinta en cada cara.
2. Prueba 28: ver si quien grababa copiaba lo que acababa de escribir.
3. Prueba 29: intentar imitar todas las medidas del libro con una sola receta inventada.
4. Prueba 30: contar cuántas letras habría si los puntos distinguen signos.
5. Prueba 31: comprobar si un protocolo más claro reduce los errores.

El diseño de cada una está en [`informe_libro_mudo.md`](informe_libro_mudo.md).

## Límites

- Todas las lecturas son de modelos de Claude, y suelen fallar en los mismos signos (prueba 22). Falta una lectura humana.
- La cara 7b está muy gastada: uno de cada tres signos lleva duda.
- El orden de las láminas y el sentido de la escritura no están verificados. Lo esperable es de derecha a izquierda, si imita al
  árabe.
- La edición cuenta 16 láminas y las fotos muestran 15. No se sabe por qué.
- No se ha encontrado un análisis estadístico anterior, pero la búsqueda fue corta.
- Aquí no se proponen lecturas de palabras sueltas. Una lectura solo contará si la misma clave funciona en láminas que no se usaron
  para obtenerla.

## Dónde leer los resultados

| Archivo | Contenido |
|---|---|
| [`informe_libro_mudo.md`](informe_libro_mudo.md) | Registro de trabajo, prueba a prueba, con cada orden, cada semilla y cada decisión |
| [`informe_viabilidad.md`](informe_viabilidad.md) | Estudio de viabilidad completo |
| [`analisis/recuento_caras.csv`](analisis/recuento_caras.csv) | Contenido y número de renglones de cada cara |
| [`informes/intro_es.html`](informes/intro_es.html) | Introducción: historia, intentos de lectura y situación actual |
| [`analisis/protocolo_transcripcion_v3.md`](analisis/protocolo_transcripcion_v3.md) | Reglas de transcripción y códigos de cada forma, usadas desde la 4b ([versión 1](analisis/protocolo_transcripcion.md), en 3b y 8a; [versión 2](analisis/protocolo_transcripcion_v2.md), en 4a y 5a) |
| [`docs/pruebas.csv`](docs/pruebas.csv) | Índice de las pruebas: título y veredicto (español e inglés), scripts, semillas, resultados y orden para repetirlas |
| [`resultados/`](resultados/) | Resultados en CSV, con sus huellas en `SHA256SUMS` |
| [`datos/PROCEDENCIA.md`](datos/PROCEDENCIA.md) | Origen de cada archivo externo: URL, fecha, licencia y SHA-256 |

## Cómo reproducirlo

Hace falta Python 3.11 con numpy 2.4, scipy 1.17 y numba 0.65. Las fotos (115,6 MB), la edición y los textos de referencia no se incluyen. Las fotos se
bajan con el primer script; los textos de comparación, de las direcciones de [`datos/PROCEDENCIA.md`](datos/PROCEDENCIA.md).

```bash
python3 -I analisis/descargar_laminas.py . XVII
python3 -I analisis/potencia.py .
python3 -I analisis/recortar_renglones.py .
python3 -I analisis/verificar_resultados.py . comprobar
python3 -I analisis/verificar_resultados.py . repetir 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26
```

`repetir` vuelve a ejecutar la prueba en una carpeta temporal y compara el resultado con la huella publicada.

## Créditos

- Fotografías: G. A. Wiegers y P. S. van Koningsveld, *Figures for The Lead Books of the Sacromonte and the Parchment of the Torre
  Turpiana* (Brill, 2023), CC BY 4.0. Los plomos se conservan en la Abadía del Sacromonte, Granada.
- Edición: P. S. van Koningsveld y G. A. Wiegers, *The Lead Books of the Sacromonte and the Parchment of the Torre Turpiana: Granada,
  1588–1606* (Brill, 2024), CC BY 4.0.
- Textos de comparación: OpenITI y Project Gutenberg.

Los análisis se escribieron y ejecutaron con ayuda de Claude (Anthropic) como asistente de programación.

## Licencia

- **Código** (`analisis/`): [MIT](LICENSE).
- **Informes, textos, figuras y resultados:** [CC BY 4.0](LICENSE-CC-BY-4.0.md).
- **Material de terceros:** las fotografías son de sus autores (CC BY 4.0) y los textos de referencia conservan su licencia.
