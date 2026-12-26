"""The pieces for the translating agents: the kit's `oskit.pieces` on the dictionary (commands: plan, split, check, merge, status, ...; see
the kit). A section is a page of data/plan.json, by its key:

  py -3.13 scripts/pieces.py plan zayin-01        py -3.13 scripts/pieces.py split zayin-01:zayin-01 --auto

A row is one paragraph of an entry (id "n2761"). In its German text
  {r3}     stands behind the third reference of the paragraph: the translator writes {r3} (or {r3:s}) and nothing else
  [[...]]  is a note of Löw (his square brackets): the English has the same [[...]]
The "X s. Y." entries are not in the pieces: the build writes both sides of them (3,291 entries)."""
import json
import re
import sys

import common as C
import english as E

sys.stdout.reconfigure(encoding="utf-8")
try:
    from oskit.pieces import Work
except ImportError:
    sys.exit("oskit.pieces is not in the installed kit yet: update openseforim-kit (it is in the branch of kit-pieces)")


def row_text(p: dict) -> str:
    k = 0

    def ref(m):
        nonlocal k
        k += 1
        return f"{m.group(1)}{{r{k}}}"
    t = re.sub(r'<a class="dsrc"[^>]*>(.*?)</a>', ref, p["html"])
    t = re.sub(r"</?(?:a|abbr)\b[^>]*>", "", t)
    return loew_marks(t)


def loew_marks(t: str) -> str:
    """Löw's notes from <span class="loew"> to [[...]]. A note that runs over two paragraphs has both marks in each of them."""
    out, inside, depth = [], False, 0
    for x in re.split(r"(<[^>]+>|\[|\])", t):
        if x == '<span class="loew">':
            inside = True
        elif x == "</span>":
            inside = False
        elif not x or x.startswith("<") or x.isspace():
            out.append(x)
        elif not inside:
            if depth:
                out.append("]]")
                depth = 0
            out.append(x)
        elif x == "[":
            out.append("[" if depth else "[[")
            depth += 1
        elif x == "]" and depth:
            depth -= 1
            out.append("]" if depth else "]]")
        else:
            if not depth:
                out.append("[[")
                depth = 1
            out.append(x)
    return "".join(out) + ("]]" if depth else "")


def source(key: str) -> dict:
    plan = json.loads((C.ROOT / "data" / "plan.json").read_text("utf-8"))["pages"]
    page = next(p for p in plan if p["key"] == key)
    recs = C.load_all()
    ids = [r["id"] for r in recs]
    main = [{"type": r["kind"], "page": r["page"], "id": r["id"], "text": row_text(p)}
            for r in recs[ids.index(page["first"]):ids.index(page["last"]) + 1] if r["kind"] != "xref" for p in r["paras"]]
    return {"main": main, "notes": [], "meta": {"title": f"{page['from']} – {page['to']}", "pages": page["print"]}}


WORK = Work(C.ROOT, source, SRC="de", SENTENCES=False, WORDS=3600, CHAPTER=3700, MARK=re.compile(r"(?!x)x"))   # no footnote marks

def stars(key: str) -> int:
    """A star before an inferred form is `\\*`: a bare one opens italics that never close, and the site build stops."""
    n = 0
    for f in sorted((C.ROOT / "data" / "pieces").glob(f"{key.split('.')[0]}.[0-9].json")):
        for x in json.loads(f.read_text("utf-8")):
            if len(re.findall(r"(?<!\\)\*", x.get("en") or "")) % 2:
                n += 1
                print(f"ERROR {f.name} para {x['para']} ({x['id']}): odd number of `*` (a star before an inferred form is `\\*`)")
    return n


def no_transcription(key: str) -> int:
    """`{t}` in an entry that has no transcription in the source: the site build stops there. (A fix of the transcription can add one.)"""
    d, k, n = C.ROOT / "data" / "pieces", key.split(".")[0], 0
    recs = {r["id"]: r for r in C.load_all()}
    f = d / f"{k}.source-fixes.json"
    fixed = {x["id"] for x in json.loads(f.read_text("utf-8")) if x["field"] in ("transcription", "text")} if f.exists() else set()
    for f in sorted(d.glob(f"{k}.[0-9].json")):
        for x in json.loads(f.read_text("utf-8")):
            if "{t}" in (x.get("en") or "") and x["id"] not in fixed and x["id"] in recs and not E.transcription(recs[x["id"]]):
                n += 1
                print(f"ERROR {f.name} para {x['para']} ({x['id']}): `{{t}}`, but the entry has no transcription: write it by hand, or leave it out")
    return n


def scilicet(key: str) -> int:
    """"sc." and "scil." are "i.e." in the English (owner, 26-Dec-2026)."""
    n = 0
    for f in sorted((C.ROOT / "data" / "pieces").glob(f"{key.split('.')[0]}.[0-9].json")):
        for x in json.loads(f.read_text("utf-8")):
            if re.search(r"\b(sc|scil)\. ", x.get("en") or ""):
                n += 1
                print(f"ERROR {f.name} para {x['para']} ({x['id']}): write \"i.e.\" for \"sc.\" / \"scil.\"")
    return n


if __name__ == "__main__":
    bad = sum(stars(k) + no_transcription(k) + scilicet(k) for k in sys.argv[2:] if not k.startswith("-")) if sys.argv[1:2] in (["check"], ["merge"]) else 0
    raise SystemExit(WORK.main() or bad)
