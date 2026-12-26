# Design of the reader

Preview: `data\sample\sample.html` (local). Start `py -3.13 ..\openseforim-site\tools\serve_reader.py krauss docs 8847` in this folder and open
`http://127.0.0.1:8847/krauss/sample.html`.

## Entry page

- One page = one part of a letter, at most 3,600 words = one piece for one agent: 85 pages (README, table).
- A row = one paragraph of an entry, German left, English right; on a phone the German first. No alignment by sentence: most paragraphs
  are short, and a dictionary paragraph has many full stops that end no sentence.
- An entry begins with a line above it and a large headword. Its later paragraphs (Krauss's small print, "Nachtrag") are a little smaller.
- **Löw's notes** keep his square brackets and have a color of their own, in both languages.
- **"X s. Y." entries** (3,291, more than half) are one compact line, written by script on both sides, with a link to Y.
- Under an entry, one small line: "The same word in: *Arukh* ... · Löw, *Flora* ...".
- References link to Sefaria. The English writes them out by script from Itkin's addresses (`scripts\english.py`; tested on all 12,080).

## Addresses, indexes, links

- **Anchor of an entry:** the headword in Latin letters (`#apiqurus`), with a number for a second one of the same name; `n1381` is the stable id.
- **Headword index** with a search box, by letter (`data\index-heads.json`, 7,365 forms). **Greek index** (`index-greek.json`, 3,812 words, 1,792
  of them the source word of an entry). **Latin index** (`index-latin.json`, 1,644, with some German words in it: one reading by eye).
- **Arukh** (751 entries) and **Flora** (295 entries): `data\links.json`, by the same headword; no claim that the sense is the same. Links the
  other way can come later from the same file. Löw cites his *Aramäische Pflanzennamen* (1881) here, which is not the Flora.
- **Abbreviations:** Itkin's explanations as a tooltip on the German, and one page "Abbreviations and sources". "Ag." is explained wrongly in 67 places.
- **Greek, Syriac, Arabic:** `oskit.translit` (a tap shows other letters).

## Etymologies that are out of date

One general notice at the top of each page. No mark at the single entry: Löw's notes already do this for many. Translator's notes only by the three
rules in `BRIEF.md`.

## Page numbers and scans

- Itkin has no page numbers. `scan_text.py` takes the text layer of the PDF from archive.org, `align_pages.py` places each entry (README, "Pages").
- A page mark stands where the printed page begins, also inside an entry, and opens the scan as in the other readers. Printed page = image − 412.
- **Pages 334 and 335 are missing in this scan:** second images of pp. 354 and 355 stand in their place.

## What comes from where

| Part | From |
|---|---|
| page head, columns, menu, footer, downloads, search, scans in the page, translator's notes | the kit and the site's `/assets` |
| cut, check and merge of the pieces | `oskit.pieces` (worktree `kit-pieces`); `scripts\pieces.py` is a small adapter |
| anchors, headword list with search box, entry list by letter | the shape of `arukh\scripts\build_site.py` |
| German source rows, page marks in the text | Löw's *Flora* |
| Löw's notes apart, "see" entries and references by script, Greek and Latin index, placing entries by the scan's text | new here |

**Proposal for the kit: `oskit.lexicon`,** one builder for dictionaries: the Arukh, Krauss, later Levy, and the plant names of the Flora. It holds the
entry page with anchors; the "see" line and the resolving of "see" words; the headword index with its search box; word indexes by script; and an
`entries.json` that each reader publishes (headword, anchor, page), so that a reader links to another without reading its built pages. Write it
together with this reader's build, with the Arukh as the second user and no change of the Arukh's pages. The reference tokens of `english.py` fit in
`oskit.cite`; `align_pages.py` fits any text without page numbers.
