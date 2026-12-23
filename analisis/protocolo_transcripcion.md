# Protocolo de transcripción (versión 1, 2026-12-23)

Se transcribe lo que se ve, sin suponer qué letra es ni qué lengua. Ejemplos de cada código en
[`figuras/cartilla_signos.png`](../figuras/cartilla_signos.png).

## Qué es un signo

Cada renglón va sobre una línea horizontal incisa. Un signo es un **cuerpo** (lo que hay sobre la línea), con su **cola** (lo que baja de
la línea) y sus **puntos**. Se anotan de izquierda a derecha según la foto; no dice nada del sentido de la lectura.

- Trazos que se tocan por encima de la línea y encajan juntos en un código de la tabla son un solo signo.
- Dos trazos cortos verticales sueltos son dos signos D1.
- Una cola se asigna al cuerpo cuya vertical continúa. Una oblicua suelta bajo la línea se asigna al cuerpo más cercano.
- La línea incisa, las manchas, los brillos del borde y el agujero de la lámina no son signos. El sello pequeño sobre el primer
  renglón de la 3b tampoco.

## Cuerpos

| Código | Forma |
|:---:|---|
| LA | Vertical alta sola |
| LD | Vertical alta con un trazo que cae a la derecha desde la punta, y nada más |
| LK | Vertical alta con dos trazos a la derecha: uno desde la punta y otro desde media altura |
| LI | Vertical alta con un trazo que cae a la izquierda desde la punta (como un 1) |
| HD | Vertical alta con barra a media altura hacia la derecha, con o sin pata al final |
| HI | Lo mismo hacia la izquierda: pata, barra y vertical alta a la derecha |
| DT | Dos verticales altas bajo una barra ancha |
| DK | DT con un trazo oblicuo a la derecha de la segunda vertical |
| D1 | Vertical corta sola (diente) |
| TE | Barra con una sola pata, hacia el centro |
| GR | Barra con una sola pata, en el extremo derecho |
| PI | Barra con dos patas |
| CR | Barra cruzada por una vertical que la rebasa, sin patas; el trazo corto del extremo derecho va incluido |
| PC | Barra con dos patas, cruzada en medio por una vertical que la rebasa |
| UN | Dos verticales unidas por una barra a media altura; al menos una rebasa la barra |
| TR | Triángulo con la barra arriba y la punta en la línea |
| CH | Ángulo con la punta arriba, sin nada dentro |
| CG | Ángulo grande con uno o más trazos dentro |
| OK | Oblicua que sube a la derecha, con un trazo que cae desde la punta y otro desde media altura |
| RO | Rombo con patas: ángulos encajados que se cruzan |
| NN | Oblicua que sube hasta la punta de una vertical (como media N) |
| OT | Otra forma: describirla en la nota |
| XX | Hay un signo, pero no se distingue |

## Colas

| Código | Forma |
|:---:|---|
| 0 | Sin cola |
| P | La vertical baja y acaba en un pie hacia la derecha |
| B | La vertical baja y acaba en una barra a los dos lados |
| S | La vertical baja sin pie |
| I | La vertical baja y una oblicua llega a su pie desde la izquierda |
| D | La vertical baja y una oblicua sale de su pie hacia la derecha |
| O | Otra: describirla en la nota |

## Puntos

Número de puntos sueltos encima del cuerpo y debajo de la línea (0, 1, 2, 3…). Cuentan las marcas cortas y separadas. En la duda entre
punto y mancha, no se cuenta y se marca la duda.

## Archivo

CSV con las columnas `cara,renglon,orden,x,cuerpo,cola,arriba,abajo,duda,nota`:

- `x`: posición del centro del cuerpo según la regla roja del recorte (píxeles de la foto original);
- `duda`: 1 si el cuerpo o la cola no son seguros, 0 si lo son;
- `nota`: breve, sin comas.

Cada cara se transcribe dos veces, sin que una pasada vea la otra. La primera va del primer renglón al último y la segunda, al revés.
Las dos pasadas no se corrigen después de compararlas.
