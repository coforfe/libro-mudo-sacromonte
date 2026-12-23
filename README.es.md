# Libro Mudo del Sacromonte: un estudio reproducible

[English](README.md) · **Español**

> **Estado: cuatro caras transcritas, de once, y un orden estable entre signos vecinos.** Eso no demuestra que haya un mensaje: nada está
> leído ni descifrado.

**[Introducción: qué es el Libro Mudo, quién ha intentado leerlo y dónde estamos](informes/intro_es.html)** (HTML: hay que
descargarlo y abrirlo en el navegador)

**Ir a:** [Cambios recientes](#cambios-recientes-y-conclusiones) · [Pruebas](#todas-las-pruebas-en-orden) ·
[Lo siguiente](#lo-siguiente) · [Límites](#límites) · [Cómo reproducirlo](#cómo-reproducirlo)

## Resumen

*Última actualización: 23 de diciembre de 2026.*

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
- **Cuánto hay.** 98 renglones en 11 caras, contados en las 30 fotos publicadas. Son unos 2.800 signos, estimados a ojo (entre
  2.300 y 3.300).
- **Se puede transcribir, con cautela.** Dos lecturas del mismo modelo coinciden entre el 87 y el 92 % de los signos (pruebas 1 y 5); un
  modelo distinto, en el 79 % (prueba 2).
- **Cada signo depende del anterior, y con las mismas reglas en caras distintas** (pruebas 4 y 6). Es un orden parecido al del árabe
  contado por letras.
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

## Lo siguiente

1. Prueba 7: buscar secuencias de signos que se repitan más de lo que explica el orden entre vecinos.
2. Prueba 8: transcribir otras dos caras, la 4b y la 5b.
3. Prueba 9: comprobar en ellas las secuencias halladas.
4. Prueba 10: averiguar en qué sentido se grabaron los renglones.
5. Prueba 11: medir si el texto se parece más a una lengua o a un texto inventado con reglas sencillas.

El diseño de cada una está en [`informe_libro_mudo.md`](informe_libro_mudo.md).

## Límites

- Solo hay cuatro caras transcritas, de once, y todas las lecturas son de modelos de Claude. Falta una lectura humana.
- El número total de signos es una estimación, no un recuento.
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
| [`analisis/protocolo_transcripcion_v2.md`](analisis/protocolo_transcripcion_v2.md) | Reglas de transcripción y códigos de cada forma ([versión 1](analisis/protocolo_transcripcion.md), usada en 3b y 8a) |
| [`docs/pruebas.csv`](docs/pruebas.csv) | Índice de las pruebas: título y veredicto (español e inglés), scripts, semillas, resultados y orden para repetirlas |
| [`resultados/`](resultados/) | Resultados en CSV, con sus huellas en `SHA256SUMS` |
| [`datos/PROCEDENCIA.md`](datos/PROCEDENCIA.md) | Origen de cada archivo externo: URL, fecha, licencia y SHA-256 |

## Cómo reproducirlo

Hace falta Python 3.11 con numpy 2.4. Las fotos (115,6 MB), la edición y los textos de referencia no se incluyen. Las fotos se
bajan con el primer script; los dos textos que usa la prueba 0, de las direcciones de [`datos/PROCEDENCIA.md`](datos/PROCEDENCIA.md).

```bash
python3 -I analisis/descargar_laminas.py . XVII
python3 -I analisis/potencia.py .
python3 -I analisis/recortar_renglones.py .
python3 -I analisis/verificar_resultados.py . comprobar
python3 -I analisis/verificar_resultados.py . repetir 0 1 2 3 4 5 6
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
