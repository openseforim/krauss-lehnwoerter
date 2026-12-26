# Brief for a translator or reviewer of Krauss, *Lehnwörter*, part II

First read `..\openseforim-kit\docs\TRANSLATION-RULES.md`: it holds here in full. This file has only what is special to this work. Look at
`data\sample\sample.json` for the form of the English (11 entries; there a note call is `{n:1}`, in a piece it is `{tn:1a}`).

## What you get and what you give back

- A piece is a list of rows; a row is one paragraph of an entry. Fill `"en"`. Never change `"de"`; a correction goes to `doubts.json`.
- **Do not write the headword** at the start of an entry: the build puts it there. Begin with `{t}` or with the grammar label.
- `{t}`: Krauss's transcription of the headword, in our letters (below). Use it where Krauss gives one at the start.
- `{r1}`, `{r2}` ...: the references with an address. Write the token only; the build writes "Mishnah Sanhedrin 10:1" and the link.
  `{r2:s}` gives only "10:4", after another reference to the same work. Every token of the German must stand in the English once.
- A reference **without** a token you write yourself, in the same form (table below).
- `[[...]]`: a note of Immanuel Löw. Keep both marks and all that is inside. `[...]`: your own word or gloss. Never mix the two.
- `{tn:1a}`: the call of a translator's note (text in `tn.json`). A doubtful reading goes to `doubts.json`. Both sparse (see "Etymologies").
- "X s. Y." entries are not in your piece: a script writes them.

## Labels and abbreviations

| German | English |
|---|---|
| m., f., pl., sing., Adj., Adv. | m., f., pl. (in a sentence "plural"), sing., adj., adv. |
| n. pr.; n. gent. | proper name; name of a people |
| Hebr., Aram.; aram. st. emph. | Hebrew, Aramaic; Aramaic emphatic state |
| Agg.; alte Agg.; ed., Ms., cod. | editions; old editions; ed., manuscript, codex |
| Ar. | the *Arukh* |
| LA., LAA. | reading, readings |
| Var., l., crmp. (crmpt.) | variant, read, corrupt |
| opp. | as opposed to |
| Vgl.; S., s. d. W.; S. auch | cf.; see, see that entry; see also |
| viell., wahrsch. | perhaps, probably |
| z. St. | on the passage |
| vu. (von unten) | from the foot: 115ᵃ₅ vu. = 115a, line 5 from the foot |
| Lw., Neubild., Umbild. | loanword, new formation, re-formation |
| § 284; Bd. I, 277 | § 284 (of the grammar, volume I); vol. I, p. 277 |
| [?], [??] by Löw | keep: [[?]], [[??]] ("improbable identification") |
| [tr.], [Transscr.] | [[transcribed]] |
| * and ? before a headword | keep; * marks a form that is inferred, not found |

Short titles: `L.` = Levy, `K.` = Kohut, `Fl.` = Fleischer, `PSm` = Payne Smith, `BB` = Bar Bahlul, `Soph.` = Sophocles, `Bxt` = Buxtorf: write
the name. `J. Löw, Aram. Pflanzenn.` (also `Pflanzennamen`, `Pfl.`) = Immanuel Löw, *Aramäische Pflanzennamen* (1881), **not** the *Flora*.
`L. Löw` is his father Leopold Löw (*Lebensalter*, *Graphische Requisiten*).

**Trap:** Itkin's data explains "Ag." always as *Agadath Bereschith*. In "Bacher, Ag. der Tann.", "Ag. d. pal. Am." it is *Die Agada der ...*.

| Reference without a token | English |
|---|---|
| jBerach 12ᵈ₇₆ | Yerushalmi Berakhot 12d, line 76 (the small lowered number is a line) |
| bS. 115ᵇ, jS., bG. (short form) | the tractate named just before; S. can be Shabbat, Sotah, Sanhedrin or Sukkah: check it |
| TKelim bm II, 5 | Tosefta Kelim Bava Metzia 2:5 |
| Gen r c. 8, 9; Cant r zu I, 6 | Genesis Rabbah 8:9; Song of Songs Rabbah on 1:6 |
| Trg, Trg j, Trg j II (+ book) | Targum on ...; Targum Pseudo-Jonathan on ...; Fragment Targum on ... |
| Pesikta; Pesikta r | Pesikta de-Rav Kahana; Pesikta Rabbati |
| Tanch B. | Tanḥuma, ed. Buber |
| Jalk | Yalkut Shimoni |
| ψ XC, 3; Midr ψ | Psalms 90:3; Midrash Psalms |

