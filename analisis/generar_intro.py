"""Genera la introducción en HTML autónomo: informes/intro_es.html e informes/intro_en.html.

Uso: python3 -I analisis/generar_intro.py .      (después de recortar_renglones.py)
Las páginas citadas son las impresas de Van Koningsveld y Wiegers (Brill, 2024). 
Cada texto va como (español, inglés); las dos ediciones dicen lo mismo.
"""
import base64
import io
import sys
from pathlib import Path

from PIL import Image, ImageOps

raiz = Path(sys.argv[1])
FOTO = raiz / "datos/raw/figshare/XVII/XVII 3b = 7b.jpg"
RENGLON = raiz / "datos/derivados/renglones/3b_r03_1.png"


def jpeg(im, calidad=82):
    b = io.BytesIO()
    im.convert("RGB").save(b, "JPEG", quality=calidad, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


lamina = ImageOps.autocontrast(Image.open(FOTO).convert("L"), cutoff=1)
k = lamina.width / 1500
lamina = lamina.crop(tuple(int(v * k) for v in (105, 70, 1380, 1345))).resize((900, 900), Image.LANCZOS)
tira = Image.open(RENGLON)
tira = tira.crop((0, 0, tira.width, tira.height // 2 - 34))
IMG = {"lamina": jpeg(lamina), "tira": jpeg(tira)}

TITULO = ("El Libro Mudo del Sacromonte", "The Mute Book of the Sacromonte")
BAJADA = ("Unas láminas de plomo, casi cien renglones y una escritura que nadie ha sabido leer desde 1597. Qué es, quién lo ha intentado y en qué punto estamos.",
          "A few lead tablets, almost a hundred lines and a script nobody has been able to read since 1597. What it is, who has tried, and where things stand.")
PIE_LAMINA = ("Cara 3b, la primera página de escritura según los editores. Mide unos 7 cm.", "Side 3b, the first page of script according to the editors. It is about 7 cm across.")
CIFRAS = [("98", ("renglones", "lines")), ("11", ("caras escritas", "inscribed sides")), ("≈ 3.050", ("signos", "signs")), ("0", ("palabras leídas", "words read"))]

SECCIONES = [
    (("Qué es", "What it is"), [
        ("Entre 1595 y 1606 aparecieron en Granada unos libros hechos de láminas redondas de plomo, grabadas casi siempre en árabe y guardadas en cajas de piedra. Decían ser obra de los primeros cristianos de España, discípulos del apóstol Santiago. El monte donde salieron pasó a llamarse Sacromonte.",
         "Between 1595 and 1606, books made of round lead tablets came to light in Granada, engraved mostly in Arabic and kept in stone boxes. They claimed to be the work of Spain's first Christians, disciples of the apostle James. The hill where they were found came to be called the Sacromonte."),
        ("El número 17 se halló el 31 de diciembre de 1597. Su título árabe es <i>Ḥaqīqat al-Injīl</i>, «La esencia del Evangelio». Salvo un poema en árabe sobre un sello, está entero en una escritura desconocida. Por eso lo llamaron el Libro Mudo.",
         "Number 17 was found on 31 December 1597. Its Arabic title is <i>Ḥaqīqat al-Injīl</i>, “The Essence of the Gospel”. Except for a poem in Arabic on a seal, all of it is in an unknown script. That is why it was called the Mute Book."),
        ("Los otros plomos cuentan su historia. Sería la copia en plomo de unas tablas reveladas a la Virgen María, que Santiago trajo a la Península y escondió, y cuyo secreto se conocería al final de los tiempos. Es el centro del relato y, a la vez, justo el libro que no se puede leer.",
         "The other Lead Books tell its story. It would be a lead copy of tablets revealed to the Virgin Mary, brought to the Peninsula and hidden by James, its secret to be known at the end of time. It is the centre of the story and, at the same time, the very book that cannot be read."),
    ]),
    (("Por qué se hizo", "Why it was made"), [
        ("Los plomos se consideran una falsificación de la época, ligada a los moriscos: los musulmanes granadinos obligados a bautizarse y sus descendientes. Desde 1567 se les prohibió hasta el uso del árabe, y entre 1609 y 1614 fueron expulsados de España.",
         "The Lead Books are regarded as a forgery of their time, linked to the Moriscos: the Muslims of Granada who had been forced into baptism, and their descendants. From 1567 even the use of Arabic was forbidden to them, and between 1609 and 1614 they were expelled from Spain."),
        ("Unos libros cristianos, antiquísimos y en árabe daban a esa lengua y a su gente un lugar en el origen del cristianismo español. Los editores de 2024 creen muy probable que el autor principal fuera Miguel de Luna, traductor morisco. Es su conclusión, no un hecho probado.",
         "Christian books, very ancient and in Arabic, gave that language and its people a place at the origins of Spanish Christianity. The 2024 editors think the main author was very probably Miguel de Luna, a Morisco translator. That is their conclusion, not an established fact."),
    ]),
]

CRONO_T = ("Cuatro siglos de intentos", "Four centuries of attempts")
CRONO = [
    ("1588", ("Aparece un pergamino en la torre Turpiana, el antiguo alminar de la mezquita mayor de Granada. Es el anuncio de lo que vendrá.",
              "A parchment turns up in the Torre Turpiana, the former minaret of Granada's main mosque. It foreshadows what is to come."), "20, 109"),
    ("1595", ("Salen los primeros libros de plomo. El arzobispo Pedro de Castro se convierte en su gran defensor.",
              "The first Lead Books are found. Archbishop Pedro de Castro becomes their great champion."), "32–33, 87"),
    ("1597", ("Se encuentra el Libro Mudo. Nadie consigue leerlo.", "The Mute Book is found. Nobody manages to read it."), "54, 57"),
    ("1610", ("Marcos Dobelio, conocedor del árabe y del islam, traduce dos libros en Granada y los declara obra de moriscos. El arzobispo prescinde de él.",
              "Marcos Dobelio, an expert in Arabic and Islam, translates two of the books in Granada and declares them the work of Moriscos. The archbishop dismisses him."), "72, 86"),
    ("1645–1655", ("En Roma, una comisión transcribe y traduce los plomos. En ella están Athanasius Kircher, famoso por sus intentos con los jeroglíficos, y Ludovico Marracci, traductor del Corán. El Libro Mudo se les resiste como a todos.",
                   "In Rome, a committee transcribes and translates the Lead Books. Its members include Athanasius Kircher, famous for his attempts at hieroglyphs, and Ludovico Marracci, translator of the Quran. The Mute Book defeats them, as it had everyone else."), "89–91, 113"),
    ("1682", ("Inocencio XI condena los libros. Quedan en los archivos del Vaticano más de tres siglos.",
              "Innocent XI condemns the books. They stay in the Vatican archives for more than three centuries."), "xi, 88"),
    ("2000", ("El Vaticano los devuelve a la Abadía del Sacromonte, en Granada, y se reanuda el estudio.",
              "The Vatican returns them to the Sacromonte Abbey in Granada, and research starts again."), "xi–xii"),
    ("2024", ("Van Koningsveld y Wiegers publican la primera edición crítica del conjunto, con fotos de todas las láminas. Del Libro Mudo solo editan el poema: el resto lo dan por indescifrado.",
              "Van Koningsveld and Wiegers publish the first critical edition of the whole set, with photographs of every tablet. Of the Mute Book they edit only the poem: the rest remains undeciphered."), "348, 517"),
]

ESCRITURA_T = ("Cómo es la escritura", "What the script looks like")
ESCRITURA = [
    ("Los signos son trazos rectos apoyados en una línea incisa: verticales altas, dientes, barras, ángulos y triángulos, con puntos encima y debajo. Recuerdan al árabe, que también usa puntos, pero no son letras árabes.",
     "The signs are straight strokes resting on an incised line: tall verticals, teeth, bars, angles and triangles, with dots above and below. They recall Arabic, which also uses dots, but they are not Arabic letters."),
    ("La misma escritura aparece en otros dos plomos: un renglón en el libro 16 y seis en un sello del 18. El 16 dice algo que se puede comprobar: que su renglón tiene 22 letras.",
     "The same script appears in two other Lead Books: one line in book 16 and six on a seal in book 18. Book 16 says something that can be checked: that its line has 22 letters."),
]
PIE_TIRA = ("Parte del tercer renglón de la cara 3b, ampliada y con la luz igualada.", "Part of the third line of side 3b, enlarged and with even lighting.")

AHORA_T = ("Dónde estamos hoy", "Where things stand today")
HIPOTESIS = [
    (("No dice nada", "It says nothing"),
     ("Una falsa escritura cifrada, hecha para no entenderse. Es lo que creen los editores, porque ven muchos más signos distintos que letras tiene el alfabeto árabe. No publican el recuento.",
      "A mock cipher, made not to be understood. This is what the editors believe, because they see many more distinct signs than the Arabic alphabet has letters. They do not publish the count.")),
    (("Dice algo", "It says something"),
     ("Los signos sustituyen a las letras de una lengua: árabe, castellano, latín… Nadie lo ha demostrado ni ha publicado una transcripción con la que intentarlo.",
      "The signs stand for the letters of a language: Arabic, Spanish, Latin… Nobody has shown this, or published a transcription with which to try.")),
]
AHORA = [
    ("Este proyecto busca pruebas a favor o en contra de cada una, con método y sin proponer lecturas sueltas. Encontrar orden entre los signos no bastaría: un texto inventado a mano también puede tenerlo.",
     "This project looks for evidence for or against each of them, methodically and without proposing isolated readings. Finding order among the signs would not be enough: a text made up by hand can have it too."),
    ("Las once caras con texto están transcritas. Un mismo modelo de inteligencia artificial, leyendo dos veces por separado, coincide en el 89 % de los signos; un modelo distinto, en el 79 %. Pero coincidir no es acertar: en renglones dibujados para comprobarlo, los lectores fallan en uno de cada diez signos, y casi siempre en los mismos. Falta que lo lea una persona.",
     "The eleven sides with text have been transcribed. One artificial intelligence model, reading twice separately, agrees with itself on 89% of the signs; a different model agrees on 79%. But agreeing is not the same as being right: on lines drawn to check this, the readers miss one sign in ten, and nearly always the same ones. A person has yet to read it."),
    ("Los signos no están puestos al azar. Cada uno depende de los anteriores, hay secuencias enteras que se repiten, y lo aprendido en unas caras se cumple en otras transcritas después. En eso el texto se parece a una lengua más que a los inventos que hemos imitado por ordenador, pero hay una excepción importante. Una receta que inventa palabras cortas y repite las recientes, sin cambiarlas, da textos entre los que el libro no destacaría, cosa que no pasa con los textos reales con los que lo hemos comparado, ni siquiera cuando les añadimos frases que se repiten. Pero al mirar todas las medidas a la vez el libro queda entre los dos, y cabe en ambos. No demuestra que sea inventado: un texto de verdad de otra clase, como un rezo, podría acercarse más.",
     "The signs were not placed at random. Each one depends on those before it, whole sequences are repeated, and what is learned on some sides holds on others transcribed later. In this the text resembles a language more than the made-up texts we have imitated by computer, but there is one important exception. A recipe that makes up short words and repeats recent ones, unchanged, gives texts among which the book would not stand out, which is not the case with the real texts we have compared it with, even when we add repeated phrases to them. But when all the measures are taken at once the book falls between the two, and fits in both. This does not prove that it is made up: a real text of another kind, such as a prayer, might come closer."),
    ("Sin saber leerlo, algo se ve de cómo se hizo. Hay trozos enteros que se repiten como si fueran palabras, reales o inventadas, y quien lo grabó parece haber evitado partirlas al final del renglón, aunque esto último no está del todo claro. Los trozos repetidos no caen siempre en el mismo lugar del renglón, así que no parece una letanía. Y las láminas seguidas se parecen más que las lejanas, como si el texto hubiera ido cambiando mientras se grababan una tras otra. Aun así, hay trozos que faltan en una lámina o más y vuelven después, de modo que quien lo hizo no copiaba solo de lo último que había escrito. También cambian de unas láminas a otras el dibujo de los signos y el sitio que ocupan, pero no de golpe ni de una manera que señale a dos personas. No sabemos aún si se escribió de derecha a izquierda.",
     "Without being able to read it, we can see something of how it was made. Whole pieces are repeated as if they were words, real or made up, and whoever engraved it seems to have avoided splitting them at the end of a line, although this is not entirely clear. The repeated pieces do not always fall at the same place in the line, so it does not look like a litany. And consecutive sheets resemble each other more than distant ones, as if the text had been changing while they were engraved one after another. Even so, some pieces are missing from one or more sheets and come back later, so whoever made it was not copying only from what they had just written. The drawing of the signs and the room they take also change from some sheets to others, but not suddenly, nor in a way that points to two people. We do not yet know whether it was written from right to left."),
    ("Pero no se deja leer cambiando cada signo por una letra. Lo hemos intentado en árabe, castellano, latín, italiano, catalán y hebreo, y también con castellano escrito en letras árabes, como hacían los moriscos. Ninguna clave funciona en las caras que no sirvieron para buscarla, ni siquiera suponiendo que algunos signos sean de relleno. Tampoco funciona que cada signo valga por una sílaba. Y tampoco cambiar de clave en cada cara, aunque el texto no sea igual en todas.",
     "But it cannot be read by replacing each sign with a letter. We have tried Arabic, Spanish, Latin, Italian, Catalan and Hebrew, and also Spanish written in Arabic letters, as the Moriscos did. No key works on the sides that were not used to find it, even if some signs are taken as filler. Nor does it work for each sign to stand for a syllable. And neither does changing the key on each side, even though the text is not the same on all of them."),
    ("El argumento del número de signos se cumple a medias. Descontando los errores de lectura hay unos 38 signos distintos, más que letras tiene un alfabeto, pero menos que formas toman las letras árabes según su lugar en la palabra. Y no se comportan como esas formas: en árabe, cada una obliga a la siguiente, y aquí no ocurre.",
     "The argument from the number of signs holds only in part. Leaving out reading errors, there are about 38 distinct signs, more than an alphabet has letters, but fewer than the shapes Arabic letters take according to their place in the word. Nor do they behave like those shapes: in Arabic, each one constrains the next, and that does not happen here."),
    ("Como la fila de signos no da más de sí, ahora la comparamos con lo que el mismo taller dejó legible. Los signos no son las letras árabes de la portada, ni vistas en un espejo ni del revés. Y otro de los libros de plomo enseña un renglón en escritura desconocida del que dice que tiene veintidós letras: en la fotografía contamos veintidós signos. Que sea la misma escritura del Libro Mudo parece probable a la vista, y los editores lo creen, pero aún no está demostrado.",
     "As the row of signs yields no more on its own, we now compare it with what the same workshop left in readable form. The signs are not the Arabic letters of the cover, neither seen in a mirror nor upside down. And another of the Lead Books shows a line in an unknown script and says that it has twenty-two letters: in the photograph we count twenty-two signs. To the eye it seems likely that it is the same script as the Mute Book's, and the editors think so, but it has not been shown yet."),
]
FUENTES_T = ("Fuentes", "Sources")
FUENTES = (
    "P. S. van Koningsveld y G. A. Wiegers, <i>The Lead Books of the Sacromonte and the Parchment of the Torre Turpiana: Granada, 1588–1606</i>, Brill, 2024 (CC BY 4.0). Los números entre paréntesis de la cronología son sus páginas. Fotografías: G. A. Wiegers y P. S. van Koningsveld, <a href=\"https://doi.org/10.6084/m9.figshare.24138933.v1\">figshare 24138933</a>, CC BY 4.0; recortadas y con el contraste ajustado. Recuentos y pruebas: <a href=\"https://github.com/coforfe/libro-mudo-sacromonte\">este proyecto</a>.",
    "P. S. van Koningsveld and G. A. Wiegers, <i>The Lead Books of the Sacromonte and the Parchment of the Torre Turpiana: Granada, 1588–1606</i>, Brill, 2024 (CC BY 4.0). The numbers in brackets in the timeline are its pages. Photographs: G. A. Wiegers and P. S. van Koningsveld, <a href=\"https://doi.org/10.6084/m9.figshare.24138933.v1\">figshare 24138933</a>, CC BY 4.0; cropped, with adjusted contrast. Counts and tests: <a href=\"https://github.com/coforfe/libro-mudo-sacromonte\">this project</a>.")


CSS = """
:root{--papel:#f3f4f4;--tinta:#1f2427;--gris:#5d676c;--raya:#c9cfd1;--plomo:#0f1112;--claro:#e9edee;--acento:#8a4b12}
*{box-sizing:border-box}
body{margin:0;background:var(--papel);color:var(--tinta);font:18px/1.62 "Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif}
a{color:var(--acento)}
.cab{background:#000;color:var(--claro)}
.cab>div{max-width:1080px;margin:0 auto;padding:48px 28px;display:grid;grid-template-columns:1fr minmax(0,460px);gap:40px;align-items:center}
.cab img{width:100%;height:auto;display:block}
.cab a{color:var(--claro)}
h1{font-size:clamp(2.1rem,5vw,3.3rem);line-height:1.08;margin:0 0 20px;font-weight:600;text-wrap:balance}
.bajada{font-size:1.15rem;line-height:1.5;margin:0 0 24px;color:#c5cdd0}
.pie{font-size:.86rem;line-height:1.45;color:var(--gris);margin:10px 0 0}
.cab .pie{color:#9aa5a9}
.idioma{font-size:.9rem}
main{max-width:720px;margin:0 auto;padding:16px 28px 72px}
h2{font-size:1.7rem;line-height:1.2;margin:56px 0 14px;font-weight:600}
h3{font-size:1.15rem;margin:0 0 6px}
p{margin:0 0 16px}
.cifras{display:grid;grid-template-columns:repeat(4,1fr);border-bottom:1px solid var(--raya);margin:0;padding:26px 0}
.cifras div{text-align:center;padding:0 8px}
.cifras dt{font-size:.88rem;color:var(--gris);line-height:1.3}
.cifras dd{margin:0;font-size:1.9rem;line-height:1.2;font-variant-numeric:lining-nums}
.crono{list-style:none;margin:0;padding:0}
.crono li{display:grid;grid-template-columns:112px 1fr;gap:18px;padding:14px 0;border-top:1px solid var(--raya)}
.crono b{font-size:1.05rem;font-variant-numeric:lining-nums;white-space:nowrap}
.crono p{margin:0}
.crono small{color:var(--gris);white-space:nowrap}
figure{margin:26px 0}
figure img{width:100%;display:block}
.dos{display:grid;grid-template-columns:1fr 1fr;gap:36px;margin:22px 0}
.dos p{margin:0}
.fuentes{font-size:.92rem;color:var(--gris);overflow-wrap:anywhere}
@media(max-width:760px){.cab>div{grid-template-columns:1fr;padding:32px 22px}.cab img{max-width:380px;margin:0 auto}main{padding:8px 22px 56px}
.cifras{grid-template-columns:1fr 1fr;gap:18px 0}.dos{grid-template-columns:1fr;gap:20px}.crono li{grid-template-columns:1fr;gap:2px}}
@media print{.cab{background:#fff;color:#000}.bajada,.cab .pie{color:#333}.cab a{color:#000}h2{break-after:avoid}li,figure{break-inside:avoid}}
"""


def pagina(i):
    otro = ("intro_en.html", "English version", "en") if i == 0 else ("intro_es.html", "Versión en español", "es")
    ps = lambda pares: "".join(f"<p>{x[i]}</p>" for x in pares)
    miles = (lambda s: s) if i == 0 else (lambda s: s.replace(".", ","))
    h = [f'''<!DOCTYPE html>
<html lang="{("es", "en")[i]}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{TITULO[i]}</title><style>{CSS}</style></head><body>
<header class="cab"><div><div><h1>{TITULO[i]}</h1><p class="bajada">{BAJADA[i]}</p>
<a class="idioma" lang="{otro[2]}" href="{otro[0]}">{otro[1]}</a></div>
<figure style="margin:0"><img src="{IMG["lamina"]}" width="900" height="900" alt="{PIE_LAMINA[i]}"><figcaption class="pie">{PIE_LAMINA[i]}</figcaption></figure>
</div></header><main>
<dl class="cifras">{"".join(f"<div><dd>{miles(n)}</dd><dt>{q[i]}</dt></div>" for n, q in CIFRAS)}</dl>''']
    for tit, pars in SECCIONES:
        h.append(f"<h2>{tit[i]}</h2>{ps(pars)}")
    h.append(f"<h2>{CRONO_T[i]}</h2><ol class=\"crono\">" + "".join(
        f"<li><b>{a}</b><p>{x[i]} <small>({pg})</small></p></li>" for a, x, pg in CRONO) + "</ol>")
    h.append(f'<h2>{ESCRITURA_T[i]}</h2>{ps(ESCRITURA[:1])}<figure><img src="{IMG["tira"]}" alt="{PIE_TIRA[i]}"><figcaption class="pie">{PIE_TIRA[i]}</figcaption></figure>{ps(ESCRITURA[1:])}')
    h.append(f"<h2>{AHORA_T[i]}</h2><div class=\"dos\">" + "".join(f"<div><h3>{a[i]}</h3><p>{b[i]}</p></div>" for a, b in HIPOTESIS) + f"</div>{ps(AHORA)}")
    h.append(f"<h2>{FUENTES_T[i]}</h2><p class=\"fuentes\">{FUENTES[i]}</p></main></body></html>")
    return "\n".join(h)


for i, nombre in enumerate(("intro_es.html", "intro_en.html")):
    (raiz / "informes" / nombre).write_text(pagina(i), encoding="utf-8")
    print("informes/" + nombre, (raiz / "informes" / nombre).stat().st_size // 1000, "kB")
