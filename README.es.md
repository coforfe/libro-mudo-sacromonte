# Libro Mudo del Sacromonte: un estudio reproducible

[English](README.md) · **Español**

> **Estado: transcritas las once caras con texto. Sigue reglas y repite trozos como palabras, pero no encaja en él
> ninguna clave sencilla y no se sabe si es una lengua o un invento.** Nada está leído ni descifrado.

**[Introducción: qué es el Libro Mudo, quién ha intentado leerlo y dónde estamos](informes/intro_es.html)** (HTML: hay que
descargarlo y abrirlo en el navegador)

**Ir a:** [Cambios recientes](#cambios-recientes-y-conclusiones) · [Resumen detallado](#resumen-detallado) · [Pruebas](#todas-las-pruebas-en-orden) ·
[Lo siguiente](#lo-siguiente) · [Límites](#límites) · [Cómo reproducirlo](#cómo-reproducirlo)

## Resumen ejecutivo

*Última actualización: 25 de diciembre de 2026, tras la prueba 94. Lo más nuevo está en [Cambios recientes](#cambios-recientes-y-conclusiones); cada punto,
con más detalle, en el [resumen detallado](#resumen-detallado).*

**Nadie ha leído todavía el Libro Mudo, y nosotros tampoco.** Lo que sí sabemos es que sus signos no están puestos al azar: siguen reglas y forman trozos que
se repiten. Eso puede ser una lengua, pero también un texto inventado con costumbre. Hoy no podemos decir cuál de las dos cosas es.

![Mitad superior de la cara 3b: cinco renglones de signos geométricos con puntos, grabados sobre líneas incisas](figuras/xvii_3b_detalle.jpg)

*Cara 3b, mitad superior. Es uno de los libros de plomo hallados en Granada a finales del siglo XVI. Tiene 98 renglones y unos 3.050 signos como estos. Foto: G. A. Wiegers y
P. S. van Koningsveld (Brill, 2023), [figshare 24138933](https://doi.org/10.6084/m9.figshare.24138933.v1), CC BY 4.0; recortada y con el contraste ajustado.*

### Lo que hemos descubierto

**1. Hay trozos que se repiten, como si fueran palabras.** Son cortos, vuelven casi siempre iguales y suelen estar cerca (pruebas 33, 35, 39 y 59). Aguantan aunque
se cuente con los errores de lectura (prueba 81).

![El mismo trozo de cinco signos recuadrado en las caras 3b, 4a, 4b y 5a](docs/img/resumen/1_trozo_repetido.jpg)

*El mismo trozo de cinco signos en cuatro caras distintas. En todo el libro sale seis veces. Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

**2. Usa unos 38 signos distintos, y la cola cuenta.** Son más que las letras de un alfabeto y menos que las formas que toman las letras árabes (pruebas 3 y 83). Y no cambian de forma
según se unan a sus vecinas, como hacen esas letras (prueba 87). El trazo de
debajo de la línea no es un adorno: con él y sin él son signos distintos (pruebas 74 y 79).

![Tres cuerpos de signo, cada uno sin cola y con ella](docs/img/resumen/2_cola.jpg)

*Tres cuerpos, cada uno primero sin cola y después con ella. El triángulo azul señala el signo. Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

**3. El texto cambia poco a poco a lo largo del libro, pero hay trozos que vuelven.** Las láminas seguidas se parecen más que las lejanas, y cambian también los trozos que se repiten
(pruebas 48 y 82). Encaja con que se grabara más o menos en el orden conocido, o en el contrario.
Algunos faltan en una o más láminas y vuelven después: quien lo hizo no copiaba solo de lo último que había escrito (prueba 90).

![Cuadro con las láminas 3 a 8 comparadas dos a dos; las casillas junto a la diagonal son más oscuras](docs/img/resumen/3_laminas.jpg)

*Las láminas 3 a 8, comparadas dos a dos. Más oscuro: comparten más secuencias de tres signos de lo esperado (prueba 48). Las que más, 7 y 8; las que menos, 3 y 8.*

**4. Ninguna clave sencilla lo abre.** Cambiar cada signo por una letra no da un texto en árabe, castellano, latín, italiano, catalán ni hebreo, ni en castellano
escrito con letras árabes (pruebas 16, 18 y 23). Tampoco con signos de relleno, con sílabas ni con una clave por cara (pruebas 19, 24 y 27). La última búsqueda, con los signos bien contados,
reconoció la clave en los 88 textos de control que la tenían, y en el libro ninguna (prueba 88).

**5. Los renglones parecen acabar en final de palabra** (pruebas 45, 47 y 49). Quien grababa trabajaba con piezas enteras, sean palabras de verdad o inventadas.

**6. No es la letra corriente del taller, y la cuenta de sus autores cuadra.** La portada de este libro lleva un poema en árabe que sí se lee. Los signos mudos no son esas letras, ni en espejo ni del
revés (prueba 92). Otro libro del mismo taller, el 16, enseña un renglón en escritura desconocida y dice que tiene veintidós letras: contamos 22 signos (prueba 94). Falta demostrar que sea
la misma escritura.

![Dos tiras de signos: la de arriba acaba un renglón por la izquierda y la de abajo empieza el siguiente por la derecha](docs/img/resumen/4_veintidos.jpg)

*El pasaje del libro 16, folio 6a: acaba un renglón por la izquierda (arriba) y sigue al principio del siguiente, por la derecha (abajo). En los bordes asoma algo de letra legible. Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas y con la luz igualada.*

### Lo que no sabemos

- **Si hay un mensaje.** Con todas las medidas juntas, el libro cabe entre los textos reales y también entre los inventados (prueba 71). Los editores creen que no lo hay.
- **En qué sentido se escribió** (pruebas 52 y 84), ni qué vale cada signo.
- **Cuánto fallan nuestras lecturas.** Todas son de modelos de Claude. Dos coinciden en el 89 % de los signos; falta la de una persona.

Es un proyecto hermano de las [pruebas del manuscrito Voynich](https://github.com/coforfe/voynich-decipherment-tests) y sigue el
mismo método: controles positivos y negativos, predicciones selladas antes de comprobarlas, semillas fijas y procedencia de cada
archivo externo.

## Cambios recientes y conclusiones

*Lo último, arriba. Los apartados anteriores se conservan debajo, tal como se escribieron.*

---

### Pruebas 92 a 94 · 25 de diciembre de 2026

![Cuatro tiras: un renglón del Libro Mudo, dos lados del sello del libro 18 y un lado del poema legible de la portada](docs/img/pruebas/092_096_dos_escrituras.jpg)

*De arriba abajo: un renglón del Libro Mudo (cara 6b), dos lados del sello del libro 18, con pares de marcas entre los signos (prueba 94), y la letra legible de la portada (cara 1a, prueba 92). Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas y con la luz igualada.*

**En una frase:** cambiamos de enfoque, comparamos el Libro Mudo con lo que el mismo taller dejó legible, y el renglón que decía tener 22 letras tiene 22 signos.

- **Por qué cambiar.** Tras 91 pruebas, medir otra vez la fila de signos ya no separa lengua de invento (prueba 71). Hace falta un apoyo de fuera, y lo hay: los otros libros del mismo taller sí se leen.
- **Los signos no son la letra legible del taller** (prueba 92), ni tal cual, ni en espejo, ni boca abajo, ni girada. Dos de cada tres son barras con patas, triángulos u otras formas que la letra de la portada apenas tiene.
- **El renglón de «22 letras» del libro 16 tiene 22 signos** (prueba 94). Cuatro lectores a ciegas cuentan 23, 21, 21 y 22 en la foto original. En trozos del Libro Mudo igual de largos hay 28 de media, y solo el 9 % tiene de 20
  a 24. En la figura impresa salían 24, o hasta 28, y no se podía decidir (prueba 93).
- **El sello del libro 18 lleva marcas que parecen separadores** (prueba 94, visto después de comprobar): pares de marcas entre grupos de uno a tres signos. En el Libro Mudo casi no existen. Falta su propia prueba.

**Predicciones que fallaron.** Tres de nueve: una en la 93 y dos en la 94. Esperábamos que el sello y el libro 16 se leyeran como el Libro Mudo; comparten la clase de trazos, pero en otra proporción.

**Lo que no se puede afirmar.** Que las tres escrituras sean la misma, aunque los editores lo creen. Tampoco que haya mensaje: también se pueden contar los signos de una escritura inventada. Junto al pasaje del libro 16
quedan tres o cuatro signos que no se supo a qué escritura asignar.

---

### Pruebas 87 a 91 · 24 de diciembre de 2026

![Cuatro renglones: un trozo de seis signos en las caras 4b y 6b, en azul, y otro en las caras 5a y 8a, en naranja](docs/img/pruebas/087_091_vuelven.jpg)

*Dos trozos de seis signos que desaparecen y vuelven idénticos. El azul está en las láminas 4 y 6, y falta en la 5; el naranja, en la 5 y la 8, y falta en la 6 y la 7 (prueba 90). Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

**En una frase:** cada signo no vale por una letra en ninguna de las lenguas probadas, y quien hizo el libro volvía a palabras que llevaba láminas sin usar.

- **Ninguna clave encaja con los signos bien contados** (prueba 88). El método reconoce la clave en los 88 textos de control que la tienen; en el libro, la mejor de 44 combinaciones predice peor que no tener ninguna. Es
  el «no» más firme hasta ahora.
- **Las palabras que se dejan de usar vuelven** (prueba 90). Una receta que solo copia lo reciente se lleva el 2 % del voto; la que recuerda todo, el 62 %, y un texto real, el 36 %.
- **Los signos no son formas de una misma letra según su lugar, como en árabe** (prueba 87). Se vería con mucha claridad, y no aparece.
- **Hay orden entre signos separados por otro; más allá, casi nada** (prueba 89). No dice qué clase de texto es.
- **El trazo se ve más fino hacia abajo en las once caras** (prueba 91), pero la foto también se oscurece hacia abajo. No es una señal de cansancio.

**Predicciones que fallaron.** Cuatro de 15: una en la 89, una en la 90 (por poco) y dos en la 91.

**Lo que no se puede afirmar.** Que no haya mensaje: quedan claves menos sencillas. Tampoco que lo haya: quien inventa palabras también puede recordarlas y volver a ellas.

---

### Pruebas 82 a 86 · 24 de diciembre de 2026

![Muestrario de 35 formas de signo, cada una señalada con un triángulo azul](docs/img/pruebas/082_086_signos.jpg)

*Las 35 formas que no se explican por errores de lectura (prueba 83), de la más frecuente a la menos. El triángulo azul señala cada signo entre sus vecinos. No son letras: nadie sabe qué valen. Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

**En una frase:** el libro usa unos 38 signos distintos, más que un alfabeto y menos que el árabe con todas sus formas, y de una lámina a otra cambian también las palabras, no solo los signos.

- **Unos 38 signos, y al menos 29 seguros** (prueba 83). De las 57 formas vistas, 22 pueden ser errores de lectura. El argumento de los editores, demasiados signos para un alfabeto, se cumple a medias.
- **Las palabras también cambian** (prueba 82). Descontado lo que cambian los signos, las láminas lejanas siguen compartiendo menos trozos. Resuelve la duda que dejó la prueba 81.
- **Parte del cambio de dibujo puede venir de la foto, pero no toda** (prueba 86).
- **La cola no dice en qué sentido se escribió** (prueba 84). Informa mucho sobre el segundo signo de la derecha, y no sabemos por qué.
- **Partir palabras al final del renglón apenas acerca los textos reales al libro** (prueba 85).

**Predicciones que fallaron.** Una de 15, en la 84. Las tres de la 85 se cumplen por muy poco y no cuentan como avance.

**Lo que no se puede afirmar.** Que haya un texto que leer: 38 signos caben en una lengua escrita de varias maneras y también en un invento. «Palabras» son aquí trozos que se repiten.

---

### Pruebas 77 a 81 · 24 de diciembre de 2026

![Tres signos, uno por fila, tal como aparecen en las láminas 3 a 8](docs/img/pruebas/077_081_dibujo_por_lamina.jpg)

*Los mismos tres signos, uno por fila, en las láminas 3 a 8. La prueba 78 compara cómo están dibujados. Un ejemplo claro de cada uno; con uno solo no se puede juzgar la mano. Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

**En una frase:** la cola hace signos distintos, y la idea de dos manos, una en cada mitad del libro, pierde fuerza.

- **Un cuerpo con cola y sin ella se comportan como dos signos** (prueba 79). Tienen vecinos distintos también cuando cada trozo se cuenta una sola vez.
- **El texto no cambia de golpe a mitad del libro** (prueba 77), y el dibujo de los signos cambia de unas láminas a otras, sin un corte limpio (prueba 78). Rebaja lo que sugería la prueba 76.
- **Los trozos repetidos aguantan** aunque se añadan tantos errores como los que quedarían (prueba 81). Lo de la cola aguanta en el 80 % de los ensayos.
- **Un texto real que repite lo reciente, como un rezo, no encaja mejor** (prueba 80). Lo que más aleja a los textos reales es el borde del renglón.
- **Matiz a las pruebas 44 y 48:** las láminas seguidas se parecen más, pero para eso basta con que cambien poco a poco los signos. No demuestra que cambien las palabras (prueba 81).

**Predicciones que fallaron.** Siete de 15: una en la 77, dos en la 78, las tres de la 80 y una en la 81.

**Lo que no se puede afirmar.** Qué vale cada signo, ni que haya lengua: una escritura inventada también puede tener signos distintos. Tampoco que lo grabara una sola persona.

---

### Pruebas 72 a 76 · 24 de diciembre de 2026

![Cuatro renglones de las caras 3b, 4a y 4b con el mismo trozo de cinco signos recuadrado](docs/img/pruebas/072_076_mismas_colas.jpg)

*Un mismo trozo de cinco signos en cuatro renglones de las caras 3b, 4a y 4b. Se repiten los cuerpos, sobre la línea, y también las colas, debajo (prueba 74). Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

**En una frase:** la cola de los signos forma parte de los trozos que se repiten, y hacia la mitad del libro cambia la manera de repartir el sitio.

- **La cola no es un adorno** (prueba 74). Cuando se repiten tres signos, se repiten también sus colas, mucho más de lo que explican los signos de al lado.
- **Algo cambia entre las láminas 5 y 6** (prueba 76). El sitio que ocupa cada forma es distinto en las láminas 3 a 5 y en las 6 a 8. No parece cosa de las lecturas, pero pesa mucho un solo signo: sin él queda un indicio débil.
- **Quedan errores donde coinciden las dos lecturas** (prueba 73): alrededor del 7 % en el centro del renglón y del 17 % en el borde derecho, con un margen ancho.
- **Mezclar los dos modelos no aclara nada** (prueba 72): el libro cabe igual con palabras reales o inventadas, y con las dos maneras de repetirlas.
- **No se sabe por qué lámina se empezó** (prueba 75).

**Predicciones que fallaron.** Siete de 15: dos en la 72, una en la 73, dos en la 75 y dos en la 76.

**Lo que no se puede afirmar.** Que lo grabaran dos personas: la misma mano cambia con el tiempo, con otra herramienta o con otra plancha. Tampoco qué vale la cola: en palabras inventadas pasaría lo mismo.

---

### Pruebas 67 a 71 · 24 de diciembre de 2026

![Tres filas de signos parecidos entre sí, con cuatro ejemplos de cada uno](docs/img/pruebas/067_071_parecidos.jpg)

*Tres parejas de signos que se confunden al leer, una por fila: cuatro ejemplos de uno y cuatro del otro. La prueba 70 los junta y repite los resultados principales. Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

**En una frase:** con todas las medidas a la vez, el libro queda entre un texto inventado con nuestra receta y un texto real, y cabe en los dos.

- **Todo junto no decide** (prueba 71). La regla acierta el 99 y el 97 % de los controles, pero con el libro duda: 65 % para la receta y 35 % para los textos reales. Los renglones tiran hacia la receta; las
  repeticiones, hacia el texto real. Esto rebaja la ventaja que daban a la receta las pruebas 32, 37 y 60.
- **Si hay palabras, serían cortas**, de tres o cuatro signos (prueba 67). Eso solo no explica cómo acaban los renglones.
- **No parece llevar frases que se repitan** (prueba 69). La prueba no llega a ver la gramática: en textos reales de este tamaño, sin frases repetidas, tampoco se ve casi nunca.
- **Siguen saliendo secuencias nuevas hasta la última cara** (prueba 68): seis de cada diez.
- **Los resultados principales no vienen de confundir signos parecidos** (prueba 70), mientras se mire la cola. Sin ella, los trozos repetidos dejan de destacar.

**Predicciones que fallaron.** Siete de 15: una en la 68, dos en la 69, una en la 70 y las tres de la 71.

**Lo que no se puede afirmar.** Que el libro sea inventado, ni que sea una lengua: ninguno de los dos modelos lo describe del todo.

---

### Pruebas 62 a 66 · 24 de diciembre de 2026

![Renglones de las caras 3b, 4a y 4b con el mismo trozo recuadrado en lugares distintos](docs/img/pruebas/062_066_distinto_lugar.jpg)

*El mismo trozo de cuatro signos cae en lugares distintos del renglón, al contrario que en una letanía (prueba 65). Las dos últimas tiras son el mismo renglón, donde sale dos veces. Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

**En una frase:** los resultados principales no dependen de cómo se juntaron las lecturas, y el borde derecho sigue teniendo signos preferidos al releerlo a ciegas.

- **Los trozos repetidos y el parecido entre láminas seguidas son firmes** (prueba 66): salen igual con cada lectura por separado, y también con la de otro modelo en dos caras.
- **El borde derecho sigue marcado** (prueba 64). Dos lectores nuevos leyeron los finales de renglón mezclados con otros trozos, sin saber cuáles eran. Los bordes se leen peor, pero los signos preferidos son los mismos.
  La prueba 50, que quedó en duda en la tanda anterior, recupera fuerza.
- **No parece una letanía ni una lista con principios iguales** (prueba 65): los trozos repetidos no caen en el mismo lugar del renglón.
- **Los finales de renglón no se explican copiando palabras enteras sin más** (pruebas 62 y 63). Los cortes dicen que se parte un 17 % de los renglones; el sitio que sobra, un 66 %. Lo que mejor
  encaja es que se eligiera una palabra que cupiera (53 % del voto) o que se partiera alguna (31 %).

**Predicciones que fallaron.** Dos de 15: que las pruebas 47 y 61 no casaran con ninguna proporción de renglones partidos (falló por muy poco) y que el borde derecho dejara de verse marcado.

**Lo que no se puede afirmar.** Que quien lo grabó inventara el texto porque pudiera elegir palabras: unas palabras más cortas de lo supuesto dejarían también poco sitio.

---

### Pruebas 57 a 61 · 24 de diciembre de 2026

![Cara 7b, muy gastada, con recuadros naranjas en los signos donde no coinciden las dos lecturas](docs/img/pruebas/057_061_no_coinciden.jpg)

*Cara 7b, la más gastada. En naranja, los signos donde las dos lecturas no coinciden. En el conjunto del libro, eso pasa más en los finales de renglón (prueba 58). Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

**En una frase:** los trozos que se repiten existen de verdad y no son un efecto de las parejas de signos; en cambio, el borde derecho marcado queda en duda, porque allí se lee peor.

- **Se repiten trozos enteros** (prueba 59), más allá de las parejas de signos favoritas de cada cara, también sin 3b. Es el resultado más claro de la tanda. No dice si son palabras de una lengua o inventadas.
- **Los finales de renglón se leen peor** (prueba 58). Las dos lecturas no coinciden en el 22 % de los signos, frente al 11 % en el resto. Los signos preferidos del borde derecho (prueba 50) podrían venir de ahí.
- **Los renglones se inclinan por la receta, sin decidir** (prueba 60): 74 % frente a 26 % para los textos reales ajustados al libro.
- **Al final de los renglones sobra menos sitio del que dejarían palabras enteras** (prueba 61), y no se ve que apretaran los signos. O las palabras son muy cortas, o alguna se parte, o se elegía la que cabía.
- **Las pruebas antiguas aguantan sin los signos ilegibles** (prueba 57). Cambian 6 de 89 predicciones, casi las mismas que al quitar signos al azar (4 o 5), y ninguna conclusión.

**Correcciones.** En la tanda anterior se dijo que la prueba 45 perdía fuerza sin los ilegibles. Era un solo sorteo: en 40, la gana. Y la 12, la 18, la 21 y la 45 tenían predicciones muy justas, que cambian
por unos pocos signos.

**Predicciones que fallaron.** Seis de 15: dos en la 57, una en la 58, dos en la 60 y una en la 61.

**Lo que no se puede afirmar.** Que el libro esté inventado porque los renglones se parezcan más a los de la receta: los textos reales también dan renglones así de raros el 15 % de las veces.

---

### Pruebas 52 a 56 · 24 de diciembre de 2026

![Cara 6a con el hueco de la izquierda de cada renglón en azul y el de la derecha en naranja](docs/img/pruebas/052_056_huecos.jpg)

*Cara 6a. En azul, el hueco que queda a la izquierda de cada renglón; en naranja, el de la derecha. Se esperaba que el lado donde se acaba dejara más hueco, pero no hay una diferencia clara (prueba 52). Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

**En una frase:** una tanda de pocos avances: el indicio de escritura de derecha a izquierda se debilita, y los renglones, que no parten palabras, tampoco dicen si esas palabras son reales.

- **El sentido de la escritura sigue sin saberse** (prueba 52). En las siete caras que faltaban, el hueco de la izquierda no es claramente mayor que el de la derecha.
- **El borde derecho marcado no ayuda a saberlo** (prueba 53). En italiano y latín se marca más el final de las palabras; en árabe y en palabras inventadas, ninguno de los dos extremos.
- **Los renglones no separan lengua e invento** (prueba 54). El libro cabe entre los textos de la receta y también entre los reales.
- **Seguimos sin poder separar las palabras** (prueba 55), ni sabiendo que los renglones acaban con ellas.
- **No se sabe qué cara de cada lámina va primero** (prueba 56). El orden de los editores y el de los folios empatan.

**Un defecto corregido.** Diecisiete signos ilegibles o sin código contaban como signos en algunas pruebas, y varios están justo en el borde derecho. En la 54 cambian el resultado, y se dan los dos: el sellado y el
corregido. Repetidas sin ellos las pruebas 44, 45, 47, 48, 49, 55 y 56, ninguna conclusión cambia, aunque la 45 pierde fuerza. Las demás se revisarán en la prueba 57.

**Predicciones que fallaron.** Once de 15: dos en la 52, una en la 53, dos en la 54 (por ese defecto), y las tres de la 55 y de la 56.

**Lo que no se puede afirmar.** Que no haya palabras porque el método no las separe: su texto de comparación está hecho con las parejas de signos del propio libro.

---

### Pruebas 47 a 51 · 24 de diciembre de 2026

![Cara 4b con el último signo de la derecha de cada renglón recuadrado en azul](docs/img/pruebas/047_051_borde_derecho.jpg)

*Cara 4b. En azul, el último signo de cada renglón por la derecha. En ese borde hay signos preferidos; en el izquierdo no se ve nada (prueba 50). Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

**En una frase:** todo indica que quien grabó el libro no partía las palabras al final del renglón, y las láminas seguidas se parecen más que las lejanas; seguimos sin saber en qué sentido se
escribió ni si las palabras son reales.

- **Los renglones acaban en final de palabra** (pruebas 47 y 49). El texto no sigue de un renglón a otro partiendo palabras, ni hacia la derecha ni hacia la izquierda. Quien
  grababa trabajaba con piezas enteras.
- **Las láminas parecen seguir el orden conocido** (prueba 48). Las seguidas comparten más secuencias que las lejanas, también sin 3b. Vale igual para el orden de los editores y para el de los folios,
  que son casi el mismo leído al revés.
- **El borde derecho tiene signos preferidos** (prueba 50): lo aprendido en unos renglones se cumple en otros. En el izquierdo no se ve nada.
- **Los trozos más frecuentes no deciden entre lengua e invento** (prueba 51). El resultado cambia al quitar una sola cara.

**Predicciones que fallaron.** Seis de 15: dos en la 47 y una en la 49, porque se esperaba ver escritura de derecha a izquierda; una en la 50, y dos en la 51.

**Lo que no se puede afirmar.** En qué sentido se escribió. Tampoco que haya una lengua: alguien que inventa palabras también puede evitar partirlas y preferir unos signos para acabarlas.

---

### Pruebas 42 a 46 · 24 de diciembre de 2026

![Cara 5a con los tres últimos signos de cada renglón en azul y los tres primeros del siguiente en naranja](docs/img/pruebas/042_046_uniones.jpg)

*Cara 5a. La prueba 45 mira la unión entre el final de un renglón (azul) y el principio del siguiente (naranja): si una palabra siguiera de uno a otro, sus signos encajarían como dentro del renglón. Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

**En una frase:** los renglones acaban justo donde un método que separa palabras pondría un corte, y eso puede decirnos en qué sentido se escribió; la receta sigue sin
fallar, pero las medidas nuevas no la distinguen de un texto real.

- **Los finales de renglón no caen en cualquier sitio** (prueba 45). O acaban en final de palabra, o el libro se escribió de derecha a izquierda y unimos los renglones por
  el lado equivocado. La próxima prueba lo mirará.
- **Las palabras no se dejan separar** (prueba 45). Las piezas aprendidas en unos renglones no ayudan en los demás.
- **La receta acierta también en medidas nuevas** (prueba 43). Pero los textos reales con frases repetidas también pasan, así que no decide nada.
- **El vocabulario parece cambiar poco a poco** (prueba 44). Las dos mitades de una cara comparten más que dos láminas distintas. Que las dos caras de una lámina también
  compartan más es solo un indicio.
- **3b usa los mismos signos en otra proporción** (prueba 46). Descontado eso, no se le ve otra diferencia.

**Corrección.** En las pruebas 34 y 40 se dijo que en el borde derecho falta un pie. Lo que falta es el signo entero que lo lleva: el pie es parte de él y no sirve para
enlazar (prueba 42).

**Predicciones que fallaron.** Nueve de 15: dos en la 42, una en la 43, dos en la 44, las tres de la 45 y una en la 46.

**Lo que no se puede afirmar.** Que los renglones acaben en final de palabra, ni en qué sentido se escribió. Tampoco que el libro sea inventado: hacen falta medidas que
una lengua y la receta no puedan compartir.

---

### Pruebas 37 a 41 · 24 de diciembre de 2026

![Las caras 3b y 8a, una al lado de la otra](docs/img/pruebas/037_041_3b_y_8a.jpg)

*Las caras 3b y 8a, releídas por otros lectores en la prueba 38. La 3b sigue apartándose de las demás; la 8a, no. Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

**En una frase:** el libro cabe entre los textos de una receta que inventa palabras y las repite sin cambiarlas, y lo que se repite se comporta como palabras cortas,
propias de cada cara.

- **La receta que repite sin cambiar es la que más se parece** (prueba 37). Es el primer modelo entre cuyos textos el libro no destaca: el 12 % son tan raros como él.
  Los textos reales con frases repetidas quedan fuera.
- **Se repiten palabras, no frases** (prueba 39). Los trozos iguales casi se acaban a los seis signos y salen entre vecinos distintos.
- **La memoria de quien escribe llega a casi toda la cara** (prueba 41). Dentro de su cara, las secuencias vuelven entre dos y cuatro veces más que entre caras
  distintas. Más allá de 200 signos, eso solo pasa en 3b.
- **La cara 3b es distinta de verdad** (prueba 38). Releída por otros con otro protocolo, sigue apartándose de las demás. 8a, en cambio, se parece a ellas.
- **Lo del borde derecho no es solo falta de sitio** (prueba 40). El pie que falta también falta donde cabe. Quizá sirva para enlazar con el signo siguiente; está por
  probar.

**Predicciones que fallaron.** Cinco de 15: las tres de la 38, porque se esperaba lo mismo de las dos caras, y dos en la 41, porque se esperaba una memoria más
corta.

**Lo que no se puede afirmar.** Que el libro sea inventado. La receta se escribió conociendo casi todas las medidas, y falta ver si acierta en otras. Los trozos que se
repiten pueden ser palabras de una lengua o palabras inventadas: ninguna de estas pruebas las distingue. El protocolo corregido mejoró la lectura de
3b y empeoró la de 8a, así que su ventaja en las fotos no está clara.

---

### Pruebas 32 a 36 · 24 de diciembre de 2026

![Cara 3b con el mismo trozo de cinco signos recuadrado cuatro veces en renglones cercanos](docs/img/pruebas/032_036_igual_y_cerca.jpg)

*Cara 3b. El mismo trozo de cinco signos sale cuatro veces en cuatro renglones: igual (prueba 33) y cerca (prueba 35). Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

**En una frase:** lo que se repite se repite casi siempre igual y cerca, y ningún texto real probado se acerca al libro tanto como una receta inventada.

- **Los textos reales no alcanzan a la receta** (prueba 32). Esta vez la comparación es pareja: también se ajustan al libro, y algunos llevan frases que se
  repiten mucho. De 25 medidas, el libro se sale en 7 u 8 con ellos y en 2 o 3 con la receta.
- **Las repeticiones son sobre todo exactas** (prueba 33). Las diferencias entre trozos parecidos son las que dejan los errores de lectura. Quien escribía no
  cambiaba a menudo lo que repetía.
- **Se repite lo que está cerca** (prueba 35), a uno o dos renglones. No hay dos textos alternados, y el sentido de la escritura no cambia de un renglón a otro.
- **El borde derecho es algo distinto** (prueba 34). Falta casi siempre un pie que va hacia la derecha; puede ser solo falta de sitio.
- **El protocolo corregido reduce los errores** (prueba 36), del 7,2 al 5,7 %, y los lectores coinciden más. Se usará en las lecturas nuevas.

**Predicciones que fallaron.** Seis de 15: una en la 32, porque se esperaba que las frases repetidas bastaran; las tres de la 33, porque se esperaban copias con
cambios, y dos en la 34, sobre el borde izquierdo y los puntos.

**Lo que no se puede afirmar.** Que el libro sea inventado. Las frases repetidas de la prueba 32 se fabricaron con textos corrientes: un rezo o una lista de verdad
podrían acercarse más. Repetir palabras iguales es también lo que hace una lengua.

---

### Pruebas 27 a 31 · 24 de diciembre de 2026

![Principio de dos renglones dibujados por ordenador, uno poco gastado y otro muy gastado](docs/img/pruebas/027_031_renglones_dibujados.jpg)

*No son del libro: son renglones dibujados por nosotros, de solución conocida, uno poco gastado y otro mucho. Sirven para contar los errores de los lectores (prueba 31).*

**En una frase:** alguien que copiara con cambios lo que acababa de escribir haría un texto muy parecido a este, y cambiar de clave en cada cara tampoco lo
abre.

- **Una receta inventada casi imita el libro** (prueba 29). Quien escribe retoma palabras recientes, a veces con un cambio. En 25 medidas a la vez, el libro
  queda justo en el límite de lo que da la receta y se sale en dos. De los textos reales probados se sale en 13 o 14.
- **Esa receta explica que el texto cambie de una cara a otra** (prueba 29), sin que cambien la mano ni el asunto.
- **Tampoco encaja una clave distinta en cada cara** (prueba 27). Tres combinaciones en árabe pasaron el umbral por poco. Con más controles, ninguna se
  sostuvo.
- **Los puntos casi no distinguen signos** (prueba 30): solo se nota en una de nueve formas. En árabe se notaría en unas cinco.
- **No se copia el renglón anterior** (prueba 28). Los que están dos renglones más allá sí se parecen, y no se sabe por qué.
- **El nuevo protocolo no reduce los errores** (prueba 31). Arregla unas confusiones y crea otras.

**Predicciones que fallaron.** Cinco de 14: una en la 27, por las tres falsas alarmas; una en la 28, porque el libro no queda con los textos reales; una en la
29, porque no hace falta que la receta cambie de una cara a otra; una en la 30, porque los puntos distinguen menos de lo esperado, y una en la 31, porque el
error no baja.

**Lo que no se puede afirmar.** Que el libro sea inventado. La receta se hizo conociendo las medidas del libro y se ajusta a él; los textos reales, no. Además, la
receta también imita casi todos los textos reales. Falta compararlo con textos reales muy repetitivos, con fórmulas o listas.

**Corrección.** El registro de la prueba 26 decía que los renglones seguidos comparten más signos. Era un efecto del largo de los renglones, y ya está anotado allí.

---

### Pruebas 22 a 26 · 24 de diciembre de 2026

![Cuatro renglones de la cara 3b con los signos que llevan puntos encima recuadrados](docs/img/pruebas/022_026_puntos.jpg)

*Cara 3b, cuatro renglones. En azul, los signos con puntos encima en las dos lecturas. Unas formas los llevan casi siempre y otras casi nunca (prueba 25). Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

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

![Las once caras con texto, de la 3b a la 8b](docs/img/pruebas/017_021_once_caras.jpg)

*Las once caras con texto, ya transcritas (prueba 21): 98 renglones y unos 3.050 signos. Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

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

![Tres filas de signos: cuatro ejemplos sin cola y cuatro con cola de cada cuerpo](docs/img/pruebas/012_016_colas.jpg)

*Un cuerpo por fila: cuatro ejemplos sin cola y cuatro con ella. Se usan de manera distinta (prueba 14). Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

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

![La misma secuencia de tres signos recuadrada en las caras 3b, 4a, 5a y 4b](docs/img/pruebas/007_011_secuencias.jpg)

*Una misma secuencia de tres signos en las caras 3b, 4a, 5a y 4b. La 4b se transcribió después de sellar la predicción (prueba 9). Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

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

![La misma pareja de signos recuadrada en las caras 3b, 4a, 5a y 5b](docs/img/pruebas/002_006_parejas.jpg)

*Una pareja de signos que se buscan: en 3b y 8a sale 11 veces, y por azar saldrían unas 4 (prueba 4). Aquí, en las caras 3b, 4a, 5a y 5b. Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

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

![Tres láminas: una con renglones, otra con un sello de Salomón y otra lisa](docs/img/pruebas/000_tres_caras.jpg)

*Los tres tipos de cara: con renglones de la escritura (5a), con un sello de Salomón (1a) y lisa (0a). Fotos: Wiegers y Van Koningsveld (Brill, 2023), CC BY 4.0; recortadas, con la luz igualada y las marcas añadidas.*

**En una frase:** hay texto suficiente y las fotos se leen bien, pero hay que transcribirlo desde cero.

- **Las 30 fotos, revisadas una a una.** 11 caras tienen renglones de esta escritura, 11 tienen sellos de Salomón y 8 están lisas.
- **La edición de 2024 no transcribe la escritura.** Solo edita la cara 1a, un poema en árabe legible sobre un sello.
- **Hay otras dos muestras cortas** de la misma escritura: una línea en el libro 16 y seis en un sello del libro 18.
- **Hay una pista que se puede medir.** El propio libro 16 dice que su línea tiene 22 letras; se pueden contar en la foto.

**Lo que no se puede afirmar.** Nada sobre su contenido: ni que haya un mensaje ni que no lo haya.

El detalle, con las páginas de la edición, está en [`informe_viabilidad.md`](informe_viabilidad.md).

## Resumen detallado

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
  repertorio sencillo de palabras inventadas da otra cosa (prueba 12). Pero copiar palabras recientes con cambios da casi lo mismo que el libro en 25
  medidas a la vez (prueba 29), y si se copian sin cambios el libro cabe entre los textos inventados (prueba 37). Los textos reales quedan más lejos, también
  ajustados al libro y con frases repetidas (prueba 32), pero con 22 medidas a la vez el libro queda entre los dos y cabe en ambos (prueba 71). No
  demuestra que sea inventado.
- **Se repiten trozos cortos, como palabras** (pruebas 39 y 59), casi siempre iguales (prueba 33) y cerca (prueba 41). El vocabulario parece cambiar poco a poco, y no solo los signos (pruebas 44 y 82). Lo que se deja de usar puede volver (prueba 90).
- **Los renglones parecen acabar en final de palabra**, sea real o inventada (pruebas 45, 47 y 49), aunque sobra menos sitio del esperado (pruebas 61 a 63). Si hay palabras,
  serían cortas, de tres o cuatro signos (prueba 67). En el borde
  derecho hay signos preferidos (pruebas 50 y 64). No se
  sabe aún en qué sentido se escribió: el indicio débil de derecha a izquierda de la prueba 10 no se confirma en otras siete caras (prueba 52).
- **Las láminas seguidas se parecen más que las lejanas** (prueba 48). Encaja con que se grabaran más o menos en el orden conocido, o en el contrario.
- **Hacia la mitad del libro cambia el sitio que se da a los signos** (prueba 76). Pero el texto no cambia de golpe (prueba 77), y el dibujo cambia de unas láminas a
  otras sin un corte limpio (prueba 78): dos manos, una en cada mitad, parece ahora menos probable.
- **La cola de los signos es parte de los trozos que se repiten**, no un adorno (prueba 74). Un mismo cuerpo con cola y sin ella se comportan como dos signos distintos (prueba 79).
- **No encaja una clave sencilla.** No funciona cambiar cada signo por una letra en ninguna de las seis lenguas probadas, ni en dos maneras de
  escribir castellano con letras árabes (pruebas 16, 18 y 23). Tampoco si algunos signos no dicen nada (prueba 19) o si cada uno vale por
  una sílaba (prueba 24), ni con una clave distinta en cada cara (prueba 27), ni con los signos bien contados (prueba 88).
- **No es la letra legible del taller**, en ninguna postura (prueba 92). El pasaje del libro 16 que dice tener 22 letras tiene 22 signos, y el sello del libro 18 lleva marcas que parecen separadores
  (prueba 94). Los dos comparten con el Libro Mudo la clase de trazos, pero no está demostrado que sea la misma escritura.
- **Los puntos no son al azar.** Unas formas los llevan casi siempre y otras casi nunca (prueba 25). Casi no hay indicios
  de que distingan un signo de otro (prueba 30).
- **El texto cambia de una cara a otra** más que un solo texto seguido (prueba 26). La que más se aparta es 3b (prueba 38), que usa los mismos signos en otra proporción (prueba 46).
- **Hay unos 38 signos distintos, y al menos 29 seguros** (prueba 83). Son más que las letras de un alfabeto, pero menos que las formas que toman las letras árabes
  según su posición (prueba 3): el número de signos no descarta que haya un texto.
- **Es viable.** Con ese tamaño se puede detectar si hay orden entre signos vecinos, incluso con un 20 % de errores de
  transcripción (prueba 0). **Orden no quiere decir lengua:** un texto inventado a mano también puede tenerlo.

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
| 27 | ¿Encaja una clave distinta en cada cara? | **No**: hubo tres falsas alarmas en árabe, descartadas con más controles |
| 28 | ¿Se copia lo que se acaba de escribir? | **No está claro**: el renglón anterior no se copia |
| 29 | ¿Puede una receta inventada imitarlo todo a la vez? | **Casi**, y mejor que los textos reales probados; no demuestra que sea inventado |
| 30 | ¿Cuántas letras habría si los puntos distinguen signos? | **Unas 47 y no 79**: solo distinguen en una de nueve formas |
| 31 | ¿Reduce los errores un protocolo más claro? | **No**: arregla unas confusiones y crea otras |
| 32 | ¿Hay textos reales tan repetitivos y cambiantes como el libro? | **No entre los probados**; con frases repetidas se acercan, pero menos que la receta |
| 33 | ¿Son exactas las repeticiones, o llevan un signo cambiado? | **Sobre todo exactas**: las diferencias son errores de lectura |
| 34 | ¿Qué pasa en los bordes del renglón? | **El derecho es algo distinto**; puede ser falta de sitio |
| 35 | ¿Se parecen más los renglones alternos? | **No**: se parecen los cercanos, y el sentido no cambia |
| 36 | ¿Reduce los errores el protocolo corregido? | **Sí, un poco**: del 7,2 al 5,7 % |
| 37 | ¿Imita mejor el libro una receta que repite sin cambiar? | **Sí**: es el primer modelo entre cuyos textos el libro no destaca |
| 38 | ¿Siguen siendo distintas 3b y 8a al releerlas? | **3b sí; 8a no** |
| 39 | ¿Se comportan los trozos repetidos como palabras? | **Sí**, cortas y entre vecinos distintos; reales o inventadas |
| 40 | ¿Es falta de sitio lo que pasa en el borde derecho? | **No solo**: el pie falta también donde cabe |
| 41 | ¿Hasta dónde llega la memoria de quien escribe? | **Lejos**: casi toda la cara |
| 42 | ¿Sirve la cola P para enlazar con el signo de su derecha? | **No**: es parte del signo que la lleva |
| 43 | ¿Acierta la receta en medidas que no se usaron para hacerla? | **Sí, pero no decide**: los textos reales con frases repetidas también |
| 44 | ¿Tiene cada cara su propio vocabulario, o cambia poco a poco? | **Parece cambiar poco a poco** |
| 45 | ¿Se pueden separar las palabras? | **No**, pero los renglones acaban donde cortaría el método |
| 46 | ¿En qué se distingue 3b? | **En la proporción de cada signo**; no se ve nada más |
| 47 | ¿Se escribió de derecha a izquierda? | **No se sabe**: los renglones acaban en final de palabra, y así no se nota |
| 48 | ¿Apoya el texto alguno de los dos órdenes de láminas? | **Sí, los dos por igual**: las láminas seguidas comparten más |
| 49 | ¿Cruzan los trozos repetidos de un renglón a otro? | **No** con claridad, en ningún sentido |
| 50 | ¿Hay signos que empiezan o acaban las palabras? | **Sí, en el borde derecho** |
| 51 | ¿Hay trozos comunes a todas las caras y otros propios de unas pocas? | **No decide**: cambia al quitar 3b |
| 52 | ¿Confirman otras siete caras el indicio de derecha a izquierda? | **No**: la diferencia es la tercera parte y no es clara |
| 53 | ¿Se marca más el principio o el final de las palabras? | **Depende de la lengua**: no dice de qué lado acaban los renglones |
| 54 | ¿Imita la receta también los renglones? | **Sí, y los textos reales también**, una vez quitados los signos ilegibles |
| 55 | ¿Se separan mejor las palabras con lo que se sabe de los renglones? | **No** |
| 56 | ¿En qué orden van las dos caras de cada lámina? | **No se sabe**: los dos órdenes empatan |
| 57 | ¿Cambian las pruebas antiguas sin los signos ilegibles? | **Las conclusiones, no**; cuatro pruebas tenían predicciones muy justas |
| 58 | ¿Se leen peor los bordes de los renglones? | **Sí, sobre todo el derecho**: pone en duda la prueba 50 |
| 59 | ¿Van las repeticiones más allá de las parejas de cada cara? | **Sí, con mucha claridad** |
| 60 | ¿Distinguen los renglones entre receta y textos reales, ajustados al libro? | **Se inclinan por la receta**, sin decidir |
| 61 | ¿Se apretaban los signos para no partir palabras? | **No se ve**, y sobra menos sitio del esperado |
| 62 | ¿Qué parte de los renglones parte una palabra? | **No está claro**: los cortes dicen un 17 % y el sitio que sobra, un 66 % |
| 63 | ¿Elegía palabras que cupieran al final del renglón? | **Es lo que mejor encaja**, sin ser seguro |
| 64 | ¿Sigue marcado el borde derecho al releerlo? | **Sí**, también a ciegas |
| 65 | ¿Caen los trozos repetidos en el mismo lugar del renglón? | **No**: no parece una letanía |
| 66 | ¿Dependen los resultados de haber juntado dos lecturas? | **No** |
| 67 | ¿Cómo de largas serían las palabras? | **Cortas**: de tres o cuatro signos, si las hay |
| 68 | ¿Se agota el vocabulario? | **No**, y no decide entre receta y texto real |
| 69 | ¿Hay orden más allá de la palabra? | **No se ve con claridad**; tampoco frases que se repitan |
| 70 | ¿Se mantienen los resultados si se juntan los signos que se confunden? | **Sí**, mientras se mire la cola |
| 71 | ¿Qué dice todo junto, receta o texto real? | **No decide**: el libro queda entre los dos |
| 72 | ¿Qué acerca el libro a la receta, sus palabras o su manera de repetirlas? | **No se sabe**: cabe en las cuatro mezclas |
| 73 | ¿Cuántos errores quedan donde coinciden las dos lecturas? | **Alrededor del 7 %** en el centro del renglón; más en los bordes |
| 74 | ¿Qué lleva la cola: parte de las palabras o un adorno? | **Parte de los trozos que se repiten** |
| 75 | ¿Por qué lámina se empezó? | **No se puede saber** con estas medidas |
| 76 | ¿Es la misma mano en todas las láminas? | **Algo cambia** entre las láminas 5 y 6; no prueba que sean dos manos |
| 77 | ¿Cambia el texto de golpe hacia la mitad del libro? | **No se ve** un cambio de golpe |
| 78 | ¿Cambia el dibujo de los signos entre las láminas? | **Sí**, pero sin un corte limpio a la mitad |
| 79 | ¿Distingue palabras la cola? | **Sí**: con cola y sin ella son como dos signos distintos |
| 80 | ¿Encaja mejor un texto real que se repite mucho y cerca, como un rezo? | **No** |
| 81 | ¿Aguantan los resultados con los errores que quedan? | **Sí** los trozos repetidos; algo menos lo de la cola |
| 82 | ¿Qué cambia de una lámina a otra, los signos o las palabras? | **Las palabras también**, no solo los signos |
| 83 | ¿Cuántos signos distintos hay de verdad? | **Unos 38**; al menos 29 seguros |
| 84 | ¿Por qué la cola informa tanto sobre el segundo signo de la derecha? | **No se sabe**; no dice en qué sentido se escribió |
| 85 | ¿Se acercan los textos reales al libro partiendo algunas palabras? | **Apenas** |
| 86 | ¿Cuánto del cambio de dibujo viene de la luz de la foto? | **Una parte**, pero no todo |
| 87 | ¿Son algunos signos formas de una misma letra según su lugar, como en árabe? | **No** |
| 88 | ¿Encaja alguna clave sencilla con los signos bien contados? | **No**, y en los controles se detectan todas |
| 89 | ¿Hay orden entre signos separados por otro? | **Sí** a dos signos; más allá, casi nada |
| 90 | ¿Vuelven las palabras que se dejaron de usar? | **Sí**: no se copiaba solo lo reciente |
| 91 | ¿Cambia el dibujo de arriba abajo igual en todas las caras? | **Sí**, pero parece cosa de la foto |
| 92 | ¿Son los signos la letra legible del taller, tal cual, en espejo o del revés? | **No**, en ninguna postura |
| 93 | ¿Tiene 22 signos el renglón del libro 16 que dice tener 22 letras? | **No se sabe**: salen 24, o hasta 28, en la figura impresa |
| 94 | Con las fotos originales, ¿son del Libro Mudo los signos del libro 16 y del sello del libro 18? | **No se demuestra**; el renglón de «22 letras» sí tiene 22 signos |

## Lo siguiente

Cambio de enfoque: en vez de volver a medir la fila de signos, compararla con lo que el mismo taller dejó legible.

1. Prueba 95: buscar las fórmulas que el taller repite en árabe por su patrón de letras iguales y distintas, sin suponer ninguna clave.
2. Prueba 96: ver si las marcas sueltas del sello del libro 18 separan palabras u otras unidades.
3. Prueba 97: comparar los signos con las escrituras de los sellos mágicos del taller.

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
python3 -I analisis/verificar_resultados.py . repetir 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60 61 62 63 64 65 66 67 68 69 70 71 72 73 74 75 76 77 78 79 80 81 82 83 84 85 86 87 88 89 90 91 92 93 94
```

`repetir` vuelve a ejecutar la prueba en una carpeta temporal y compara el resultado con la huella publicada. Las imágenes de esta página salen de
`python3 -I analisis/imagenes_readme.py .`, que también necesita Pillow; los recuadros se colocan con las posiciones anotadas en las dos lecturas.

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