## Words in other letters

- **Hebrew and Aramaic** stay in Hebrew letters, headword and quotation. A quotation of two words or more gets its English in square
  brackets behind it; a single form or variant does not. The abbreviated headword (א׳) stays abbreviated.
- **Greek** stays in Greek letters with the accents as printed. Do not correct Krauss's accents; a clear misprint goes to `doubts.json`.
  A Greek or Latin word whose sense is not given in the entry gets a gloss the first time.
- **Latin** in italics. **Syriac and Arabic** stay; the page shows them in other letters on a tap. Persian and Armenian as printed.
- **Krauss's transcription:** k¹ = ק → q; k² = כ → k; g² = ג → g; ŝ = ס → s; š = ש → sh; β = ב → v; γ = ג → g; δ = ד → d; φ = פ → f;
  χ = ח, כ → ḥ; ʒ = צ → ts; j → y. `{t}` does this. In running text do the same by hand, in italics.
- **Final mem for samekh:** Itkin's text often has ם where the print has ס (אגוסטום, Augustus). When the transcription ends in ŝ, or the Greek
  in -ς, write ס and put the fix in `doubts.json`. In a Hebrew plural (-ים) ם is right.

## Traps found in the letter ז

- In this type a final mem has a square lower right corner and a samekh a cut (round) one; compare with a sure word on the same page. Measure the foot: ם fills
  the full width, ס about 85 %. At zoom 6-9 they can be told apart: do not fix them "by sense".
- The printed Fragment Targum is `..\corpora\sefaria\Targum\Targum Jerusalem.json`; search it before `targum-etcbc`.
- Syriac: a transcription of Greek -ον often ends in ܢ, where the digital text has ܣ, a comma or nothing. Look for a lost "[?]" at paragraph ends.
- A small black triangle inside a Syriac word is yudh; the digital text can read it as mim. For "X l. Y" with two Hebrew words, check their order on the scan (also for two quotations joined by "ib.").
- Give each new paragraph break its own "en" (the first English words of the new paragraph): the automatic place is often wrong.
- A foreign word in a quotation without a gloss: look first in Krauss's own entry for that word.
- Compare the "s." entries (headword and target) with the scan too; `check` does not show them.
- A Tosefta link can miss: Sefaria's chapters and halakhot differ from Krauss's. Check it too.
- A link that is not a reference to a text ("Amos 2:145" = Bacher II, p. 145): field `ref rN`, new `plain:2, p. 145`; the English prints these words.
- The digital text can read ז as נ or ו: check each ז on the scan.
- An "s." entry, or a Hebrew line with a colon, can be reversed in the digital text (headword and target changed places): look at the scan.
- A "see" word that leads to the wrong entry, or to none: field `to`, old = the wrong entry or the word itself, new = the right entry (`n4091`).
- Check ד and ר in every Hebrew word on the scan, like ם and ס.
- Lamentations Rabbah on disk is `Midrash Rabbah\Eikhah Rabbah.json`, Song of Songs Rabbah `Shir HaShirim Rabbah.json`.
- The last addendum of a page can hold the addenda of other entries (n3950 had 91). Cut it with paragraph breaks (each with its "en") and send each part to its
  entry, also on another page: `{"id": "n3950", "field": "addendum", "old": "n3950", "new": "n3981", "begins": "<first words of the part>"}`.
- Check the target of every shortened "s. X׳" entry (data\source, `xref`, `to`): the automatic choice is often wrong. Correct it with the field `to`.
- "PJ¹ R¹" and the like (P, J¹, R¹, A, B, C …) are Löw's signs for the witnesses of Genesis Rabbah.
- Sefaria's Tosefta Shabbat is often one chapter higher than Krauss; the files "(Lieberman)" keep his numbers.
- "in reductione" after L or מ׳: the letter, not Levy.
- A wrong verse or chapter in the print: correct the address in source-fixes and write the print's number first, `Psalms 77:8 [{r12:s}]`.
- `data\pieces\no-such-place.tsv` lists 102 links to a chapter or verse that does not exist in the text on disk (id, reference, printed, address). When an
  entry of your piece is in it, find the right place, or make the link `plain:` when it is no reference to a text ("Amos 1:75" = Bacher I, p. 75).
