# The Mute Book of the Sacromonte: a reproducible study

**English** · [Español](README.es.md)

> **Status: only a feasibility study so far.** Nothing has been transcribed or deciphered, and no test has yet been run on the
> signs of the book.

**Jump to:** [Recent changes](#recent-changes-and-conclusions) · [Tests](#all-the-tests-in-order) ·
[What comes next](#what-comes-next) · [Limits](#limits) · [How to reproduce it](#how-to-reproduce-it)

## Summary

*Last updated: 23 December 2026.*

![Upper half of side 3b: five lines of geometric signs with dots, engraved on incised lines](figuras/xvii_3b_detalle.jpg)

*Side 3b, upper half. Photo: G. A. Wiegers and P. S. van Koningsveld (Brill, 2023),
[figshare 24138933](https://doi.org/10.6084/m9.figshare.24138933.v1), CC BY 4.0; cropped, with adjusted contrast.*

- **What it is.** One of the Lead Books of the Sacromonte: engraved lead tablets, mostly in Arabic, that came to light in Granada
  at the end of the 16th century and were condemned by Pope Innocent XI in 1682. This one, number 17, was found at the end of
  1597. It was called *el Libro Mudo*, the mute book, because almost all of it is in a script nobody has been able to read.
- **Who made it.** The Lead Books are regarded as a forgery of their time, linked to the Moriscos of Granada. The editors of the
  2024 edition think their main author was very probably the Morisco translator Miguel de Luna. That is their conclusion, not an
  established fact.
- **The starting hypothesis is that there is no message.** The editors lean towards a mock cipher with no meaning, because it has
  many more distinct signs than the Arabic alphabet has letters. They give no count, so the claim can be checked. If it holds, "there
  is no message" will be as valid a result as any other.
- **How much there is.** 98 lines on 11 sides, counted in the 30 published photographs. That is about 2,800 signs, estimated by eye
  (between 2,300 and 3,300).
- **It is feasible.** A text of that size is enough to detect order between neighbouring signs, even with 20% of transcription
  errors (test 0). **Order does not mean language:** a text made up by hand can have it too.

This is a sister project of the [Voynich manuscript tests](https://github.com/coforfe/voynich-decipherment-tests) and follows the
same method: positive and negative controls, predictions sealed before they are checked, fixed seeds and a recorded source for every
external file.

## Recent changes and conclusions

*Latest first. Earlier sections are kept below as they were written.*

---

### Feasibility study · 23 December 2026

**In one sentence:** there is enough text and the photographs are readable, but it has to be transcribed from scratch.

- **All 30 photographs checked one by one.** 11 sides have lines in this script, 11 have Seals of Solomon and 8 are blank.
- **The 2024 edition does not transcribe the script.** It only edits side 1a, a poem in legible Arabic on a seal.
- **There are two other short samples** of the same script: one line in book 16 and six on a seal in book 18.
- **One clue can be measured.** Book 16 itself says that its line has 22 letters; they can be counted in the photograph.

**What cannot be claimed.** Anything about its content: neither that there is a message nor that there is none.

The details, with page references to the edition, are in [`informe_viabilidad.md`](informe_viabilidad.md) (in Spanish).

## All the tests, in order

Test 0 is a preliminary measurement on other texts. Tests on the Mute Book itself will start at 1.

| Test | Question | Verdict |
|:---:|---|---|
| 0 | Is there enough text to detect order between signs? | **Yes**, if the transcription has no more than 20% of errors |

## What comes next

1. Settle the list of signs with two clear sides, 3b and 8a, noting shapes and dots separately.
2. Transcribe them twice, independently, and measure the agreement. If fewer than 80% of the signs match, stop or rethink.
3. Transcribe the rest and seal the prediction of the first test: is there order between neighbouring signs?
4. Compare with the legible Arabic tablets of the other Lead Books and with invented scripts.

## Limits

- The number of signs is an estimate, not a count.
- The order of the tablets and the direction of writing have not been verified. Right to left is to be expected if the script
  imitates Arabic.
- The edition counts 16 tablets and the photographs show 15. The reason is unknown.
- No earlier statistical analysis was found, but the search was brief.
- No readings of single words are proposed here. A reading will only count if the same key works on tablets that were not used to
  obtain it.

## Where to read the results

The working files are in Spanish.

| File | Contents |
|---|---|
| [`informe_libro_mudo.md`](informe_libro_mudo.md) | Working record, test by test, with every command, seed and decision |
| [`informe_viabilidad.md`](informe_viabilidad.md) | Full feasibility study |
| [`analisis/recuento_caras.csv`](analisis/recuento_caras.csv) | Contents and number of lines of each side |
| [`docs/pruebas.csv`](docs/pruebas.csv) | Index of the tests: title and verdict (Spanish and English), scripts, seeds, results and the command to repeat them |
| [`resultados/`](resultados/) | Results in CSV, with their checksums in `SHA256SUMS` |
| [`datos/PROCEDENCIA.md`](datos/PROCEDENCIA.md) | Source of every external file: URL, date, licence and SHA-256 |

## How to reproduce it

You need Python 3.11 with numpy 2.4. The photographs (115.6 MB), the edition and the reference texts are not included. The first
script downloads the photographs; the two texts used by test 0 come from the addresses in
[`datos/PROCEDENCIA.md`](datos/PROCEDENCIA.md).

```bash
python3 -I analisis/descargar_laminas.py . XVII
python3 -I analisis/potencia.py .
python3 -I analisis/verificar_resultados.py . comprobar
python3 -I analisis/verificar_resultados.py . repetir 0
```

`comprobar` checks the results against the published checksums; `repetir` runs the test again in a temporary folder and compares.

## Credits

- Photographs: G. A. Wiegers and P. S. van Koningsveld, *Figures for The Lead Books of the Sacromonte and the Parchment of the Torre
  Turpiana* (Brill, 2023), CC BY 4.0. The tablets are kept at the Sacromonte Abbey, Granada.
- Edition: P. S. van Koningsveld and G. A. Wiegers, *The Lead Books of the Sacromonte and the Parchment of the Torre Turpiana: Granada,
  1588–1606* (Brill, 2024), CC BY 4.0.
- Comparison texts: OpenITI and Project Gutenberg.

The analyses were written and run with the help of Claude (Anthropic) as a programming assistant.

## Licence

- **Code** (`analisis/`): [MIT](LICENSE).
- **Reports, text, figures and results:** [CC BY 4.0](LICENSE-CC-BY-4.0.md).
- **Third-party material:** the photographs belong to their authors (CC BY 4.0) and the reference texts keep their own licence.
