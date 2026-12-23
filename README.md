# The Mute Book of the Sacromonte: a reproducible study

**English** · [Español](README.es.md)

> **Status: the first two sides transcribed, out of eleven.** Shapes are recorded, not letters: nothing has been read or deciphered, and
> it is not known whether there is a message.

**[Introduction: what the Mute Book is, who has tried to read it, and where things stand](informes/intro_en.html)** (HTML: download it
and open it in a browser)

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
- **It can be transcribed repeatably.** Two independent readings of sides 3b and 8a agree on 92% of the signs (test 1).
- **It is feasible.** A text of that size is enough to detect order between neighbouring signs, even with 20% of transcription
  errors (test 0). **Order does not mean language:** a text made up by hand can have it too.

This is a sister project of the [Voynich manuscript tests](https://github.com/coforfe/voynich-decipherment-tests) and follows the
same method: positive and negative controls, predictions sealed before they are checked, fixed seeds and a recorded source for every
external file.

## Recent changes and conclusions

*Latest first. Earlier sections are kept below as they were written.*

---

### Test 1 · 23 December 2026

![Chart with a real example of each shape: 21 bodies and 5 tails](figuras/cartilla_signos.png)

*The shapes used for the transcription: bodies above the line and tails (“cola”) below it. They are descriptive codes, not letters. Photos:
Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with even lighting.*

**In one sentence:** two independent readings of sides 3b and 8a give almost the same result, so the transcription can go on.

- **They agree on 92% of the signs** (body and tail). The minimum to go on was 80%, and chance would give 6%.
- **Where neither reader was in doubt, they match:** 415 of 416 signs. Nearly all the differences are where one of them had doubts.
- **There are more shapes than Arabic letters:** 33 seen twice or more, against 28 letters. This does not yet prove the editors right,
  because Arabic letters change shape with their position. Test 3 measures that.

**Predictions that failed.** One of four: agreement was expected to be between 60 and 80%, and it was higher.

**What cannot be claimed.** That the reading is correct. The four readers are the same Claude model and may share mistakes; test 2 will
check with others. The two sides are also among the clearest.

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

Test 0 is a preliminary measurement on other texts. Tests on the Mute Book itself start at 1.

| Test | Question | Verdict |
|:---:|---|---|
| 0 | Is there enough text to detect order between signs? | **Yes**, if the transcription has no more than 20% of errors |
| 1 | Do two independent transcriptions agree? | **Yes**, on 92% of the signs; still to be tried with other readers |

## What comes next

1. Test 2: repeat the transcription with readers that are not the same model.
2. Test 3: count the distinct signs and compare them with Arabic, counting its positional shapes, and with Spanish.
3. Test 4: measure whether each sign depends on the one before.
4. Test 5: transcribe two new sides, 4a and 5a, with the corrected protocol.
5. Test 6: check on them the rules found on the first two.

The design of each one is in [`informe_libro_mudo.md`](informe_libro_mudo.md) (in Spanish).

## Limits

- Only two sides have been transcribed, and all the readings come from a single Claude model.
- The total number of signs is an estimate, not a count.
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
| [`informes/intro_en.html`](informes/intro_en.html) | Introduction: history, attempts at reading it and current situation |
| [`analisis/protocolo_transcripcion.md`](analisis/protocolo_transcripcion.md) | Transcription rules and the code of each shape |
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
python3 -I analisis/recortar_renglones.py .
python3 -I analisis/verificar_resultados.py . comprobar
python3 -I analisis/verificar_resultados.py . repetir 0 1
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