- A strange word in Midrash Rabbah: look first in Matnot Kehunah (on disk). A Yalkut section can belong to another book: search the quotation.
- A star before an inferred form is `\*` in the English; a bare `*` opens italics.
- Hebrew words over a line end, or separated by a comma: check their order on the scan.
- `corpus_find.py`: give a scope (`--in`, `--work`) and at most 20 lines in one `--batch`; the computer ran out of memory once.
- A Yerushalmi place that is not on its leaf: try the same line in the other columns and on the leaves beside it (18a₇₀ was 18c₇₀).
- The link of a short "see" word (מטר׳, מל׳): the script takes the first entry with these letters; check it.
- Compare a Syriac word with the dictionary column that Krauss or Löw cites. In "Ar., Agg. X" the word X is the reading of the editions only.
- Enlarge every Syriac word: the digital text reads dalath as lamadh and turns pairs of letters round.
- Enlarge the last letter of every "s." headword and target: samekh has a cut lower right corner, final mem has not.
- "TK." behind Ketubot is Tosefta Ketubot, but the link goes to Kelim.
- A Tosefta chapter that does not exist: search the whole tractate.
- When a source fix changes an address, the bare token hides the number of the print: write it by hand, `Pesachim 37b [{r3:s}]`.
- A paragraph that begins with `*` can be the footnote of an earlier entry: look at the scan and report it.
- On disk under other names: the Targum of Chronicles = `Targum\Targum of I Chronicles.json`, `… II …`; the Fragment Targum = `Targum Jerusalem.json`
  (for "Trg j I" search it too, not only Pseudo-Jonathan); Lamentations Rabbah = `Eikhah Rabbah.json`.
- A wide space inside a note of Löw can mark a new sentence.
- "Cant z" is Song of Songs Zuta, not Rabbah. In "X (Agg., Ar. Y)" X is the reading of the editions, Y that of the *Arukh*.
- Syriac: a long slanting tail at the end of a word is a joined final nun, not yudh.
- Samekh and final mem: enlarge 7 to 9 times; the lower right corner of samekh is cut, that of mem is square.
- A Tosefta token `{rN:s}` prints Krauss's number, not the corrected address: for a Tosefta reference write `{rN}` alone, or the right number by hand.
- "T" with one letter (TK., TO.) takes its tractate from the Mishnah reference before it.
- "Midr ψ LXXVII{r1}I, 11" (also LXXXVI, CXXXVI): write only `{r1}`; the build joins it to 78:11. Correct its address only if the chapter is wrong.
- In source-fixes, `target` changes the printed word too: do not use it together with `text` for the same word.
- Short forms (זוג, זווג, זיווג): compare letter by letter on the scan, also after "von" and "s."; the digital text levels them.
- Check every Yerushalmi link: most are some segments too low. **First look in `data\pieces\yerushalmi.tsv`** (grep the id of the entry):
  it has a proposed address for each reference. In a test 95 % were right ("sure" 98 %). Read the passage at the proposed address; when
  Krauss's word stands there, take it. Search with `corpus_find.py` only when it does not, or when there is no proposal. Search the whole tractate; spellings differ (לטיגני, טוטרפליות) and a word can be split by [ ]. Read every Syriac word on the scan.
- A Yerushalmi address with a line number: count the lines from a sure reference nearby, without the Mishnah text; the section in the link is often only an estimate.
- "Aboth di R.N. V. I c. 46": version 1 has 41 chapters, so a higher number is version 2.
- After "TChag" and the like, a bare tractate name (Sota, Nidda) can still be the Tosefta, though the link goes to the Mishnah.
- Paragraph breaks at the end of a page or a column can be false.
- Paragraph breaks before the small type are often missing in the digital text, and some addenda stand under the wrong entry (look at pp. 594-615).
- `<key>.source-fixes.json`: [{id, field, old, new, why}]; the fields are listed at the top of `scripts\source_fixes.py` (the target of an "s." entry is `target`).

## Etymologies

