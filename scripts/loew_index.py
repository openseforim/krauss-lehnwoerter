"""Löw's verdicts: ties the lines of his word index (printed pp. 655-684, read from the scan into data/loew-index/PAGE.tsv) to the
entries of the dictionary. Writes data/loew-verdicts.json: entry -> [{word, pages, verdict, sources}], and prints the lines without an entry.

  py -3.13 scripts/loew_index.py [--list]

A line names a Greek or Latin word and the printed pages. An entry gets the line when it stands on one of these pages and has the word:
first the entries whose own source word it is (all of them, unless Löw has two lines with different verdicts for this word and page), then
the entries that only mention it, only when one entry on the page fits. "own" says which. Two lines for one word and page: the entry that
has the word as its source gets both. A line that fits no entry, or more than one, stays without an entry: no guess."""
import collections
import difflib
import json
import re
import sys

import common as C
from word_index import gkey, main_greek

DIR = C.ROOT / "data" / "loew-index"
OUT = C.ROOT / "data" / "loew-verdicts.json"
LAST = 593                                                      # the last page of the dictionary; then the addenda


def key(w: str) -> str:
    w = gkey(w) if re.search(r"[\u0370-\u03ff\u1f00-\u1fff]", w) else w.lower()
    return re.sub(r"[^\w]", "", w)


def lines() -> list[dict]:
    out = []
    for f in sorted(DIR.glob("*.tsv")):
        for n, l in enumerate(f.read_text("utf-8-sig").splitlines(), 1):
            if not l.strip():
                continue
            c = (l.split("\t") + [""] * 5)[:5]
            out.append({"at": f"{f.stem}:{n}", "word": c[0].strip(), "pages": c[1].strip(), "verdict": c[2].strip(), "sources": c[3].strip(),
                        "remark": c[4].strip()})
    return out


def pages(t: str) -> list[int]:
    out = []
    for m in re.finditer(r"(\d+)\s*(ff?\.)?", t):
        out += [int(m[1])] + ([int(m[1]) + 1] if m[2] else [])
    return out


def main() -> None:
    recs = C.load_all()
    text = {r["id"]: C.plain(" ".join(p["text"] for p in r["paras"])) for r in recs}
    words = {i: {key(w) for w in re.findall(r"[^\s,;:()\[\].=„“”/]+", t)} for i, t in text.items()}
    first = {r["id"]: [key(w) for w in main_greek(r)] for r in recs}
    on = collections.defaultdict(list)
    for r, nxt in zip(recs, recs[1:] + [None]):
        end = int(nxt["page"]) if nxt and nxt["page"] and int(nxt["page"]) >= int(r["page"]) else int(r["page"])
        for p in range(int(r["page"]), min(end, int(r["page"]) + 4) + 1):
            on[p].append(r)
    got, left, how = collections.defaultdict(list), [], collections.Counter()
    all_lines = lines()
    verdicts = collections.defaultdict(set)
    for l in all_lines:
        for p in pages(l["pages"]):
            verdicts[key(l["word"]), p].add(l["verdict"])
    for l in all_lines:
        if not l["pages"] or l["pages"].startswith("Band"):
            how["see"] += 1
            continue
        ks = [key(w) for w in re.split(r"\s+", re.sub(r"[*()\[\]?]", "", l["word"])) if len(key(w)) > 1] or [key(l["word"])]
        found = []
        for p in pages(l["pages"]):
            cand = [r for r in on[p] if r["kind"] != "xref"]
            steps = (("source word", lambda r: r["kind"] == "entry" and ks[0] in first[r["id"]]),
                     ("mentioned", lambda r: all(k in words[r["id"]] for k in ks)),
                     ("nearly the source word", lambda r: r["kind"] == "entry" and difflib.get_close_matches(ks[0], first[r["id"]], 1, .8)),
                     ("nearly", lambda r: difflib.get_close_matches(ks[0], words[r["id"]], 1, .85)))
            for name, fits in steps:
                hits = [r for r in cand if fits(r)]
                if len(hits) > 1 and len(verdicts[key(l["word"]), p]) > 1:          # Βουλή the place, βουλή the council
                    same = [r for r in hits if any(key(w) == ks[0] and w[0].isupper() == l["word"].strip("*([")[0].isupper() for w in main_greek(r))]
                    hits = same if len(same) == 1 else hits
                if len(hits) == 1 or "source" in name and len(verdicts[key(l["word"]), p]) == 1:
                    found += [(p, x["id"], name) for x in hits]
                if hits:
                    break
        ids = list(dict.fromkeys(i for p, i, _ in found if p <= LAST)) or list(dict.fromkeys(i for _, i, _ in found))
        how[found[0][2] if found else "none"] += 1
        if not ids:
            left.append(l)
        for i in ids:
            got[i].append({k: l[k] for k in ("word", "pages", "verdict", "sources")} | {"at": l["at"], "own": "source" in next(n for _, j, n in found if j == i)})
    C.dump(OUT, dict(sorted(got.items())))
    entries = [r for r in recs if r["kind"] == "entry"]
    print(dict(how), f"| entries with a verdict: {sum(r['id'] in got for r in entries)} of {len(entries)} | lines without an entry: {len(left)}")
    if "--list" in sys.argv:
        for l in left:
            print(l["at"], l["word"], l["pages"], l["verdict"], l["sources"], sep=" | ")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
