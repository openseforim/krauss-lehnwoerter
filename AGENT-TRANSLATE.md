# Task: scan check and translation of one piece

Your prompt names the piece (KEY, for example tet-01). Work root W = this folder. One agent, one piece; other agents do other pieces.

Read first, whole: `BRIEF.md`; `..\openseforim-kit\docs\TRANSLATION-RULES.md`; `..\openseforim-kit\docs\agent-rules\` COMMON.md, TRANSLATE.md,
SCAN-CHECK.md, NOTES.md (templates: skip the places marked «...»); and one finished page as the model for the English:
`data\entries\zayin-02\en.json` with its `de.json`.

- Piece: `data\pieces\KEY.1.json`. Pages of its entries: `data\entry-pages.json`.
- Scans: `D:\Claude\judaica\krauss-img\pNNN.jpg` (NNN = printed page; pp. 334-335 come from the Google copy). Enlarge:
  `py -3.13 -I -m oskit.pagework view <own folder> <image> --y 40-46 --zoom 3`, or a Pillow script. Addenda of the print: pp. 594-615.
- Own work folder: `data\pieces\w\KEY\`. Keep it small: delete your crops at the end.

1. Compare every line of "de" with the scan: each headword (final mem / samekh above all; suspects in `data\samekh-mem.json`), each Hebrew, Syriac,
   Arabic and Greek word, the numbers, the brackets of Löw's notes, the paragraph breaks. The digital text is not proofread. Compare the page number of
   each entry, and the headwords of the "s." entries on these pages (`data\source\<letter>.json`, kind xref; `data\irregular.json`).
2. Fill "en" of every row by the brief. Where the sense of a quotation depends on its source, look it up in `..\corpora\sefaria`:
   `py -3.13 -I ..\tools\corpus_find.py "<words>"`. For many references use its `--batch`.
3. Write beside the piece: the piece with "en"; `KEY.1.doubts.json` (each correction of the German as a fix seen on the scan, and the open places);
   `KEY.1.tn.json` (few notes); `KEY.source-fixes.json` (headwords, "s." entries, page numbers, link addresses; fields: top of `scripts\source_fixes.py`).
4. Read your English once more against the German, row by row. Then `py -3.13 scripts/pieces.py check KEY.1` until it has 0 errors. (Its warnings on
   rows that begin with `{t}` or hold `{rN}` are harmless.) If a tool is wrong, report it; do not change it.

Rules for every agent: Python only from a script file (`py -3.13 -I file </dev/null` with `timeout`; the scripts of this repo without `-I`); never
`py -`, an empty `-c`, a heredoc into python, or `--version`. No curl, no network, no git, no merge, no build. Touch only the files of your piece;
delete only your own files. If a tool call is denied, do not do the same thing another way: leave it, go on, and report it. Leave no process running.

End with a short report (at most 200 words): number of corrections of the German and the important ones; notes; open places; a new rule worth adding
to the brief.

- Put temporary files only in your own folder, not in the shared scratchpad. Delete nothing outside your own folder: other agents work at the same time.