- Translate what Krauss says, with his certainty ("probably", "perhaps"). Do not improve, soften or update an etymology.
- The site does not say that the etymologies are old or out of date (owner, 26-Dec-2026). A single Greek letter ("for ζ") gets its
  transliteration in brackets from the build: write only the letter. A translator's note is allowed only when (1) the reader would misread the
  entry without it, or (2) the entry contradicts itself with no sign of it, or (3) a cited reference is wrong. No note that only says
  "today explained otherwise".
- Löw is short and sharp; keep it so: "[Nein.]" [[No.]], "[unmöglich.]" [[impossible.]], "[Falsch.]" [[Wrong.]]
- "Nachtrag:" → `**Addendum:**`.

## Wording

- A volume of a modern work: "Levy, vol. I, p. 527b", "Kohut, vol. III, p. 283a", never "Levy I, 527b".
- Witnesses in one bracket are divided by semicolons: "(*Arukh*; Kaufmann manuscript ...; editions ...)".
- "sachlich unmöglich" = impossible on factual grounds. "nach" before an authority = "according to" or "following", not "after".
- A second headword of the same entry (זוסטא, זוסטה): the build prints both, the English does not repeat it at its start.
- "j" before a verse can be the Fragment Targum: check the words in both Targums, and translate what the print says.
- Syriac: look at a final yudh against semkath on the enlarged scan, as with ס and ם.
- "Palestine" for *Palästina* and for ארץ ישראל in Krauss's prose; plain modern names of the other peoples and lands.
- The sense of a headword is plain text (wall, rampart); quotation marks only for a literal rendering ("handing over").
- Long lists of references: one English sentence for each German one, in the same order. No bullet lists.

## Rules from the last pieces (26-Dec-2026)

