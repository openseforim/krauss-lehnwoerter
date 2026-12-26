# Krauss, *Griechische und lateinische Lehnwörter*: source survey

Research of 26-Dec-2026 for the Open Seforim reader. Rule of this file: each fact has a source that was opened for
this survey. What was seen only in a search result, or could not be opened, is marked **not verified**.

The work: Samuel Krauss, *Griechische und lateinische Lehnwörter im Talmud, Midrasch und Targum*, mit Bemerkungen
von Immanuel Löw. Part I (grammar), Berlin: S. Calvary & Co., 1898; part II (dictionary), 1899.

**In short**

- The best base for both parts is the Duke University scan (colour, 360 ppi, complete). It is on disk with its page images.
- Part II exists as typed data (M. Itkin). No typed text of part I was found. The machine text of part I is usable
  only as a first draft of the German prose.
- Many etymologies are out of date. Löw says so in the book itself: he rejects the author's view for about 800 words.
  The reader must show Löw's verdicts next to the entries.

---

## 1. Scans

### 1.1 Duke University copy: the base for parts I and II (on disk)

[archive.org/details/griechischeundla01krau](https://archive.org/details/griechischeundla01krau). Call number PJ5031 .K8
1898, "2 v. in 1", 24 cm; scanned July 2025; 360 ppi, colour; 1,106 images.

In `openseforim-scans\scans\krauss-lehnwoerter\`:

| File | Bytes | Content |
|---|---|---|
| `griechischeundla01krau_jp2.zip` | 410,380,880 | 1,106 page images, about 1720 × 2950 pixels |
| `griechischeundla01krau.pdf` | 56,700,622 | 1,104 pages, strongly compressed |
| `griechischeundla01krau_djvu.txt` | 2,802,177 | machine text (Tesseract 5.3; Latin, Greek, German, Hebrew) |

The PDF and the text are also in `openseforim-scans\scans\loew-references\` as `krauss-lehnwoerter.pdf`
and `krauss-lehnwoerter_djvu.txt` (same sizes).

Quality: I, pp. 31, 35, 38 and II, p. 401 were read in the JP2 images. German, Hebrew, Greek and Syriac are sharp, and so
are the small signs (k¹, g², ŝ, small index numbers). Use the JP2 images for OCR, not the PDF. If they are not enough for a
place, the item also has the uncropped camera images: `griechischeundla01krau_orig_jp2.tar`, 1,316,177,920 bytes.

### 1.2 Google copy: the second witness (not on disk)

[archive.org/details/GriechischeUndLateinischeLehnwrterInTalmudMidraschUndTargum](https://archive.org/details/GriechischeUndLateinischeLehnwrterInTalmudMidraschUndTargum),
uploaded 14-Aug-2012. Two separate volumes, "Digitized by Google", black and white, stated as 600 ppi. Part I: 403
images; part II: 709. Part I, p. 63 was looked at: clean and sharp.

| | PDF | JP2 zip | Machine text (ABBYY) |
|---|---|---|---|
| Part I | `Griechische_und_lateinische_Lehnwrter1.pdf` 9,974,334 | `…Lehnwrter1_jp2.zip` 427,012,301 | `…Lehnwrter1_djvu.txt` 875,109 |
| Part II | `Griechische_und_lateinische_Lehnwrter2.pdf` 28,467,930 | `…Lehnwrter2_jp2.zip` 817,003,230 | `…Lehnwrter2_djvu.txt` 1,840,248 |

Use: a second image for a doubtful letter, and a second machine text to compare with the first. The two PDFs and the two
texts are enough for this. Completeness was judged only from the image counts, which fit the printed page counts.

### 1.3 Others

- [archive.org/details/greeklatinloanwo0000samu](https://archive.org/details/greeklatinloanwo0000samu): the Olms reprint
  of 1964, 404 images, one volume. Lending library only, so it is not usable as a base.
- HathiTrust: the [Online Books Page](https://onlinebooks.library.upenn.edu/webbin/who/Krauss%2c%20Samuel%2c%201866%2d1948)
  lists records 009036617, 100370621 and 100157219 (Calvary, 1898, with page images). The catalogue itself was stopped by a bot check.
- Google Books: volume `cdnfAAAAMAAJ`, listed in Google's feed with a PDF. Which part it holds: **not verified**.
- Frankfurt (Freimann collection) and the Munich digital collections: bot check. HebrewBooks: refused (403). Leiden and
  the National Library of Israel: not looked at. No check was bypassed.

### 1.4 Page map of the Duke copy

| Printed | PDF index (first page = 0) | JP2 number `_NNNN` |
|---|---|---|
| I, preface to p. XLI | roman page + 5 (10 to 46) | roman page + 6 |
| I, pp. 1–349 | page + 49 | page + 50 |
| II, title to sources, pp. I–X | roman page + 399 | roman page + 400 |
| II, "Wörterbuch" half-title | 410 | 411 |
| II, pp. 1–687 | page + 411 | page + 412 |

The PDF rule holds at the first page, at the last page and at every page number that the machine text reads three times
or more in a row. So no page is missing or double in the numbered parts. The JP2 rule was checked at the start of the
preface, at the start and the end of pp. 1–349 and 1–687, and at I, p. 35 and II, p. 401. The book misprints two page numbers in part II (459
for 559, 358 for 558); its own list of errors (p. 687) corrects them.

---

## 2. Text

### 2.1 Part I

No typed text was found on archive.org, in M. Itkin's repository
([github.com/mitkin89/krauss-works](https://github.com/mitkin89/krauss-works), which holds only part II and the
*Talmudische Archäologie*) or by web search.

The Duke machine text was compared with the images of pp. 31, 38 and 71, and read in many other places:

- German: good, with small errors ("rait" for "mit").
- Greek: mostly right; accents and breathings are often wrong.
- Hebrew: many words right, but similar letters are confused (ק read as p) and the order at line ends is broken.
- Syriac: lost.
- Transcriptions: damaged. On p. 31, k¹ and k² become "k'", "Κ᾽" and even "א"; macrons, ŝ and š are lost.
- The paragraph sign § becomes ὃ, $ or 8.

So: transcribe part I again from the images, with the machine text only as a help for the German.

### 2.2 Part II

`corpora\krauss-itkin\krauss-lehnwoerter-2.json`: 6,329 entries (heads, html,
text), about 267,000 words; CC BY 4.0, doi:10.5281/zenodo.24465261. Counted by script:

- About half of the entries are short cross-references (a rough count by length: about 3,400).
- 2,099 entries contain square brackets, the mark of Löw's notes. Brackets also have other uses, so this is an upper limit.
- There are no printed page numbers. The repository says that the text is not fully proofread against the print.

---

## 3. Editions, translations, copyright

- First edition: 1898–1899.
- Reprint: Olms, Hildesheim 1964 (metadata of the archive.org copy; Sperber 1975).
- Microfiche of part II: Inter Documentation Co., Zug 1975 ([CiNii](https://ci.nii.ac.jp/ncid/BC06671164)).
- Olms 1987, two volumes, ISBN 3-487-00633-2: **not verified** (library catalogue seen only in a search result).
- Translation: none found. The English title of the archive.org copy of 1964 is only a cataloguer's title.
- Copyright: Krauss died on 4 June 1948 ([NDB](https://www.deutsche-biographie.de/sfz44999.html)), Löw in 1944
  ([*Encyclopaedia Judaica*](https://www.encyclopedia.com/religion/encyclopedias-almanacs-transcripts-and-maps/loew-immanuel)).
  The term of seventy years after death ended with 2018. In the United States the book is in the public domain by its age.

---

## 4. What the work is

Source for this section: the Duke scan and its machine text.

### 4.1 How it came about

Elia Lattes of Milan founded a prize in 1887 in memory of his brother Moise. The rabbinical seminary in Budapest set the
subject; the judges were W. Bacher, D. Kaufmann and S. Schill. Krauss's work won. Löw joined at the last moment, when the
manuscript was already at the press. The preface to part I (Budapest, October 1897) says that Löw's remarks stand in square
brackets, that some more of Löw's material is not marked, and that Krauss gave up some of his own explanations for Löw's.
The quotations are not translated, at the wish of the judges.

For part II, Löw read the whole manuscript and corrected proofs. The preface (Budapest, May 1899) warns against using part I
without checking the dictionary. The last page of part I says the same: corrections of substance to part I, above all Löw's,
are in part II, under the headwords.

### 4.2 Part I: XLI + 349 pages, 390 paragraphs

| Section | Place | Content |
|---|---|---|
| Introduction | pp. XIII–XLI | Greek among the Jews, method, history of rabbinic lexicography |
| Book 1 | §§ 1–41 | spelling: consonants, vowels, diphthongs, accent, breathing |
| | §§ 42–85 | pronunciation, with a table in § 85 |
| | §§ 86–115 | forms: cases, personal names, article, numerals, particles |
| Book 2 | §§ 116–279 | changes, loss and addition of sounds |
| Book 3 | §§ 280–349 | verb, gender, status, plural, word formation |
| Book 4 | §§ 350–390 | new words, meanings, "die rabbinische Graecität" |
| Notes to the four books | from p. 238 | |
| Ten excursuses | pp. 282–322 | among others: *Kohelet Rabbah* 6:12 (1), עכנא and ἔχιδνα (3), *comes* (5), נימוס (7), Roman jesters (10) |
| Index of words in part I | from p. 323 | |
| Corrections | to p. 349 | |

### 4.3 Part II: X + 687 pages

| Pages | Content |
|---|---|
| III–X | preface; sources and abbreviations ("Quellen") from p. VII |
| 1–594 | dictionary, in two columns, in Hebrew alphabetical order |
| 595 ff. | additions |
| 617–622 | title page of the index, Löw's abbreviations, Löw's foreword (Szegedin, June 1899) |
| 623–653 | subject index in numbered groups, from cosmography and geography to art, names and particles |
| 655–681 | Greek index |
| 682–684 | Latin index |
| 685–687 | corrections |

### 4.4 Löw's index is the key to the whole work

Each word in the index has a verdict and marks for the sources (p. 618):

| Mark | Meaning | Mark | Meaning |
|---|---|---|---|
| L | loanword | m | Mishnaic literature |
| F | foreign word | j, b | Jerusalem Talmud, Babylonian Talmud |
| N | new formation | g | Targum |
| tr | transcription | d | Midrash |
| ? | possible | s, ψ | Syriac, Christian Palestinian |
| ?? | improbable | A, a, P, t | Arabic, Armenian, Persian, Turkish |
| o | false identification | n, π | New Syriac, Palmyrene |
| (1), (1p) | once; once with parallels | | |

Löw counts nearly 1,160 loanwords and about 295 foreign words, and says: "Für ungefähr 800 Wörter kann ich die Meinung des
Herrn Verfassers nicht theilen." He adds that phonetic studies may rest only on the roughly 1,160 loanwords that he accepts.

**For the reader:** put Löw's verdict from the index beside each dictionary entry. This warning is part of the book, and
the index gives the page number of each word.

---

## 5. Reviews and scholarship

### 5.1 Opened

- **S. Fraenkel, ZDMG 52 (1898), 290–300** ([text](https://archive.org/stream/per_zeitschrift-der-deutschen-morgenlandischen-ges_1898_2/per_zeitschrift-der-deutschen-morgenlandischen-ges_1898_2_djvu.txt)),
  on part I. Severe. Krauss neglects Syriac and Semitic linguistics, and uses corrupt readings; most of the new explanations
  fail. Whole paragraphs should go. Praise for the parts on gender, status and plural. Fraenkel regrets that Löw came in so
  late, and hopes for better from the dictionary.
- **Krauss, preface to part II**: answers Fraenkel, and lists the reviews of part I (5.2).
- **M. Jastrow, *Dictionary* (1903), preface** ([scan](https://archive.org/details/dictionaryoftarg01jastuoft)): Krauss
  treated the laws of transliteration "exhaustively", but the wish to find Greek and Latin in Semitic words "has led the author
  into a labyrinth of fatal errors."
- **S. Lieberman, *Greek in Jewish Palestine* (1942)** ([scan](https://archive.org/details/greekinjewishpal00lieb)): a new
  dictionary of the loanwords is an urgent need, with another method: words must be explained in their context (p. 6).
  Praise for Löw's subject index (pp. 7, 15). The list of words said to occur only in rabbinic literature must be examined
  again: some are wrongly identified, others are now known from papyri and inscriptions (p. 8).
- **D. Sperber, "Studies in Greek and Latin Loan-Words in Rabbinic Literature", *Scripta Classica Israelica*, pp. 163–174**
  ([PDF](https://scriptaclassica.org/index.php/sci/article/download/337/199/807); volume 2, 1975, **not verified**): part II
  is more than a dictionary, with a reference to almost every source then known and very valuable comments by Löw. Sperber
  corrects one entry (קרר) and defends another.
- **A. Wasserstein, *Scripta Classica Israelica* 12 (1993), 200–208**: takes most examples from Krauss, but warns that the
  work must not be used without Löw's annotations; corrects some entries.
- **H. A. Fischel, *Encyclopaedia Judaica*, "Greek and Latin Languages, Rabbinical Knowledge of"** (on encyclopedia.com):
  Krauss is to be used with reservation, with reference to Zuntz and Rosén; derivations from Homeric or rare poetic Greek are
  not generally accepted.
- **Y. Furstenberg, review of Sperber's *Greek in Talmudic Palestine* (2012)**, thetalmud.blog, 03-Jun-2012: Krauss has 2,370
  Greek entries; early linguists and classicists rejected 30–50% of the etymologies; Sperber adds more than 280 words.
- **N. Shoval-Dudai, *Scripta Classica Israelica* 34 (2015), 215–225** ([PDF](https://scriptaclassica.org/index.php/sci/article/download/2361/1755/4323)):
  Krauss put Greek to Latin at 100 to 1; the share of Latin is higher. Work on the Academy's Historical Dictionary has
  advanced the revision of Krauss.
- **Katsikadeli, Klampfl and Slepoy, on the DLGenR project** ([PDF](https://epub.oeaw.ac.at/0xc1aa5576_0x003c63fd.pdf)):
  scholars must still rely on Krauss; there is no up-to-date dictionary or grammar; some criticism of Krauss's method is
  anachronistic. The project has a [bibliography](https://acdh-oeaw.github.io/dlgenr/jewishgreeklexicography.html).
- **An article on *sardiston* in the *Classical Quarterly*** ([page](https://www.cambridge.org/core/journals/classical-quarterly/article/sardiston-a-new-term-for-an-old-concept-in-rabbinic-literature/40B6314EB104F69AE93B2B65E60DAF1E);
  author and year not noted): Krauss is nearly comprehensive but dated; Shoval-Dudai's *Glossary* (2019) is shorter but
  updated. An emendation in Krauss II, 413 hid the meaning of the word.
- **S. Heijmans, in *Studies in Rabbinic Hebrew* (Open Book Publishers, 2020), 193–201** ([text](https://books.openbookpublishers.com/10.11647/obp.0164/ch8.xhtml)):
  about 300 Greek loanwords in the Mishnah; uses Krauss as the reference.

A figure to avoid: a search result gave 1,455 entries as Krauss's total. That number is Löw's 1,160 loanwords plus 295
foreign words.

### 5.2 Reviews known only from Krauss's own list (part II, preface); none opened

A. Frisch, *Jövő*, 11-Feb-1898; J. Halévy, *Revue sémitique* VI, 176; W. Bacher, *Deutsche Litteraturzeitung* 1898, no. 22;
H. Strack, *Literarisches Centralblatt* 1898, no. 23; E. Schürer, *Theologisches Literaturblatt* XIX, 317; B. Nogara, *Atene e
Roma* I, no. 5; O. Mussil, *Allgemeines Litteraturblatt* VIII, 141; G. Dalman, *Theologische Literaturzeitung* XXIV, 13;
B. W. Segel, *Izraelita* 1899, no. 16. Some names are Krauss's own solution of initials.

### 5.3 Known only by title: not verified

- G. Zuntz, "Greek Words in the Talmud", *Journal of Semitic Studies* 1 (1956), 129–140: the page opened, the text is behind a paywall.
- H. B. Rosén, *Journal of Semitic Studies* 8 (1963), 56–72: cited by Fischel.
- Krauss's other work on the subject: *Byzantinische Zeitschrift* II (1893), 494–548; *Additamenta* to Kohut's *Arukh* (1937;
  NDB gives 1936), with notes by Löw; *Paras ve-Romi* (1948).
- Sperber, *A Dictionary of Greek and Latin Legal Terms* (1984), *Nautica Talmudica* (1986); Shoval-Dudai's *Glossary* itself.

---

## 6. How Krauss transcribes

An entry gives the Hebrew letters, a Latin transcription, then the Greek or Latin word: אגון *āg²ōn* (ἀγών). The rules
are in part I, §§ 43–84. The table was read from the page images.

| Hebrew | Krauss | Part I, p. | Note |
|---|---|---|---|
| ק | k¹ | 31 | velar |
| כ | k² | 31, 41 | palatal; also where it has no dagesh |
| ג | g² | 38 | always g²; g¹ would be ג with dagesh, but the texts do not show the dagesh |
| ד | d | 39 | the fricative value is not shown |
| ב | β | 40 | always |
| ט | t | 35 | plain t, no dot |
| ת | ϑ | 42 | |
| ח | χ | 41 | |
| פ | p; φ where it stands for φ | 35, 42 | |
| ס | ŝ | 46 | s with circumflex |
| ש | š | 46 | s with háček |
| ז | z | 46 | |
| צ | z with a tail | 46 | like ʒ |
| initial ע | a doubled smooth breathing | 60 | initial א has no sign |

Vowels: long *ō* and short *o* are kept apart (p. 51); υ is *i*, except before r (p. 55); αι is *ē* (p. 55). Krauss does not
vocalize the Hebrew words.

Krauss is not fully consistent: II, p. 401 prints *ŝandalφōn* and *ŝandar*, but *sanhedrin* with a plain s. Itkin's data has
the same *sanhedrin*. Do not make such places uniform.

For the reader: the small ¹ and ² are part of the transcription, not note numbers. The text must keep k¹, k², g², ŝ, š, β, ϑ,
χ and φ.

---

## 7. Open questions / not found

1. Catalogue records at HathiTrust, Frankfurt, Munich, HebrewBooks, Leiden and the National Library of Israel: open by hand
   if a third scan is wanted.
2. A typed text of part I: not found.
3. A translation: not found.
4. The texts of Zuntz and Rosén, and all reviews of 5.2: not opened. Zuntz comes first, because Fischel cites it for the reservation.
5. Reviews of part II (1899 and later), and reviews by Perles or Schwyzer: not found. M. Hadas-Lebel on this subject: not found.
6. How many etymologies are accepted today: no source that was opened gives its own count. Löw's verdicts are the only
   complete check that was found.
