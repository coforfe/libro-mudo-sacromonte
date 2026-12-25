# The Mute Book of the Sacromonte: a reproducible study

**English** · [Español](README.es.md)

> **Status: all eleven sides with text transcribed. It follows rules and repeats pieces like words, but no simple key fits it, and it is not
> known whether it is a language or made up.** Nothing has been read or deciphered.

**[Introduction: what the Mute Book is, who has tried to read it, and where things stand](informes/intro_en.html)** (HTML: download it
and open it in a browser)

**Jump to:** [Recent changes](#recent-changes-and-conclusions) · [Detailed summary](#detailed-summary) · [Tests](#all-the-tests-in-order) ·
[What comes next](#what-comes-next) · [Limits](#limits) · [How to reproduce it](#how-to-reproduce-it)

## Executive summary

*Last updated: 25 December 2026, after test 94. The latest is under [Recent changes](#recent-changes-and-conclusions); each point is covered in more
depth in the [detailed summary](#detailed-summary).*

**Nobody has read the Mute Book yet, and neither have we.** What we do know is that its signs are not placed at random: they follow rules and form pieces that are
repeated. That may be a language, but it may also be a text made up out of habit. Today we cannot say which of the two it is.

![Upper half of side 3b: five lines of geometric signs with dots, engraved on incised lines](figuras/xvii_3b_detalle.jpg)

*Side 3b, upper half. It is one of the lead books found in Granada at the end of the 16th century. It has 98 lines and about 3,050 signs like these. Photo: G. A. Wiegers and
P. S. van Koningsveld (Brill, 2023), [figshare 24138933](https://doi.org/10.6084/m9.figshare.24138933.v1), CC BY 4.0; cropped, with adjusted contrast.*

### What we have found

**1. Some pieces are repeated, as if they were words.** They are short, nearly always come back unchanged and are usually close by (tests 33, 35, 39 and 59). They hold up even
when reading errors are allowed for (test 81).

![The same piece of five signs boxed on sides 3b, 4a, 4b and 5a](docs/img/resumen/1_trozo_repetido.jpg)

*The same piece of five signs on four different sides. It appears six times in the whole book. Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**2. It uses about 38 different signs, and the tail counts.** That is more than the letters of an alphabet and fewer than the shapes Arabic letters take (tests 3 and 83). Nor do they change shape
according to whether they join their neighbours, as those letters do (test 87). The stroke
below the line is not an ornament: with it and without it, they are different signs (tests 74 and 79).

![Three sign bodies, each without a tail and with it](docs/img/resumen/2_cola.jpg)

*Three bodies, each first without a tail and then with it. The blue triangle points to the sign. Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**3. The text changes little by little through the book, but some pieces come back.** Consecutive sheets resemble each other more than distant ones, and the pieces that are repeated change too
(tests 48 and 82). This fits its having been engraved more or less in the known order, or in the opposite one.
Some are missing from one or more sheets and return later: whoever made it was not copying only from what they had just written (test 90).

![Grid comparing sheets 3 to 8 two by two; the cells next to the diagonal are darker](docs/img/resumen/3_laminas.jpg)

*Sheets 3 to 8, compared two by two. Darker: they share more three-sign sequences than expected (test 48). The most, 7 and 8; the least, 3 and 8.*

**4. No simple key opens it.** Replacing each sign with a letter does not give a text in Arabic, Spanish, Latin, Italian, Catalan or Hebrew, nor in Spanish
written in Arabic letters (tests 16, 18 and 23). Nor does it work with filler signs, with syllables or with a key for each side (tests 19, 24 and 27). The latest search, with the signs properly counted,
recognised the key in all 88 control texts that had one, and found none in the book (test 88).

**5. The lines seem to end at the end of a word** (tests 45, 47 and 49). Whoever engraved it worked with whole pieces, whether real words or made-up ones.

**6. It is not the workshop's ordinary script, and its authors' own count holds.** The cover of this book carries a poem in Arabic that can be read. The mute signs are not those letters, neither
mirrored nor upside down (test 92). Another book from the same workshop, number 16, shows a line in an unknown script and says it has twenty-two letters: we count 22 signs (test 94). It has yet
to be shown that it is the same script.

![Two strips of signs: the upper one ends a line on the left and the lower one begins the next on the right](docs/img/resumen/4_veintidos.jpg)

*The passage in book 16, folio 6a: it ends a line on the left (above) and goes on at the start of the next, on the right (below). Some readable script shows at the edges. Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out.*

### What we do not know

- **Whether there is a message.** With all the measures together, the book fits among real texts and also among made-up ones (test 71). The editors think there is none.
- **In which direction it was written** (tests 52 and 84), or what each sign stands for.
- **How often our readings are wrong.** They are all by Claude models. Two of them agree on 89% of the signs; one by a person is still missing.

This is a sister project of the [Voynich manuscript tests](https://github.com/coforfe/voynich-decipherment-tests) and follows the
same method: positive and negative controls, predictions sealed before they are checked, fixed seeds and a recorded source for every
external file.

## Recent changes and conclusions

*Latest first. Earlier sections are kept below as they were written.*

---

### Tests 92 to 94 · 25 December 2026

![Four strips: a line of the Mute Book, two sides of the seal in book 18 and one side of the readable poem on the cover](docs/img/pruebas/092_096_dos_escrituras.jpg)

*From top to bottom: a line of the Mute Book (side 6b), two sides of the seal in book 18, with pairs of marks between the signs (test 94), and the readable script of the cover (side 1a, test 92). Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out.*

**In one sentence:** we changed approach, compared the Mute Book with what the same workshop left in readable form, and the line said to have 22 letters has 22 signs.

- **Why change.** After 91 tests, measuring the row of signs again no longer tells language from invention (test 71). Outside support is needed, and there is some: the other books from the same workshop can be read.
- **The signs are not the workshop's readable script** (test 92), neither as it is, nor mirrored, nor upside down, nor turned round. Two out of three are bars with legs, triangles or other shapes that the script of the cover hardly has.
- **The line of "22 letters" in book 16 has 22 signs** (test 94). Four blind readers count 23, 21, 21 and 22 in the original photograph. Stretches of the Mute Book of the same length have 28 on average, and only 9% have from 20
  to 24. In the printed figure the count was 24, or up to 28, and nothing could be decided (test 93).
- **The seal in book 18 has marks that look like separators** (test 94, seen after checking): pairs of marks between groups of one to three signs. The Mute Book has hardly any. They still need a test of their own.

**Predictions that failed.** Three out of nine: one in test 93 and two in test 94. We expected the seal and book 16 to read like the Mute Book; they share the kind of strokes, but in different proportions.

**What cannot be claimed.** That the three scripts are the same, although the editors think so. Nor that there is a message: the signs of a made-up script can be counted too. Next to the passage in book 16
there are three or four signs that could not be assigned to either script.

---

### Tests 87 to 91 · 24 December 2026

![Four lines: a piece of six signs on sides 4b and 6b, in blue, and another on sides 5a and 8a, in orange](docs/img/pruebas/087_091_vuelven.jpg)

*Two pieces of six signs that disappear and come back unchanged. The blue one is on sheets 4 and 6, and missing from 5; the orange one is on 5 and 8, and missing from 6 and 7 (test 90). Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** each sign does not stand for a letter in any of the languages tried, and whoever made the book went back to words they had not used for whole sheets.

- **No key fits with the signs properly counted** (test 88). The method recognises the key in all 88 control texts that have one; in the book, the best of 44 combinations predicts worse than having none. It is
  the firmest "no" so far.
- **Words that fall out of use come back** (test 90). A recipe that copies only what is recent gets 2% of the vote; one that remembers everything, 62%, and a real text, 36%.
- **The signs are not shapes of the same letter according to its place, as in Arabic** (test 87). That would show very clearly, and it does not.
- **There is order between signs separated by another one; beyond that, hardly any** (test 89). It does not say what kind of text this is.
- **The stroke looks thinner towards the bottom on all eleven sides** (test 91), but the photographs also get darker towards the bottom. It is not a sign of tiredness.

**Predictions that failed.** Four out of 15: one in test 89, one in test 90 (narrowly) and two in test 91.

**What cannot be claimed.** That there is no message: less simple keys remain. Nor that there is one: someone who makes up words can also remember them and go back to them.

---

### Tests 82 to 86 · 24 December 2026

![Sampler of 35 sign shapes, each pointed out by a blue triangle](docs/img/pruebas/082_086_signos.jpg)

*The 35 shapes that reading errors do not explain (test 83), from the most frequent to the least. The blue triangle points to each sign among its neighbours. They are not letters: nobody knows what they stand for. Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** the book uses about 38 different signs, more than an alphabet and fewer than Arabic with all its shapes, and from one sheet to another the words change too, not only the signs.

- **About 38 signs, at least 29 of them certain** (test 83). Of the 57 shapes seen, 22 may be reading errors. The editors' argument, too many signs for an alphabet, holds only in part.
- **The words change too** (test 82). Once the change in the signs is discounted, distant sheets still share fewer pieces. This settles the doubt left by test 81.
- **Part of the change in the drawing may come from the photograph, but not all of it** (test 86).
- **The tail does not tell the direction of writing** (test 84). It says a lot about the second sign to the right, and we do not know why.
- **Splitting words at the end of the line hardly brings real texts closer to the book** (test 85).

**Predictions that failed.** One of 15, in test 84. The three of test 85 hold by very little and do not count as progress.

**What cannot be claimed.** That there is a text to read: 38 signs fit a language written in several ways, and also a made-up text. "Words" here are pieces that are repeated.

---

### Tests 77 to 81 · 24 December 2026

![Three signs, one per row, as they appear on sheets 3 to 8](docs/img/pruebas/077_081_dibujo_por_lamina.jpg)

*The same three signs, one per row, on sheets 3 to 8. Test 78 compares how they are drawn. One clear example of each; a single one is not enough to judge the hand. Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** the tail makes different signs, and the idea of two hands, one in each half of the book, loses strength.

- **A body with a tail and without it behave like two signs** (test 79). They have different neighbours even when each piece is counted only once.
- **The text does not change suddenly in the middle of the book** (test 77), and the drawing of the signs changes from some sheets to others, without a clean break (test 78). This lowers what test 76 suggested.
- **The repeated pieces hold** even when as many errors are added as would remain (test 81). The result on the tail holds in 80% of the trials.
- **A real text that repeats recent words, like a prayer, does not fit better** (test 80). What most separates the real texts is the edge of the line.
- **A qualification to tests 44 and 48:** consecutive sheets resemble each other more, but for that it is enough for the signs to change little by little. It does not prove that the words change (test 81).

**Predictions that failed.** Seven of 15: one in test 77, two in test 78, all three of test 80 and one in test 81.

**What cannot be claimed.** What each sign stands for, or that there is a language: made-up writing can have different signs too. Nor that a single person engraved it.

---

### Tests 72 to 76 · 24 December 2026

![Four lines from sides 3b, 4a and 4b with the same piece of five signs boxed](docs/img/pruebas/072_076_mismas_colas.jpg)

*The same piece of five signs in four lines from sides 3b, 4a and 4b. The bodies, above the line, are repeated, and so are the tails, below it (test 74). Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** the tail of the signs is part of the pieces that are repeated, and around the middle of the book the way of sharing out the room changes.

- **The tail is not an ornament** (test 74). When three signs are repeated, so are their tails, far more than the neighbouring signs explain.
- **Something changes between sheets 5 and 6** (test 76). The room each shape takes differs between sheets 3 to 5 and sheets 6 to 8. It does not seem to come from the readings, but a single sign weighs a lot: without it only a weak hint remains.
- **Errors remain where the two readings agree** (test 73): around 7% in the middle of the line and 17% at the right edge, with a wide margin.
- **Mixing the two models clarifies nothing** (test 72): the book fits equally with real or made-up words, and with both ways of repeating them.
- **We do not know which sheet was engraved first** (test 75).

**Predictions that failed.** Seven of 15: two in test 72, one in test 73, two in test 75 and two in test 76.

**What cannot be claimed.** That two people engraved it: the same hand changes with time, with another tool or with another plate. Nor what the tail stands for: the same would happen in made-up words.

---

### Tests 67 to 71 · 24 December 2026

![Three rows of signs that look alike, with four examples of each](docs/img/pruebas/067_071_parecidos.jpg)

*Three pairs of signs that get confused when reading, one per row: four examples of one and four of the other. Test 70 merges them and repeats the main results. Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** with all the measures at once, the book falls between a text made up with our recipe and a real text, and it fits in both.

- **Everything together does not decide** (test 71). The rule is right on 99% and 97% of the controls, but it hesitates with the book: 65% for the recipe and 35% for the real texts. The lines pull towards the recipe; the
  repetitions, towards the real text. This reduces the advantage that tests 32, 37 and 60 gave to the recipe.
- **If there are words, they would be short**, three or four signs (test 67). That alone does not explain how the lines end.
- **It does not seem to contain repeated phrases** (test 69). The test cannot see grammar: in real texts of this size, without repeated phrases, it is hardly ever seen either.
- **New sequences keep appearing up to the last side** (test 68): six in every ten.
- **The main results do not come from confusing similar signs** (test 70), as long as the tail is taken into account. Without it, the repeated pieces no longer stand out.

**Predictions that failed.** Seven of 15: one in test 68, two in test 69, one in test 70 and all three of test 71.

**What cannot be claimed.** That the book is made up, or that it is a language: neither of the two models describes it fully.

---

### Tests 62 to 66 · 24 December 2026

![Lines from sides 3b, 4a and 4b with the same piece boxed in different places](docs/img/pruebas/062_066_distinto_lugar.jpg)

*The same piece of four signs falls in different places on the line, unlike in a litany (test 65). The last two strips are the same line, where it appears twice. Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** the main results do not depend on how the readings were combined, and the right edge still has preferred signs when it is reread blind.

- **The repeated pieces and the likeness between consecutive sheets are firm** (test 66): they come out the same with each reading separately, and also with that of another model on two sides.
- **The right edge is still marked** (test 64). Two new readers read the ends of the lines mixed with other pieces, without knowing which were which. The edges are read worse, but the preferred signs are the same.
  Test 50, left in doubt in the previous batch, regains strength.
- **It does not look like a litany or a list with equal beginnings** (test 65): the repeated pieces do not fall at the same place in the line.
- **The ends of the lines are not explained by simply copying whole words** (tests 62 and 63). The cuts say that 17% of the lines split a word; the room left over, 66%. What fits best is that a word
  that fitted was chosen (53% of the vote) or that some were split (31%).

**Predictions that failed.** Two of 15: that no share of split lines would reconcile tests 47 and 61 (it failed by very little), and that the right edge would no longer look marked.

**What cannot be claimed.** That whoever engraved it made up the text because they could choose words: words shorter than assumed would also leave little room.

---

### Tests 57 to 61 · 24 December 2026

![Side 7b, badly worn, with orange boxes on the signs where the two readings disagree](docs/img/pruebas/057_061_no_coinciden.jpg)

*Side 7b, the most worn. In orange, the signs where the two readings disagree. Over the whole book, this happens more at the ends of the lines (test 58). Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** the pieces that are repeated do exist and are not an effect of the pairs of signs; the marked right edge, on the other hand, is now in doubt, because it is read worse.

- **Whole pieces are repeated** (test 59), beyond the favourite pairs of signs of each side, also without 3b. This is the clearest result of the batch. It does not tell whether they are words of a language or made up.
- **The ends of lines are read worse** (test 58). The two readings disagree on 22% of the signs, against 11% elsewhere. The preferred signs of the right edge (test 50) could come from that.
- **The lines lean towards the recipe, without deciding** (test 60): 74% against 26% for the real texts fitted to the book.
- **Less room is left at the end of the lines than whole words would leave** (test 61), and there is no sign that the signs were squeezed. Either the words are very short, or some are split, or one that fitted was chosen.
- **The earlier tests hold without the illegible signs** (test 57). Six of 89 predictions change, nearly as many as when signs are removed at random (4 or 5), and no conclusion does.

**Corrections.** In the previous batch we said that test 45 lost strength without the illegible signs. That was a single draw: over 40, it gains it. And tests 12, 18, 21 and 45 had very close predictions, which
change with a few signs.

**Predictions that failed.** Six of 15: two in test 57, one in test 58, two in test 60 and one in test 61.

**What cannot be claimed.** That the book is made up because its lines look more like those of the recipe: the real texts also give lines as unusual as these 15% of the time.

---

### Tests 52 to 56 · 24 December 2026

![Side 6a with the gap on the left of each line in blue and the one on the right in orange](docs/img/pruebas/052_056_huecos.jpg)

*Side 6a. In blue, the gap left on the left of each line; in orange, the one on the right. The side where writing ends was expected to leave more room, but there is no clear difference (test 52). Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** a batch with little progress: the hint of writing from right to left weakens, and the lines, which do not split words, do not tell us either whether those words are real.

- **The direction of writing is still unknown** (test 52). On the seven remaining sides, the gap on the left is not clearly larger than the one on the right.
- **The marked right edge does not help to find out** (test 53). In Italian and Latin the end of words is marked more; in Arabic and in made-up words, neither end is.
- **The lines do not separate language from invention** (test 54). The book fits among the texts of the recipe and also among the real ones.
- **We still cannot separate the words** (test 55), even knowing that the lines end with them.
- **It is not known which side of each sheet comes first** (test 56). The editors' order and the order by folios are tied.

**A flaw corrected.** Seventeen signs that were illegible or had no code counted as signs in some tests, and several are right at the right edge. In test 54 they change the result, and both are given: the sealed one and the
corrected one. Repeating tests 44, 45, 47, 48, 49, 55 and 56 without them changes no conclusion, although test 45 loses strength. The others will be reviewed in test 57.

**Predictions that failed.** Eleven of 15: two in test 52, one in test 53, two in test 54 (because of that flaw), and all three in tests 55 and 56.

**What cannot be claimed.** That there are no words because the method does not separate them: its comparison text is made from the pairs of signs of the book itself.

---

### Tests 47 to 51 · 24 December 2026

![Side 4b with the last sign on the right of each line boxed in blue](docs/img/pruebas/047_051_borde_derecho.jpg)

*Side 4b. In blue, the last sign on the right of each line. Some signs are preferred at that edge; nothing is seen at the left one (test 50). Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** everything suggests that whoever engraved the book did not split words at the end of a line, and consecutive sheets resemble each other more than distant ones; we still do not know the
direction of writing, or whether the words are real.

- **The lines end at the end of a word** (tests 47 and 49). The text does not run from one line to the next splitting words, either to the right or to the left. The engraver
  worked with whole pieces.
- **The sheets seem to follow the known order** (test 48). Consecutive ones share more sequences than distant ones, also without 3b. This holds equally for the editors' order and for the order by
  folios, which are almost the same one read backwards.
- **The right edge has preferred signs** (test 50): what is learned on some lines holds on others. Nothing can be seen at the left edge.
- **The most frequent pieces do not decide between language and invention** (test 51). The result changes when a single side is removed.

**Predictions that failed.** Six of 15: two in test 47 and one in test 49, because writing from right to left was expected to show; one in test 50, and two in test 51.

**What cannot be claimed.** The direction of writing. Nor that there is a language: someone who makes up words can also avoid splitting them and prefer certain signs to end them.

---

### Tests 42 to 46 · 24 December 2026

![Side 5a with the last three signs of each line in blue and the first three of the next in orange](docs/img/pruebas/042_046_uniones.jpg)

*Side 5a. Test 45 looks at the join between the end of one line (blue) and the start of the next (orange): if a word ran on from one to the other, its signs would fit together as they do inside the line. Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** the lines end just where a method that separates words would cut, which may tell us the direction of writing; the recipe has still not failed, but the
new measures do not tell it apart from a real text.

- **Line ends do not fall just anywhere** (test 45). Either they fall at the end of a word, or the book was written from right to left and we joined the lines on the wrong side.
  The next test will look into it.
- **The words cannot be separated** (test 45). The pieces learned on some lines do not help on the others.
- **The recipe is also right on new measures** (test 43). But real texts with repeated phrases pass too, so it settles nothing.
- **The vocabulary seems to change little by little** (test 44). The two halves of a side share more than two different sheets. That the two sides of a sheet also share more is
  only a hint.
- **3b uses the same signs in different proportions** (test 46). Once this is allowed for, no other difference can be seen.

**Correction.** Tests 34 and 40 said that a foot is missing at the right edge. What is missing is the whole sign that carries it: the foot is part of the sign and does not serve to
link (test 42).

**Predictions that failed.** Nine of 15: two in test 42, one in test 43, two in test 44, all three in test 45 and one in test 46.

**What cannot be claimed.** That lines end at the end of a word, or in which direction the book was written. Nor that it is made up: measures are needed that a language and
the recipe cannot share.

---

### Tests 37 to 41 · 24 December 2026

![Sides 3b and 8a, next to each other](docs/img/pruebas/037_041_3b_y_8a.jpg)

*Sides 3b and 8a, read again by other readers in test 38. Side 3b still stands apart from the rest; 8a does not. Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** the book fits among the texts of a recipe that makes up words and repeats them unchanged, and what is repeated behaves like short words, each
side having its own.

- **The recipe that repeats without changes is the closest** (test 37). It is the first model among whose texts the book does not stand out: 12% are as unusual as it is.
  Real texts with repeated phrases are left out.
- **Words are repeated, not phrases** (test 39). Equal pieces nearly run out at six signs, and they appear between different neighbours.
- **The writer's memory reaches across almost a whole side** (test 41). Within their side, sequences come back two to four times more often than between
  different sides. Beyond 200 signs, this only happens on 3b.
- **Side 3b really is different** (test 38). Read again by others with another protocol, it still stands apart from the rest. 8a, on the other hand, resembles them.
- **The right edge is not just lack of room** (test 40). The missing foot is also missing where it would fit. It may serve to link with the next sign; this has yet to be
  tested.

**Predictions that failed.** Five of 15: all three in test 38, because the same was expected of both sides, and two in test 41, because a shorter memory was expected.

**What cannot be claimed.** That the book is made up. The recipe was written knowing almost all the measures, and it remains to be seen whether it is right on others. The
repeated pieces may be words of a language or made-up words: none of these tests tells them apart. The corrected protocol improved the reading of 3b and
worsened that of 8a, so its advantage on the photos is not clear.

---

### Tests 32 to 36 · 24 December 2026

![Side 3b with the same piece of five signs boxed four times on nearby lines](docs/img/pruebas/032_036_igual_y_cerca.jpg)

*Side 3b. The same piece of five signs appears four times within four lines: unchanged (test 33) and close by (test 35). Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** what is repeated is nearly always repeated unchanged and close by, and no real text tried comes as close to the book as a made-up recipe.

- **Real texts do not match the recipe** (test 32). This time the comparison is even: they are fitted to the book too, and some carry phrases that are repeated
  many times. Of 25 measures, the book falls outside on 7 or 8 against them, and on 2 or 3 against the recipe.
- **The repetitions are mostly exact** (test 33). The differences between similar pieces are those left by reading errors. The writer did not often change what was
  being repeated.
- **What is repeated is close by** (test 35), one or two lines away. There are no two alternating texts, and the direction of writing does not change from line to
  line.
- **The right edge is somewhat different** (test 34). A foot that points to the right is nearly always missing there; it may just be lack of room.
- **The corrected protocol reduces the errors** (test 36), from 7.2 to 5.7%, and the readers agree more. It will be used for new readings.

**Predictions that failed.** Six of 15: one in test 32, because repeated phrases were expected to be enough; all three in test 33, because copies with changes were
expected; and two in test 34, about the left edge and the dots.

**What cannot be claimed.** That the book is made up. The repeated phrases in test 32 were built from ordinary texts: a real prayer or list might come closer.
Repeating words unchanged is also what a language does.

---

### Tests 27 to 31 · 24 December 2026

![Start of two computer-drawn lines, one slightly worn and one badly worn](docs/img/pruebas/027_031_renglones_dibujados.jpg)

*These are not from the book: they are lines we drew ourselves, with a known solution, one slightly worn and one badly worn. They are used to count the readers' errors (test 31).*

**In one sentence:** someone copying, with changes, what they had just written would produce a text very much like this one, and changing the key on each side
does not open it either.

- **A made-up recipe almost imitates the book** (test 29). The writer goes back to recent words, sometimes with a change. On 25 measures at once, the book is
  right at the limit of what the recipe gives, and falls outside on two. Against the real texts tried, it falls outside on 13 or 14.
- **That recipe explains why the text changes from side to side** (test 29), with no change of hand or subject.
- **A different key for each side does not fit either** (test 27). Three combinations in Arabic narrowly passed the threshold. With more controls, none
  held up.
- **The dots hardly tell signs apart** (test 30): it shows in only one of nine shapes. In Arabic it would show in about five.
- **The previous line is not copied** (test 28). Lines two apart do resemble each other, and we do not know why.
- **The new protocol does not reduce the errors** (test 31). It fixes some confusions and creates others.

**Predictions that failed.** Five of 14: one in test 27, because of the three false alarms; one in test 28, because the book does not fall with the real texts;
one in test 29, because the recipe does not need to change from side to side; one in test 30, because the dots tell signs apart less than expected; and one in
test 31, because the error does not go down.

**What cannot be claimed.** That the book is made up. The recipe was written knowing the measures of the book and is fitted to it; the real texts are not. The
recipe also imitates nearly all the real texts. It has yet to be compared with very repetitive real texts, with formulas or lists.

**Correction.** The record of test 26 said that consecutive lines share more signs. That was an effect of line length, and it is now noted there.

---

### Tests 22 to 26 · 24 December 2026

![Four lines of side 3b with the signs that carry dots above boxed](docs/img/pruebas/022_026_puntos.jpg)

*Side 3b, four lines. In blue, the signs with dots above in both readings. Some shapes nearly always carry them and others hardly ever do (test 25). Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** the dots follow rules and the text changes from side to side, but no key holds up, with letters or with syllables.

- **The readers get one sign in ten wrong, and nearly always the same ones** (test 22). This was measured with drawn lines whose solution is
  known. On lightly worn lines they miss 2%; on badly worn ones, 20 to 24%.
- **No key holds up with all eleven sides** (test 23). The method now detects nearly all the keys in the controls, also with two signs per letter.
  Three combinations narrowly passed the threshold, and all three fell when the key was searched for on other sides.
- **Syllables do not fit either** (test 24), in five languages.
- **The dots depend on the shape of the sign** (test 25). Of the 24 most used shapes, 11 hardly ever carry them and 5 carry them more than 80% of the
  time. Arabic also has letters with dots and letters without them.
- **The text is not the same on every side** (test 26). The difference is larger than in a single running text and does not seem to come from the
  reading.

**Predictions that failed.** Eight of 14. Three in test 22: the readers agree more than expected, also in their mistakes. Two in test 23, because of the
three false alarms. One in test 25: the dots depend a little on the place in the line. Two in test 26: so much difference between sides was not
expected.

**What cannot be claimed.** That the dots tell letters apart: a rule for decoration would give almost the same result. Nor why the text changes between
sides: it may be the subject, repeated formulas, another hand or another way of inventing. Nor that there is no message.

---

### Tests 17 to 21 · 23 December 2026

![The eleven sides with text, from 3b to 8b](docs/img/pruebas/017_021_once_caras.jpg)

*The eleven sides with text, now transcribed (test 21): 98 lines and about 3,050 signs. Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** the eleven sides with text have been transcribed, and there is still no key, even with more languages or with filler signs.

- **Transcription complete** (test 21): 98 lines and about 3,050 signs. On the last three sides the readings agree on 87%; on 7b, badly worn, on
  81%.
- **The repeated sequences come back on new sides once more** (test 21), for the third time: 54 times, against about 37 expected.
- **No key fits in Spanish in Arabic letters, Italian, Catalan or Hebrew** (test 18). In all 30 combinations, the key predicts worse than having
  none.
- **Nor does one if there are filler signs** that say nothing (test 19).
- **Can those negatives be trusted?** (test 17). With one sign per letter, yes: the method withstands 10% of reading errors and nearly always
  20%. With two signs per letter, much less.
- **The tail depends on the neighbouring signs** (test 20). It is not clear whether it is part of the letter or changes with position, as in Arabic.

**Predictions that failed.** Five of 17. Three in test 17: the method withstands somewhat less than expected, and the other model departs more from
our reading. One in test 18: several searches reached the same key, although the key did not work. One in test 20: the tail also depends a little on
the place in the line, perhaps because the edge makes it hard to see.

**What cannot be claimed.** That there is no message. Syllables, and several signs per letter with more text, have yet to be tried. Spanish in
Arabic letters was tried with one spelling only, and with another the method hardly detects it. Nor is it known how many mistakes the readers share.

---

### Tests 12 to 16 · 23 December 2026

![Three rows of signs: four examples without a tail and four with a tail for each body](docs/img/pruebas/012_016_colas.jpg)

*One body per row: four examples without a tail and four with it. They are used differently (test 14). Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** the text still looks like a language when compared with more elaborate made-up texts, but replacing each sign with a letter
does not work in any of the languages tried.

- **It looks more like a language than like six kinds of made-up text** (test 12), including the stocks of meaningless words that fooled test 11.
  The 15 closest texts are Arabic. Added later: two made-up texts built to measure do come close to it at times.
- **No simple key fits** (test 16). In all 24 combinations tried, the best key predicts worse than having no key. On real texts of the same
  size, the method recovers almost all the letters.
- **The tail changes how a sign is used** (test 14). Signs with the same body and a different tail are not two ways of writing the same thing.
- **It cannot be cut into words** (test 13): on real texts, two out of three cuts are wrong. The repeated sequences do come back on the two new
  sides.
- **The transcription holds** (test 15): 89% agreement on 6a and 6b.

**Predictions that failed.** Three of 17. Two in test 14: signs with the same body were expected to be used in similar ways. One in test 16: one
of the 24 keys passed the threshold by a very small margin. Repeating the search gives a different key each time, so chance explains it.

**What cannot be claimed.** That there is no message: signs that say nothing, syllables, other languages and Spanish written in Arabic letters have
yet to be tried. Nor that there is one, or that the language is Arabic. And if the readers share many mistakes, test 16 could miss a key that
exists.

---

### Tests 7 to 11 · 23 December 2026

![The same sequence of three signs boxed on sides 3b, 4a, 5a and 4b](docs/img/pruebas/007_011_secuencias.jpg)

*The same sequence of three signs on sides 3b, 4a, 5a and 4b. Side 4b was transcribed after the prediction had been sealed (test 9). Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** the text repeats sequences as a language does, and unlike the simplest made-up texts, but it cannot yet be told apart
from made-up words that are repeated.

- **Sequences of three signs are repeated** (test 7): 174 times, against about 132 that the order between neighbours would explain.
- **They come back on new sides** (test 9). What is learned on four sides holds on 4b and 5b, transcribed after the prediction was sealed, and
  more strongly than in almost all the comparison texts.
- **It looks like a language and not like three simple made-up texts** (test 11): random signs, habits between neighbours, and copying with
  changes. Of what has been tested, the closest is Arabic counted by letters. This is not an identification: only Arabic and Spanish were
  compared.
- **That test has a hole.** Added later: a stock of meaningless words that are repeated passes for a language 99% of the time.
- **The transcription improves** (test 8): 90% agreement on 4b and 5b. On 5b there are three signs engraved between two lines.
- **The direction is still unknown** (test 10). The gaps next to the edge give a weak hint of right to left, on two sides only.

**Predictions that failed.** One of 17: the sequences were expected to come back more weakly than in Arabic, and they did so more strongly.

**What cannot be claimed.** That there is a message, or that the language is Arabic. Nor that the repeated sequences are words.

---

### Tests 2 to 6 · 23 December 2026

![The same pair of signs boxed on sides 3b, 4a, 5a and 5b](docs/img/pruebas/002_006_parejas.jpg)

*A pair of signs that attract each other: on 3b and 8a it appears 11 times, and chance would give about 4 (test 4). Here, on sides 3b, 4a, 5a and 5b. Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** the signs follow an order, and that order is repeated on sides not looked at before; whether it is that of a language
is not known.

- **There is order between neighbouring signs** (test 4). In 5,000 shuffles, there was never as much. It also appears in the reading by
  another model.
- **The order belongs to the book, not to two sides** (test 6). The rules learned on 3b and 8a hold on 4a and 5a, transcribed after the
  prediction was sealed. They are about as strong as in Arabic by letters, and weaker than in Spanish.
- **The count of signs falls in between** (test 3). There are 41 shapes without counting dots; in samples of the same size, Arabic has about
  19 by letters and about 49 by position. Having more signs than letters is not enough to rule out an alphabet.
- **The transcription holds on new sides** (test 5): 87% agreement on 4a and 5a.
- **But it depends on the reader** (test 2). Another Claude model agrees on 79%, below the 80% that had been set. On the signs without doubt
  it rises to 92%.

**Predictions that failed.** None of 21.

**What cannot be claimed.** That there is a language, or that it is Arabic: someone making up a script by hand also falls into habits. Nor
that the reading is correct, because all the readers are Claude models. A human reading is still needed.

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

![Three sheets: one with lines of writing, one with a seal of Solomon and one blank](docs/img/pruebas/000_tres_caras.jpg)

*The three kinds of side: with lines of the script (5a), with a seal of Solomon (1a) and blank (0a). Photos: Wiegers and Van Koningsveld (Brill, 2023), CC BY 4.0; cropped, with the light evened out and the marks added.*

**In one sentence:** there is enough text and the photographs are readable, but it has to be transcribed from scratch.

- **All 30 photographs checked one by one.** 11 sides have lines in this script, 11 have Seals of Solomon and 8 are blank.
- **The 2024 edition does not transcribe the script.** It only edits side 1a, a poem in legible Arabic on a seal.
- **There are two other short samples** of the same script: one line in book 16 and six on a seal in book 18.
- **One clue can be measured.** Book 16 itself says that its line has 22 letters; they can be counted in the photograph.

**What cannot be claimed.** Anything about its content: neither that there is a message nor that there is none.

The details, with page references to the edition, are in [`informe_viabilidad.md`](informe_viabilidad.md) (in Spanish).

## Detailed summary

- **What it is.** One of the Lead Books of the Sacromonte: engraved lead tablets, mostly in Arabic, that came to light in Granada
  at the end of the 16th century and were condemned by Pope Innocent XI in 1682. This one, number 17, was found at the end of
  1597. It was called *el Libro Mudo*, the mute book, because almost all of it is in a script nobody has been able to read.
- **Who made it.** The Lead Books are regarded as a forgery of their time, linked to the Moriscos of Granada. The editors of the
  2024 edition think their main author was very probably the Morisco translator Miguel de Luna. That is their conclusion, not an
  established fact.
- **The starting hypothesis is that there is no message.** The editors lean towards a mock cipher with no meaning, because it has
  many more distinct signs than the Arabic alphabet has letters. They give no count, so the claim can be checked. If it holds, "there
  is no message" will be as valid a result as any other.
- **How much there is.** 98 lines on 11 sides, counted in the 30 published photographs. That is about 3,050 signs, according to the
  two readings.
- **It can be transcribed, with caution.** Two readings by the same model agree on 89% of the signs, from 81 to 98% depending on the side; a different
  model, on 79% (test 2).
- **Each sign depends on the one before, by the same rules on different sides** (tests 4 and 6). The order is similar to that of Arabic
  counted by letters.
- **Whole sequences are repeated too, and they come back on new sides** (tests 7, 9, 13 and 21). A language behaves like that. A simple
  stock of made-up words gives something else (test 12). But copying recent words with changes gives almost the same as the book on 25 measures at
  once (test 29), and if they are copied unchanged the book fits among the made-up texts (test 37). Real texts are further away, even when fitted to the
  book and with repeated phrases (test 32), but with 22 measures at once the book falls between the two and fits in both (test 71). This does not
  prove that it is made up.
- **Short pieces are repeated, like words** (tests 39 and 59), nearly always unchanged (test 33) and close by (test 41). The vocabulary seems to change little by little, and not only the signs (tests 44 and 82). What falls out of use can come back (test 90).
- **The lines seem to end at the end of a word**, whether real or made up (tests 45, 47 and 49), although less room is left over than expected (tests 61 to 63). If there are words,
  they would be short, three or four signs (test 67). Some signs are
  preferred at the right edge (tests 50 and 64). The direction of writing
  is not yet known: the weak hint of right to left in test 10 is not confirmed on seven other sides (test 52).
- **Consecutive sheets resemble each other more than distant ones** (test 48). This fits their having been engraved more or less in the known order, or in the opposite one.
- **Around the middle of the book the room given to the signs changes** (test 76). But the text does not change suddenly (test 77), and the drawing changes from
  some sheets to others without a clean break (test 78): two hands, one in each half, now seems less likely.
- **The tail of the signs is part of the pieces that are repeated**, not an ornament (test 74). The same body with and without a tail behaves like two different signs (test 79).
- **No simple key fits.** Replacing each sign with a letter does not work in any of the six languages tried, nor in two ways of writing
  Spanish in Arabic letters (tests 16, 18 and 23). Nor does it if some signs say nothing (test 19) or if each one stands for a syllable
  (test 24), nor with a different key for each side (test 27), nor with the signs properly counted (test 88).
- **It is not the workshop's readable script**, in any position (test 92). The passage in book 16 said to have 22 letters has 22 signs, and the seal in book 18 has marks that look like separators
  (test 94). Both share the kind of strokes of the Mute Book, but it has not been shown that the script is the same.
- **The dots are not random.** Some shapes nearly always carry them and others hardly ever do (test 25). There is almost no sign
  that they tell one sign from another (test 30).
- **The text changes from one side to another** more than a single running text does (test 26). The one that stands furthest apart is 3b (test 38), which uses the same signs in different proportions (test 46).
- **There are about 38 different signs, at least 29 of them certain** (test 83). That is more than the letters of an alphabet, but fewer than the shapes Arabic letters
  take according to their position (test 3): the number of signs does not rule out a text.
- **It is feasible.** A text of that size is enough to detect order between neighbouring signs, even with 20% of transcription
  errors (test 0). **Order does not mean language:** a text made up by hand can have it too.

## All the tests, in order

Test 0 is a preliminary measurement on other texts. Tests on the Mute Book itself start at 1.

| Test | Question | Verdict |
|:---:|---|---|
| 0 | Is there enough text to detect order between signs? | **Yes**, if the transcription has no more than 20% of errors |
| 1 | Do two independent transcriptions agree? | **Yes**, on 92% of the signs; lower with another model (test 2) |
| 2 | Does a reader from another model transcribe the same? | **Not quite**: 79%, and 92% on the signs without doubt |
| 3 | Are there too many distinct signs for an alphabet? | **Not clear**: more than letters, fewer than the shapes of Arabic |
| 4 | Does each sign depend on the one before? | **Yes**, clearly; it does not prove there is a language |
| 5 | Does the agreement hold on new sides? | **Yes**, on 87% of the signs of 4a and 5a |
| 6 | Do the order rules of 3b and 8a hold on new sides? | **Yes**, on both new sides |
| 7 | Are sequences of three signs repeated more than expected? | **Yes**: 174 times, against about 132 |
| 8 | Does the agreement hold on two more sides? | **Yes**, on 90% of the signs of 4b and 5b |
| 9 | Do the sequences of the other sides come back on 4b and 5b? | **Yes**, and more than expected |
| 10 | In which direction were the lines engraved? | **Not clear**: a weak hint of right to left |
| 11 | Does it look more like a language or like a text made up with simple rules? | **Like a language**, but made-up words that are repeated would look the same |
| 12 | Can a language be told from a stock of made-up words? | **Yes, and the book looks like a language**; a made-to-measure text can pass |
| 13 | Can the text be cut into units similar to words? | **Not reliably**; the repeated sequences do come back on 6a and 6b |
| 14 | Are there signs that are variants of the same one? | **None found**: changing the tail changes how the sign is used |
| 15 | Does the agreement hold on 6a and 6b? | **Yes**, on 89% of the signs |
| 16 | Does a simple key fit? | **No**, not in Arabic, Spanish or Latin |
| 17 | How many reading errors can the key test withstand? | **10%, and nearly always 20%**, with one sign per letter; with two, far fewer |
| 18 | Does a key fit in Spanish written in Arabic letters, or in other languages? | **No**; with another spelling the method would hardly detect it |
| 19 | Are there signs that say nothing? | **None found**: no key fits with them either |
| 20 | What does the tail depend on? | **On the neighbouring signs**; whether it is part of the letter is unclear |
| 21 | Do the agreement and the repetitions hold on 7a, 7b and 8b? | **Yes**: 87% agreement, and the sequences come back |
| 22 | How many mistakes do the readers really make? | **One sign in ten**, and nearly always both on the same ones |
| 23 | Does a key fit using all eleven sides, also with two signs per letter? | **No**: there were three false alarms, ruled out with other sides |
| 24 | Can each sign stand for a syllable? | **No** in the languages where the method can detect it |
| 25 | What do the dots depend on? | **On the shape of the sign**; they are not random |
| 26 | Is the text the same on every side? | **No**: it changes more than a single running text |
| 27 | Does a different key for each side fit? | **No**: there were three false alarms in Arabic, ruled out with more controls |
| 28 | Is what has just been written copied? | **Not clear**: the previous line is not copied |
| 29 | Can a made-up recipe imitate everything at once? | **Almost**, and better than the real texts tried; it does not prove the book is made up |
| 30 | How many letters would there be if the dots tell signs apart? | **About 47, not 79**: they do so in only one of nine shapes |
| 31 | Does a clearer protocol reduce the errors? | **No**: it fixes some confusions and creates others |
| 32 | Are there real texts as repetitive and changeable as the book? | **Not among those tried**; repeated phrases bring them closer, but less than the recipe |
| 33 | Are the repetitions exact, or is one sign changed? | **Mostly exact**: the differences are reading errors |
| 34 | What happens at the edges of the line? | **The right one is somewhat different**; it may be lack of room |
| 35 | Do alternate lines resemble each other more? | **No**: nearby lines do, and the direction does not change |
| 36 | Does the corrected protocol reduce the errors? | **Yes, a little**: from 7.2 to 5.7% |
| 37 | Does a recipe that repeats without changes imitate the book better? | **Yes**: it is the first model among whose texts the book does not stand out |
| 38 | Are 3b and 8a still different when read again? | **3b yes; 8a no** |
| 39 | Do the repeated pieces behave like words? | **Yes**, short and between different neighbours; real or made up |
| 40 | Is the right edge just lack of room? | **Not only**: the foot is also missing where it would fit |
| 41 | How far back does the writer's memory reach? | **Far**: almost a whole side |
| 42 | Does the P tail serve to link with the sign on its right? | **No**: it is part of the sign that carries it |
| 43 | Is the recipe right on measures that were not used to write it? | **Yes, but it settles nothing**: so are real texts with repeated phrases |
| 44 | Does each side have its own vocabulary, or does it change little by little? | **It seems to change little by little** |
| 45 | Can the words be separated? | **No**, but the lines end where the method would cut |
| 46 | What makes 3b different? | **The proportion of each sign**; nothing else can be seen |
| 47 | Was it written from right to left? | **Unknown**: the lines end at the end of a word, which hides it |
| 48 | Does the text support either of the two orders of the sheets? | **Yes, both equally**: consecutive sheets share more |
| 49 | Do the repeated pieces cross from one line to the next? | **No**, not clearly, in either direction |
| 50 | Are there signs that begin or end words? | **Yes, at the right edge** |
| 51 | Are there pieces common to all sides and others found on only a few? | **It does not decide**: it changes when 3b is removed |
| 52 | Do seven other sides confirm the hint of right to left? | **No**: the difference is a third of the size and not clear |
| 53 | Is the beginning or the end of words marked more? | **It depends on the language**: it does not tell where the lines end |
| 54 | Does the recipe imitate the lines as well? | **Yes, and so do the real texts**, once the illegible signs are removed |
| 55 | Can the words be separated better using what is known about the lines? | **No** |
| 56 | In what order are the two sides of each sheet? | **Unknown**: the two orders are tied |
| 57 | Do the earlier tests change without the illegible signs? | **Not their conclusions**; four tests had very close predictions |
| 58 | Are the edges of the lines read worse? | **Yes, especially the right one**: this casts doubt on test 50 |
| 59 | Do the repetitions go beyond the pairs of each side? | **Yes, very clearly** |
| 60 | Do the lines tell apart the recipe and real texts, both fitted to the book? | **They lean towards the recipe**, without deciding |
| 61 | Were the signs squeezed to avoid splitting words? | **No sign of it**, and less room is left over than expected |
| 62 | What share of the lines splits a word? | **Unclear**: the cuts say 17% and the room left over, 66% |
| 63 | Were words that fitted chosen at the end of the line? | **It is what fits best**, but it is not certain |
| 64 | Is the right edge still marked when reread? | **Yes**, also blind |
| 65 | Do the repeated pieces fall at the same place in the line? | **No**: it does not look like a litany |
| 66 | Do the results depend on having combined two readings? | **No** |
| 67 | How long would the words be? | **Short**: three or four signs, if there are any |
| 68 | Does the vocabulary run out? | **No**, and it does not decide between recipe and real text |
| 69 | Is there order beyond the word? | **Not clearly**; no repeated phrases either |
| 70 | Do the results hold if the signs that get confused are merged? | **Yes**, as long as the tail is taken into account |
| 71 | What does everything together say, recipe or real text? | **It does not decide**: the book falls between the two |
| 72 | What brings the book close to the recipe, its words or its way of repeating them? | **Not known**: it fits in all four mixtures |
| 73 | How many errors remain where the two readings agree? | **Around 7%** in the middle of the line; more at the edges |
| 74 | What does the tail carry: part of the words or an ornament? | **Part of the pieces that are repeated** |
| 75 | Which sheet was engraved first? | **Cannot be known** with these measures |
| 76 | Is it the same hand on all the sheets? | **Something changes** between sheets 5 and 6; it does not prove two hands |
| 77 | Does the text change suddenly around the middle of the book? | **No** sudden change is seen |
| 78 | Does the drawing of the signs change between sheets? | **Yes**, but without a clean break in the middle |
| 79 | Does the tail tell words apart? | **Yes**: with and without it they are like two different signs |
| 80 | Does a real text that repeats itself a lot and close by, like a prayer, fit better? | **No** |
| 81 | Do the results hold with the errors that remain? | **Yes** for the repeated pieces; somewhat less for the tail |
| 82 | What changes from one sheet to another, the signs or the words? | **The words too**, not only the signs |
| 83 | How many different signs are there really? | **About 38**; at least 29 certain |
| 84 | Why does the tail say so much about the second sign to the right? | **Not known**; it does not tell the direction of writing |
| 85 | Do real texts come closer to the book when some words are split? | **Hardly** |
| 86 | How much of the change in the drawing comes from the light in the photograph? | **Part of it**, but not all |
| 87 | Are some signs shapes of the same letter according to its place, as in Arabic? | **No** |
| 88 | Does any simple key fit with the signs properly counted? | **No**, and in the controls every key is detected |
| 89 | Is there order between signs separated by another one? | **Yes** at two signs; beyond that, hardly any |
| 90 | Do words that fell out of use come back? | **Yes**: it was not copied only from what was recent |
| 91 | Does the drawing change from top to bottom in the same way on all the sides? | **Yes**, but it seems to come from the photograph |
| 92 | Are the signs the workshop's readable script, as it is, mirrored or upside down? | **No**, in no position |
| 93 | Does the line in book 16 that says it has 22 letters have 22 signs? | **Not known**: 24 are counted, or up to 28, in the printed figure |
| 94 | With the original photographs, are the signs in book 16 and on the seal of book 18 those of the Mute Book? | **Not shown**; the line of “22 letters” does have 22 signs |

## What comes next

A change of approach: instead of measuring the row of signs again, compare it with what the same workshop left in readable form.

1. Test 95: look for the formulas the workshop repeats in Arabic by their pattern of equal and different letters, without assuming any key.
2. Test 96: see whether the loose marks on the seal of book 18 separate words or other units.
3. Test 97: compare the signs with the scripts of the workshop's magic seals.

The design of each one is in [`informe_libro_mudo.md`](informe_libro_mudo.md) (in Spanish).

## Limits

- All the readings come from Claude models, which tend to miss the same signs (test 22). A human reading is still needed.
- Side 7b is badly worn: one sign in three is marked as doubtful.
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
| [`analisis/protocolo_transcripcion_v3.md`](analisis/protocolo_transcripcion_v3.md) | Transcription rules and the code of each shape, used from 4b onwards ([version 1](analisis/protocolo_transcripcion.md), on 3b and 8a; [version 2](analisis/protocolo_transcripcion_v2.md), on 4a and 5a) |
| [`docs/pruebas.csv`](docs/pruebas.csv) | Index of the tests: title and verdict (Spanish and English), scripts, seeds, results and the command to repeat them |
| [`resultados/`](resultados/) | Results in CSV, with their checksums in `SHA256SUMS` |
| [`datos/PROCEDENCIA.md`](datos/PROCEDENCIA.md) | Source of every external file: URL, date, licence and SHA-256 |

## How to reproduce it

You need Python 3.11 with numpy 2.4, scipy 1.17 and numba 0.65. The photographs (115.6 MB), the edition and the reference texts are not included. The first
script downloads the photographs; the comparison texts come from the addresses in
[`datos/PROCEDENCIA.md`](datos/PROCEDENCIA.md).

```bash
python3 -I analisis/descargar_laminas.py . XVII
python3 -I analisis/potencia.py .
python3 -I analisis/recortar_renglones.py .
python3 -I analisis/verificar_resultados.py . comprobar
python3 -I analisis/verificar_resultados.py . repetir 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60 61 62 63 64 65 66 67 68 69 70 71 72 73 74 75 76 77 78 79 80 81 82 83 84 85 86 87 88 89 90 91 92 93 94
```

`comprobar` checks the results against the published checksums; `repetir` runs the test again in a temporary folder and compares. The images on this page come from
`python3 -I analisis/imagenes_readme.py .`, which also needs Pillow; the boxes are placed with the positions noted in the two readings.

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
