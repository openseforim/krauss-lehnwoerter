"""The text layer of the scan's PDF, page by page, with a form feed after each page -> data/cache/scan-pages.txt (not in git). The
_djvu.txt of archive.org has no page breaks. Image N of the PDF (from 1) is file ..._{N-1:04d}.jp2 of the _jp2.zip, 0-based.

  py -3.13 scripts/scan_text.py"""
import re
import sys

import pymupdf

import common as C

sys.stdout.reconfigure(encoding="utf-8")
PDF = C.JUDAICA / "openseforim-scans" / "scans" / "krauss-lehnwoerter" / "griechischeundla01krau.pdf"
OUT = C.ROOT / "data" / "cache" / "scan-pages.txt"


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(PDF)
    pages = []
    for i, p in enumerate(doc, 1):
        pages.append(re.sub(r"[\u05d0-\u05ea\"'׳״]*[\u05d0-\u05ea]", lambda m: m.group(0)[::-1], p.get_text().replace("\f", " ")))  # Hebrew stands backwards in the layer
        if i % 200 == 0:
            print(f"{i}/{len(doc)}", flush=True)
    OUT.write_text("\f".join(pages), encoding="utf-8", newline="\n")
    print(f"{len(pages)} pages, {sum(map(len, pages)):,} characters, {sum(len(p) < 200 for p in pages)} with little or no text -> {OUT}")


if __name__ == "__main__":
    main()