- Löw's notes `[[...]]` belong to the original. The pages show them in the normal text color, with only the two outer brackets in green; so a note must have both brackets in the English.
- "r c. 1, 12" with two linked numbers: write `{rN}:{rM:s}`, so that the reader sees 1:12 and not "112".
- A blemish of the scan under a Hebrew letter is not a vowel point: compare at 7x or more.
- Chronicles verses can follow the Christian count (1 Chronicles 6:55 = 6:40 in the Hebrew count): show Krauss's number, link to the Hebrew one.
- The addenda of the print run from p. 594 to p. 615.
- Before a source fix for the first or the last entry of a piece, look at the source fixes of the neighbouring piece.
- `scripts/build_site.py` has no help text: it always builds. Translators and reviewers do not run it.
- When a link holds only the verse ("c. 2, 29" with the 29 linked), write the chapter by hand: `2:{rN:s}`.
- Enlarge every final mem in a Greek or Latin word: a cut lower right corner is samekh. Blurred zayin has its head on both sides of the stem, vav only on the left. One dot under a bold resh is a flaw of the type.
- An empty `py -c`, `py -` or `python -` is forbidden also as a test; `cat` with no file hangs too.
- Compare the END of every entry with the scan: a whole note of Löw in small type can be missing in the digital text (n5593).
- `{rN:s}` prints the corrected number only for Mishnah and Bavli. For Rabbah and Tosefta it repeats the number of the print: write `{rN}` alone. To hide "(Lieberman)", write the name of the work, then `{rN:s}`.
- The headword of an addendum (pp. 594-615) can itself be the correction (another spelling): compare it with the headword of the entry.
- One wrong address that stands in several paragraphs of an entry: one source fix with `"all": true`.
- An "[i]" in a transcription is an italic tag in the digital text, and `{t}` then fails: write the transcription by hand (n5918).
- Syriac type: the small triangle of yudh is easily read as semkath, teth as gamal, he as yudh or alaph, and the head of the lamadh-alaph ligature as seyame; beth is about 1.5 times as wide as kaph. Check against the alphabetical range of the cited column.
- A Yerushalmi proposal marked "weak" can stand in a neighbouring chapter; Targum verse numbers can differ by one or more: search the tractate or the book.
- `{t}` only in an entry that HAS a transcription in the German (a word in Latin letters behind the headword). A verb such as קבל ("Verb, von ...") has none. `pieces.py check` now reports it.
- Septuagint, Aquila and Symmachus references follow the Greek count of chapters and verses: give the Hebrew verse in brackets.
- Links to Rabbah, Midrash Psalms and Tosefta go to the chapter only: a wrong section number there needs no source fix.
- When the two headwords of a full entry stand in the wrong order, correct the order only in `doubts.json`, without a `heads` fix as well.
- ד/ר before another ד/ר can change places in the digital text (שרדגנין for שדרגנין).
- `ref rN` counts in each paragraph, not in the entry. When two paragraphs have the same address at the same number and only one is wrong, add `"in": "<German words of that paragraph>"`.
- In a spaced-out Hebrew quotation check ב against כ (beth has a heel at the lower right), and compare the words with the source before you write the gloss (n5871: בכרכים, not בברכים).
- "[S. 333ᵇ₂]" without a title means this book: page, column, line.
- When a transcription has [ ] after its first letter, look at what `{t}` prints. Do not write "(?)" at the start of an entry: the build prints it.
- A `to` fix is only for a word that already is a "see" word in data/source (field `xref`). A plain cross-reference in the text cannot get one.
- When Sefaria's Tosefta lacks the word, search Zuckermandel's edition, which Krauss used: `zuckermandel-tosefta-*_djvu.txt` in `D:\Claude\judaica\openseforim-scans\scans\loew-references\` (machine-read).
- An abbreviated quotation (ק׳): read the whole sentence on disk before you gloss it.
- "Tam" in a note of Löw is Rabbenu Tam.
- "TMikw VI, 659₆" in a note of Löw is a page and line of Zuckermandel; the digital text can cut it to "VI, 65".
- When a Yerushalmi name is not found, search the neighbouring words that Krauss cites: the name can stand there in another spelling.
- A form that Krauss marks as corrupt ("crmp.") can really end in final mem: do not correct it by the Greek.
- In a `paragraph` source fix, "old" and "new" have the German as corrected in doubts.json (קדריס, not קדרים).
- English (owner, 26-Dec-2026): "sc." and "scil." of the print are "i.e." in the English, and the word that follows gets its translation: *singulares* (i.e. *equites* [horsemen]).
- "[V. X]" in a note of Löw is "variant X".
- `'א` in the digital text is `א'` in the print.
- A verse number of the Septuagint can differ from the Hebrew: the link takes the Hebrew number.
- A Hebrew quotation that runs over a line end, where the next line also holds a new reference: check to which quotation the last Hebrew word of that line belongs.
- A "see" entry with two equal headwords of which only the second changes: `heads` changes the first; add a `text` fix that puts them in order (n0369).
- A Syriac word with a page number of Brockelmann: open that page. Count double yods on the scan.
- Field `to` with `"new": ""` removes the whole link; when a "see" word leads to several entries, give the right id.
- For a new paragraph break, "old" of the `paragraph` fix must hold the first words of the new paragraph.
- In a note of Löw, a Hebrew word after "Tos." and a page can be the lemma of the Tosafot: write "s.v.".
- Samekh or final mem: measure the foot of the letter. About 0.2 of its width shorter = samekh; full width = mem.
- German "also" is "thus", not "also". "Agg. X, Ar. Y": look at the scan, the digital text can exchange the two readings.
- A Tosefta number that Sefaria does not have: search the phrase in that chapter of Zuckermandel.
- The alphabetical place of a "see" headword decides between ב and כ.
- "אצט׳" is always linked to n1481 by the script: check each one. A single [..] in an addendum can be Löw's note.
- A `text` fix also moves the link of a "see" word: do not add a `to` fix with the old target.
- "cod. AE", "codd. APBR" are several manuscripts: "codices A and E", "codices A, P, B and R"; "cod. A" is "codex A". The key to the letters is on the background page (BACKGROUND.md, 5).
- A piece corrects only its own entries: a fix of a neighbouring entry goes into the report, not into the file.
- In a `to` fix, "old" is the word as in data\source, not as corrected in doubts.json; only a `target` fix of the same entry goes before it (n6190).
- Hebrew or Arabic words separated only by a comma, a dash or "=" are often in reversed order in the digital text: read them on the scan.
- Compare the order of the headwords of a "see" entry with the print; the `heads` fix takes the whole list in the right order.
- Compare dalath and resh on the scan too, not only samekh and final mem.
- Sefaria's Tosefta Avodah Zarah and Parah can also be one chapter higher than Krauss.
- A "comma" after a Syriac word that ends in waw can be its final nun.
- In the addenda compare gimel and nun at 9x: nun has a flat, full foot, gimel a split one.
- When a "see" word has homonyms, link to the entry that cites the form.
- "B. Josef" is the *Beit Yosef*.
- A "j" tractate can be a misprint: search the word in all tractates that have this leaf.
- Enlarge every קולים / קוליים: it is mostly קוליס / קולייס.
- Do not swap two linked words with a `text` fix: it breaks both links. Correct only the letters.
- Compare a Syriac gloss with the cited column: ʿe is sometimes printed as lamadh. For a missing Yalkut section read the one before it.
- The transliterations stand only in the English, never in the German original (the build does it).
- After a `target` fix the build looks the new word up again: add no `to` fix when that already gives the right entry (the `to` fix then stops the build).
- In the Syriac words of Itkin's text a comma or a missing last letter often stands for the final nun; check it in Bar Bahlul. In the Serto type a large solid triangle is shin, a small one yudh.
- To separate samekh from final mem, measure the gap between foot and stem at the lower corner: final mem has about 0.
- In Löw's notes the Syriac word stands before its Bar Bahlul / Payne Smith number; Syriac words with a comma between them run from left to right in the print. Check each word in its cited column.
- Count the vavs in plurals in ־וון. Tosefta Mikvaot 7 in Krauss can be chapter 8 on Sefaria.
- Compare the order of two-word Hebrew quotations with the scan too: the digital text reversed some.
- A "weak" Yerushalmi proposal can rest on a similar word: read the passage for Krauss's own word.
- "Lit." + "Ctbl." over a page end is *Literarisches Centralblatt*. A `heads` fix on two equal words in one `<b>` changes the second.
- When "Ar., Agg." show the same word twice, enlarge both: one differs (הגם/הגס). Check samekh and final mem also in "see" entries and "S. auch" words.
- An addendum that cites page, column and line belongs to the entry at that line. When a Syriac "comma" becomes final nun, delete the comma.
- Löw's "ar." is Arabic. A word of the Tosefta that is missing in Sefaria's text: search Zuckermandel's edition too.
- An addendum that seems to be missing can be in the piece "addenda" (pp. 594-616): search there first.
- "WBB" = "the dictionaries" (Wörterbücher).
- In a list of headwords the left word is the first. With two equal headwords `heads` changes the last one in the text, so no `text` fix is needed.
- For a blurred page use the second scan: D:\Claude\judaica\openseforim-scans\scans\krauss-lehnwoerter\krauss-2-google.pdf, PDF index = printed page + 17. The PDF of Bar Bahlul vol. 1 runs backwards (col. 493 = index 255).
- Check the Syriac vowel signs at 4x zoom: the digital text drops them.
- Two Yerushalmi references that stand a few lines apart in the same leaf must lead to the same or the next segment.
- "TK." after MKidd is Tosefta Kiddushin, not Kelim.
- "See" entries that have no `<b>` in data/source need a `text` fix beside `heads`.
- If the word is not on the cited leaf, look for the same leaf number in another tractate.
- The digital text can replace a whole Syriac word family by a synonym: compare every Syriac word with the scan.
- In references to the Fragment Targum check the chapter number too.
- In a list of variants enlarge each ם/ס separately: the print can put both forms side by side (מירם, מירס).
- In the addenda the word after "s." is often misread: when it leads to no entry, enlarge it before you search.
- `{rN:s}` for the Yalkut prints Krauss's number; for a corrected one write `{rN} [§ N]`.
- Search a word that is "not found" also with final mem and samekh exchanged, and with the chapter number 5 or 10 higher or lower.
- When an entry has a second headword with its own transcription, write both after `{t}`.
- "Midr Prov" is Midrash Mishlei, not the biblical verse.
- Check Arabic tanwin too at 4x.
- When an emendation in Syriac looks the same as the form that it corrects, measure beth against kaph (beth is about 15% wider).
- In a "paragraph" fix `old` must begin with the first word of the new paragraph; the build ignores where ⏎ stands in `new`.
- `[[` stands outside the italics: `[[*If I understand it rightly,* it speaks …]]`, never `*[[If …,* …`.
- Yalkut Isaiah links can be off by a constant (§§ 324 and 332: +6; § 316: +4): check the neighbours.
- Kaph or beth in Syriac: look for the heel at the lower right.
- When a "[" is closed by ")", find where the note of Löw really begins before you use `[[ ]]`.
