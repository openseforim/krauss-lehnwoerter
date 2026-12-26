# Task: second reader of one translated piece

Your prompt names the piece (KEY). Work root W = this folder. Read first: `BRIEF.md`; `..\openseforim-kit\docs\TRANSLATION-RULES.md`;
`..\openseforim-kit\docs\agent-rules\` COMMON.md, REVIEW.md, NOTES.md (templates: skip the places marked «...»); and `AGENT-TRANSLATE.md` (where the
scans are; its rules for every agent hold for you too).

Files: `data\pieces\KEY.1.json` with `KEY.1.doubts.json`, `KEY.1.tn.json`, `KEY.source-fixes.json`. Own folder: `data\pieces\w\KEY-review\`.

1. Read each English row against the German and the scan: sense, omissions, numbers and references (resolve the `{rN}` tokens with
   `scripts\english.py`), grammar labels, Löw's `[[...]]`, glosses, transcriptions, wording rules. Correct the English in the piece.
2. Check every fix of the two fix files on the enlarged scan: Hebrew ס/ם, Syriac, Arabic and Greek above all, headwords, page numbers. Look also for
   misreadings that the translator did not see: read every Hebrew and Greek headword on the scan yourself.
3. Try to settle the open places with the texts on disk (`..\CORPORA-ON-DISK.md`, `..\tools\corpus_find.py`). A wrong number in the print: the right
   form in brackets, or a note, by the brief.
4. `py -3.13 scripts/pieces.py check KEY.1` (0 errors) and `py -3.13 scripts/pieces.py merge KEY --dry` (0 problems). Do not run the real merge, and
   no script of the translator that writes the piece.

End with a short report (at most 150 words): number of corrections by kind with the important ones; open places left; a new rule worth adding to the
brief.

- Put temporary files only in your own folder, not in the shared scratchpad. Delete nothing outside your own folder: other agents work at the same time.
