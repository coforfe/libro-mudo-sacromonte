# Libro Mudo del Sacromonte: estudio de viabilidad

23 de diciembre de 2026. El estado al día y las pruebas están en [`informe_libro_mudo.md`](informe_libro_mudo.md).

## Conclusión

**Viable.** Hay texto suficiente y las fotos se leen bien. La edición de Brill, ya consultada, no transcribe la escritura
críptica: hay que hacerlo desde cero. Los editores creen que no significa nada, y su argumento se puede comprobar contando signos.

![Detalle de la lámina XVII 3b](figuras/xvii_3b_detalle.jpg)

*Lámina XVII 3b, mitad superior. Foto: Wiegers y Van Koningsveld (Brill/figshare), CC BY 4.0; recortada y con contraste ajustado.*

## Qué hay en las láminas (comprobado en las 30 fotos)

| Contenido | Caras |
|---|:---:|
| Renglones de escritura críptica | 11 |
| Sellos de Salomón, sin bloque de renglones | 11 |
| Lisas | 8 |

- En total son **98 renglones**; tres tienen solo unos pocos signos muy separados.
- Cada renglón va sobre una línea incisa. Los signos son formas geométricas con puntos encima y debajo, un aspecto que recuerda
  al árabe.
- La cara 7b es la peor conservada. Las 6a y 8a tienen zonas dañadas.
- La cara 1a lleva otra escritura, cursiva, sobre los lados de un sello. La 2a tiene una línea corta aparte.
- Recuento por cara: `analisis/recuento_caras.csv`.

## Qué dice la edición de 2024

Páginas impresas de Van Koningsveld y Wiegers (en el PDF, sumar 22):

- **Sin descifrar ni transcribir** (pp. 113 y 348). Solo editan la cara 1a, un poema en árabe legible sobre un sello (pp. 348 y 517).
- **Su hipótesis** (p. 115): tiene «muchos más signos distintos» que letras el alfabeto árabe, así que sería una falsa escritura
  cifrada, sin significado. No dan el recuento. En la p. 145 suponen que se escribió para no entenderse.
- **Orden** (pp. 114 y 348): la primera página es la 3b, y las láminas escritas llevan una numeración en puntos del 1 al 7.
- **Hay más muestras:** una línea en el libro 16, f. 6a (pp. 332 y 498), y seis en un sello del libro 18, f. 14b (pp. 355 y 526).
- **Una pista medible:** el libro 16 dice que su línea tiene 22 letras, según la traducción (p. 498). Se puede contar en la foto.
- **Autor probable** (p. 146): Miguel de Luna, traductor morisco.

## Cuánto texto es (estimación a ojo)

En tres renglones de la lámina 3b conté entre 34 y 38 signos; los de arriba y abajo de cada lámina son más cortos. Con una media
de unos 29 salen **unos 2.800 signos, entre 2.300 y 3.300**. Es una estimación, no un recuento.

## ¿Basta para analizarlo? (medido)

Tomé trozos de textos reales, les añadí errores de transcripción y miré si se nota el orden entre signos vecinos (40 trozos por
caso, umbral del 1 %):

| Caso, con 2.800 signos | Sin errores | 20 % de errores | 30 % de errores |
|---|:---:|:---:|:---:|
| Árabe, un signo por letra | 100 % | 100 % | 100 % |
| Castellano, un signo por letra | 100 % | 100 % | 100 % |
| Árabe, tres signos por letra | 100 % | 100 % | 90 % |
| Castellano, tres signos por letra | 100 % | 100 % | 100 % |
| Control al azar (árabe / castellano) | 0 % / 0 % | 0 % / 2,5 % | 0 % / 2,5 % |

Con la mitad del texto o menos también suele bastar: tabla completa en `resultados/potencia.csv`.

**Límite:** esto detecta orden, no significado. Distinguir una lengua de una escritura inventada con cuidado es más difícil, y
esa prueba está por diseñar.

## Lo que no se ha verificado

- La numeración en puntos de cada lámina, sin buscar aún en las fotos, y el sentido de la escritura.
- Por qué la edición cuenta 16 láminas y las fotos muestran 15 (de la 0 a la 14).
- Cuántos signos distintos hay, y si los puntos forman parte del signo.
- Que no exista ya un análisis estadístico: no lo encontré, pero la búsqueda fue corta.

## Siguientes pasos

1. Hecho: leer en la edición lo relativo al libro XVII.
2. Fijar la lista de signos con dos láminas claras (3b y 8a), con la forma y los puntos por separado. El número de signos
   distintos depende de esa decisión y es el argumento de los editores.
3. Transcribirlas dos veces por separado y medir el acuerdo. **Si coincide menos del 80 % de los signos, parar o replantear.**
4. Transcribir el resto y registrar la predicción antes de la primera prueba: ¿hay orden entre signos vecinos?
5. Comparar con las láminas en árabe legible de los otros plomos y con escrituras inventadas.

## Reproducir

`python3 -I analisis/descargar_laminas.py . XVII` (comprueba las huellas si ya están las fotos) y
`python3 -I analisis/potencia.py .` (unos 80 segundos; dos ejecuciones dieron el mismo archivo).
