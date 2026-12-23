# Libro Mudo del Sacromonte: un estudio reproducible

[English](README.md) · **Español**

> **Estado: primeras dos caras transcritas, de once.** Se anotan formas, no letras: nada está leído ni descifrado, y no se sabe si hay
> un mensaje.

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
- **Se puede transcribir de forma repetible.** Dos lecturas independientes de las caras 3b y 8a coinciden en el 92 % de los signos
  (prueba 1).
- **Es viable.** Con ese tamaño se puede detectar si hay orden entre signos vecinos, incluso con un 20 % de errores de
  transcripción (prueba 0). **Orden no quiere decir lengua:** un texto inventado a mano también puede tenerlo.

Es un proyecto hermano de las [pruebas del manuscrito Voynich](https://github.com/coforfe/voynich-decipherment-tests) y sigue el
mismo método: controles positivos y negativos, predicciones selladas antes de comprobarlas, semillas fijas y procedencia de cada
archivo externo.

## Cambios recientes y conclusiones

*Lo último, arriba. Los apartados anteriores se conservan debajo, tal como se escribieron.*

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
| 1 | ¿Coinciden dos transcripciones independientes? | **Sí**, en el 92 % de los signos; falta probar con otros lectores |

## Lo siguiente

1. Prueba 2: repetir la transcripción con lectores que no sean el mismo modelo.
2. Prueba 3: contar los signos distintos y compararlos con el árabe, contando sus formas según la posición, y con el castellano.
3. Prueba 4: medir si cada signo depende del anterior.
4. Prueba 5: transcribir dos caras nuevas, la 4a y la 5a, con el protocolo corregido.
5. Prueba 6: comprobar en ellas las reglas halladas en las dos primeras.

El diseño de cada una está en [`informe_libro_mudo.md`](informe_libro_mudo.md).

## Límites

- Solo hay dos caras transcritas, y todas las lecturas son de un mismo modelo de Claude.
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
| [`analisis/protocolo_transcripcion.md`](analisis/protocolo_transcripcion.md) | Reglas de transcripción y códigos de cada forma |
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
python3 -I analisis/verificar_resultados.py . repetir 0 1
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
