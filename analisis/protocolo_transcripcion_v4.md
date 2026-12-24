# Protocolo de transcripción (versión 4, 2026-12-24)

Aclara las fronteras que más errores dieron en la prueba 22 con la [versión 3](protocolo_transcripcion_v3.md): CG y RO, las marcas que tocan el
cuerpo, y cuánto tiene que rebasar una vertical. Los códigos son los mismos.

Se transcribe lo que se ve, sin suponer qué letra es ni qué lengua. Ejemplos de cada código en
[`figuras/cartilla_signos_v3.png`](../figuras/cartilla_signos_v3.png).

## Qué es un signo

Cada renglón va sobre una línea horizontal incisa. Un signo es un **cuerpo** (lo que hay sobre la línea), con su **cola** (lo que baja de
la línea) y sus **puntos**. Se anotan de izquierda a derecha según la foto; no dice nada del sentido de la lectura.

- Trazos que se tocan por encima de la línea y encajan juntos en un código de la tabla son un solo signo.
- Dos trazos cortos verticales sueltos son dos signos D1.
- Una cola se asigna al cuerpo cuya vertical continúa. Una oblicua suelta bajo la línea se asigna al cuerpo a cuyo pie llega o del que
  sale; si no toca ninguno, al más cercano. Un trazo nunca
  se cuenta en dos signos: si continúa el lado de un cuerpo, es de ese cuerpo.
- El realce de la foto dibuja los dos bordes de un trazo ancho. Dos líneas paralelas pegadas son un solo trazo.
- Una barra larga suelta por encima de varios signos no es un signo ni un punto: se apunta «barra encima» en la nota del signo que
  quede bajo su centro.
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
| RO | Rombo con patas: los trazos de dentro se cruzan o chocan con los lados y cierran un rombo |
| NN | Oblicua que sube hasta la punta de una vertical (como media N) |
| BA | Barra corta sobre un ángulo desplazado a su derecha: la barra asoma por la izquierda |
| SP | Par de marcas cortas sin cuerpo, una sobre la línea y otra debajo; se anota con 0 puntos |
| OB | Dos marcas cortas sobre la línea y una oblicua debajo, sin cuerpo; se anota con cola 0 y 0 puntos |
| SL | Oblicua sola sobre la línea, corta o larga, que sube a la derecha y no toca otro trazo |
| OT | Otra forma: describirla en la nota |
| XX | Hay un signo, pero no se distingue |

## Fronteras entre códigos parecidos

- **D1 o LA.** LA sobresale claramente por encima de las barras de los signos vecinos; D1, no.
- **TE o GR.** GR si la pata sale del último cuarto de la barra, a la derecha. En cualquier otro sitio, TE.
- **PI o TR.** TR si las dos patas se juntan en la línea. Si llegan separadas, PI, aunque alguna esté inclinada.
- **PI o UN.** UN solo si alguna vertical rebasa la barra al menos un cuarto de su altura. Vale aunque la otra no llegue a la línea.
- **PC o CR.** PC si hay una pata a la izquierda que toca la barra; si no la hay, CR. La vertical central puede acabar en la barra o
  llegar a la línea. Si el trazo de la izquierda no toca la barra, es un D1 aparte.
- **RO, OK o CG.** Mira primero los dos lados grandes. Si solo la oblicua izquierda llega a la línea y los demás trazos caen de ella, OK. Si llegan los
  dos lados, mira dentro: RO si los trazos de dentro forman una V que toca los dos lados y cierra un rombo con la punta de arriba; CG si dentro
  hay un trazo suelto o un ángulo más pequeño con la punta arriba, sin rombo.
- **LI, NN o CH.** LI: vertical con un trazo que no llega a la línea. NN: vertical y oblicua, las dos hasta la línea. CH: dos oblicuas.
- **HD o HI, o dos signos.** Un solo signo si la barra toca la vertical alta. Si queda cualquier hueco, son dos: LA y, aparte, TE, GR o PI.
- **UN o HI.** HI si la vertical derecha sube por encima de la barra tanto como mide de la línea a la barra, o más; UN si sube menos.
- **Marca corta que toca una barra o una punta.** Es un punto, aunque toque, si mide menos de un tercio de la altura que va de la línea a la barra y
  no sigue por debajo de la barra. Si mide más, o si sigue por debajo, es parte del cuerpo. Vale para PI y PC, para TE y CR, y para las puntas
  de LA, LI, LD, NN, CH y D1.
- **CR o TE.** CR solo si la vertical rebasa la barra al menos un cuarto de la altura que va de la línea a la barra.
- **Trazos gastados.** Si un trazo se interrumpe, compara con los de su alrededor: un surco borrado suele dejar un rastro en la misma dirección. Si queda
  rastro, cuenta como trazo, con duda. Si no queda ninguno, no se supone.
- **Signo cortado o medio borrado.** Se codifica lo que se ve, con duda. XX solo si no se sabe qué cuerpo es.
- **Barra con una sola pata a la izquierda.** TE.

## Colas

| Código | Forma |
|:---:|---|
| 0 | Sin cola |
| P | La vertical baja y acaba en un pie hacia la derecha |
| B | La vertical baja y acaba en una barra a los dos lados; la parte izquierda mide al menos la mitad que la derecha. Si no, es P |
| S | La vertical baja sin pie |
| I | La vertical baja y una oblicua llega a su pie desde la izquierda |
| D | La vertical baja y una oblicua sale de su pie hacia la derecha |
| O | Otra: describirla en la nota |

- **I o D sin tocar.** Valen también si la oblicua se queda cerca del pie sin llegar a tocarlo.
- **Cola en V.** Dos oblicuas que se juntan bajo la línea, sin vertical que baje: O, con «V» en la nota.

## Puntos

Número de puntos sueltos encima del cuerpo y debajo de la línea (0, 1, 2, 3…). Cuentan las marcas cortas y separadas. En la duda entre
punto y mancha, no se cuenta. Un punto se asigna al signo que tiene justo encima o debajo; si queda a medio camino, al de su izquierda.
Si una marca toca el cuerpo, se aplica la regla de «Marca corta». Dos o tres toques juntos, sin hueco, son un solo punto. Si un punto es dudoso, se escribe «punto dudoso» en la nota y no se toca la columna `duda`.

## Archivo

CSV con las columnas `cara,renglon,orden,x,cuerpo,cola,arriba,abajo,duda,nota`:

- `x`: posición del centro del cuerpo según la regla roja del recorte (píxeles de la foto original);
- `duda`: 1 si el cuerpo o la cola no son seguros, 0 si lo son. Los puntos no cuentan aquí;
- `nota`: breve, sin comas.

Cada cara se transcribe dos veces, sin que una pasada vea la otra. La primera va del primer renglón al último y la segunda, al revés.
Las dos pasadas no se corrigen después de compararlas.
