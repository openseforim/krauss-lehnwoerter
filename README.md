# Krauss, *Griechische und lateinische Lehnwörter im Talmud, Midrasch und Targum*

German text and English translation of part II, the dictionary (Berlin, 1899), with the notes of Immanuel Löw. For
[Open Seforim](https://openseforim.org). Status, 26-Dec-2026: complete, the 22 letters and the addenda.

## Source

- Text: Igor Mendel Itkin (ed.), *Samuel Krauss – digital edition*, version 1.3.0 (2026), [DOI 10.5281/zenodo.24724901](https://doi.org/10.5281/zenodo.24724901),
  CC BY 4.0, commit dc41ed5, taken 25-Dec-2026; not proofread.
- Scan: [archive.org, griechischeundla01krau](https://archive.org/details/griechischeundla01krau): both parts in one item; the dictionary is images
  413 to 1027.
- The corrections of the book's own list of errata (pp. 685–687) are in the text.

## Files and commands (Python 3.13, in this order)

| Script | Makes |
|---|---|
| `scripts\extract.py` | `data\source\*.json` from Itkin's file; `data\irregular.json` and `data\samekh-mem.json` (places to check). Corrections: `data\fixes.json` |
| `scripts\scan_text.py`, `scripts\align_pages.py` | `data\pages.json` (page starts), `data\entry-pages.json` (page and image of each entry, how sure). Facts of the scan: `data\scan.json` |
| `scripts\links.py`, `scripts\word_index.py` | links to the Arukh and Flora readers (not shown on the pages since 26-Dec-2026); indexes of headwords, Greek and Latin words |
| `scripts\plan.py` | `data\plan.json` and the table below |
| `scripts\english.py` | references and transcriptions of the English; a test over the whole work |
| `scripts\pieces.py` | the pieces for the agents (needs `oskit.pieces`) |
| `scripts\build_sample.py` | `data\sample\sample.html` |
| `scripts\source_fixes.py` | `data\source-fixes.json`: corrections of Itkin's data (headwords, pages, breaks, links), read by the build |
| `scripts\build_site.py` | the reader in `docs\`, from `data\entries\` (see "Build and publish") |
| `tests\test_align.py`, `tests\test_build.py` | tests of the page alignment and of the build |

The rules are in `BRIEF.md`, the plan of the site in `DESIGN.md`.

## Build and publish

```
py -3.13 scripts\pieces.py merge zayin-01 zayin-02       # finished pieces -> data\entries\<key>\de.json, en.json
py -3.13 scripts\source_fixes.py zayin-01 zayin-02       # data\pieces\<key>.source-fixes.json -> data\source-fixes.json (in git)
py -3.13 tests\test_build.py
py -3.13 scripts\build_site.py                           # every page that has data\entries\<key>\
py -3.13 -m oskit.check krauss-lehnwoerter docs --strict all
```

A push to `main` builds and publishes the reader (`.github\workflows\build.yml`); the built pages are not in git, the page images are.
Page images of a new letter (offset 413, because the images in the zip begin with number 0000), then a line for them in `.gitignore`:

```
py -3.13 -m oskit.scans <scans>\griechischeundla01krau_jp2.zip docs\scans --pages 239-249 --offset 413 --name "p{page:03}.jpg"
```

## Pages

5,268 entries are recognised on their printed page by their own words, 874 by the entries before and after them; 217 stand at the edge of a page
(that page or the one beside it); 19 belong to pp. 334–335, which are missing in this scan (the Google copy on archive.org has them). Checked by eye on 26-Dec-2026: the page
numbers of all images, and 34 entries over the whole alphabet (6 of them "at the edge"): all right. Misprint: p. 559 has the number 459.

## Parts

<!-- plan: made by scripts/plan.py -->
| Letter | Pages | Pieces | Entries | "See" (by script) | Words | Print, pp. | From – to |
|---|---|---|---|---|---|---|---|
| א Alef | 17 | 17 | 700 | 1,003 | 53,035 | 1–136 | אאפיקון – אתריסת |
| ב Bet | 4 | 4 | 158 | 181 | 12,609 | 136–166 | באגון – בשיליאויש |
| ג Gimel | 3 | 3 | 98 | 134 | 7,529 | 166–186 | גאוסטיינא – גתיים |
| ד Dalet | 4 | 4 | 154 | 173 | 13,615 | 186–218 | דאומטיקום – דרריא |
| ה He | 2 | 2 | 71 | 94 | 7,028 | 218–235 | האסטו – התליטים |
| ו Vav | 1 | 1 | 21 | 17 | 1,822 | 235–239 | וארדוניא – ותם |
| ז Zayin | 2 | 2 | 42 | 43 | 3,966 | 239–249 | זאטוט – זריון |
| ח Ḥet | 1 | 1 | 28 | 37 | 1,774 | 249–253 | חאסטו – חרסות |
| ט Tet | 4 | 4 | 142 | 168 | 10,568 | 253–279 | טאטריות – טרשי |
| י Yod | 1 | 1 | 20 | 15 | 756 | 279–281 | יאסין – ירסא |
| כ Kaf | 3 | 3 | 105 | 121 | 8,067 | 281–301 | כאלירקין – כתילקין |
| ל Lamed | 3 | 3 | 88 | 113 | 7,768 | 301–319 | לאוטומיא – לקרה |
| מ Mem | 6 | 6 | 166 | 174 | 15,626 | 319–354 | מאגניות – מתיסטים |
| נ Nun | 2 | 2 | 66 | 71 | 5,939 | 354–368 | נאטאי – נשתיק |
| ס Samekh | 6 | 6 | 211 | 209 | 18,506 | 368–414 | סאפון – סתידראות |
| ע Ayin | 1 | 1 | 38 | 29 | 1,841 | 414–419 | עבוסטי – ערצוביא |
| פ Pe | 10 | 10 | 383 | 329 | 31,053 | 419–497 | פאבי – פתרנין |
| צ Tsade | 1 | 1 | 7 | 8 | 377 | 497–498 | צוצרה – צתרה |
| ק Qof | 9 | 9 | 384 | 276 | 29,629 | 498–573 | קאטאבה – קתרום |
| ר Resh | 1 | 1 | 26 | 24 | 2,360 | 573–579 | ראומטיקום – רתיכי |
| ש Shin | 1 | 1 | 32 | 24 | 1,687 | 579–583 | שבז – שתותיה |
| ת Tav | 2 | 2 | 55 | 48 | 4,344 | 583–594 | תאוטני – תרקיא |
| Addenda after ת | 1 | 1 | 92 | 0 | 1,622 | 594–615 | אבדיקוס – קלמוזמסיא |
| **All** | **85** | **85** | **3,087** | **3,291** | **241,521** | 1–615 | |
<!-- end of plan -->

One page is one piece; the short pieces are put together, so that 81 agents translate the whole. "Print": the pages where the first and
the last entry begin.

## Licence

Code: MIT (`LICENSE`). English translation and data: CC BY-SA 4.0 (`LICENSE-TEXT`). German text: CC BY 4.0, Igor Mendel Itkin.

## Löw's verdicts

`data/loew-index/PAGE.tsv` is Löw's word index (printed pp. 655-684), read from the scan. `scripts/loew_index.py` ties its lines to the
entries (`data/loew-verdicts.json`); run it again after a change of the tables. `scripts/verdicts.py` makes the labels.
