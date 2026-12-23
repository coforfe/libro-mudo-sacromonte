# Procedencia de los datos

Guardados el 2026-12-23. No sobrescribir: si se actualizan, guardar con otro nombre.

Estos archivos no están en el repositorio, por tamaño y porque cada uno tiene su licencia. Para reconstruir la carpeta, descargar
cada uno de su URL en `datos/` con el nombre de la tabla y comprobar la huella. Las fotos las baja `analisis/descargar_laminas.py`.

| Archivo | Fuente | Contenido y derechos | SHA-256 |
|---|---|---|---|
| `raw/figshare/metadatos_24138933.json` | https://api.figshare.com/v2/articles/24138933 | Ficha y lista de las 483 fotos de los plomos | `10cab50d44a766665c5f7fbac3d0e66440881e79c50ef8b991119a8189ce3faa` |
| `raw/figshare/XVII/` (30 fotos, 115,6 MB) | Mismo registro de figshare; URL de cada foto en `huellas_XVII.csv` | Láminas del libro XVII. G. A. Wiegers y P. S. van Koningsveld, Brill, 2023-11-07. CC BY 4.0 | Uno por foto en `huellas_XVII.csv`; los 30 MD5 coinciden con los de figshare |
| `referencia/openiti_ar_ibnbattuta_rihla.txt` | https://raw.githubusercontent.com/OpenITI/0800AH/master/data/0779IbnBattuta/0779IbnBattuta.Rihla/0779IbnBattuta.Rihla.Shamela0011769-ara1.completed (commit `5510794124fa`); copiado del proyecto del manuscrito Voynich | Ibn Battuta, *Rihla* (1355), árabe; edición de la Academia del Reino de Marruecos (Rabat, 1417 h.), vía al-Maktaba al-Shamila. Corpus OpenITI, CC BY-NC-SA 4.0 | `288bde2f7066f50cdf6d7bd111a5da93129de1f0e8a5db511407fe907596608e` |
| `referencia/pg2000_es_quijote.txt` | https://www.gutenberg.org/cache/epub/2000/pg2000.txt; copiado del proyecto del manuscrito Voynich | Cervantes, *Don Quijote*, castellano. Dominio público; el archivo lleva los términos de Project Gutenberg | `8a3738c61aa507f2319fad526a886c2de74c17c7ba1d64726c53d3591fa62321` |
| `referencia/9789004685277-68485.pdf` (621 páginas, 20,4 MB) | https://pure.uva.nl/ws/files/181372440/9789004685277-68485.pdf, repositorio de la Universidad de Ámsterdam; ficha: https://dare.uva.nl/id/b86b79c8-fc09-4a0e-bf4c-9e5a5bf33d77 | P. S. van Koningsveld y G. A. Wiegers, *The Lead Books of the Sacromonte and the Parchment of the Torre Turpiana* (Brill, 2024), versión final publicada. CC BY 4.0; el material de terceros puede tener otros derechos | `84e3f842162a52631e66babcdde9cba6b2cf7048ee3dc4cef276070260e463eb` |

El repositorio añade una portada con la fecha de descarga: otra copia del PDF puede tener una huella distinta. OAPEN y Brill
no permitieron la descarga el 2026-12-23.
