"""Corrections of Itkin's data that are not a changed word of a paragraph: headwords, page numbers, "s." entries, paragraph breaks, addenda
that belong to another entry. data/source stays as it is; the build applies data/source-fixes.json (one list for all pages, in git).

  py -3.13 scripts/source_fixes.py zayin-01 zayin-02 [--entries DIR] [--out FILE]
        after `pieces.py merge`: data/pieces/<key>.source-fixes.json -> data/source-fixes.json; the old lines of these pieces go out

A line: {"id": "n2799", "field", "old", "new", "why"}. The fields:
  heads           the list of headwords                      page        the printed page on which the entry begins
  text            words of the German ("s. זיתום" -> "s. זיתוס"), also in a "see" entry
  transcription   the same, in the transcription             addendum    "new": the entry to which the addendum belongs (also on another page); "begins": only the paragraph
                  of the addendum that begins with these German words
  target          the word to which a "see" entry leads       ref r4      the address of the 4th reference of a paragraph
                  ("plain:p. 145": a false link goes out, the English prints "p. 145")
  to              the entry of a "see" word: "old" the entry (n1372) or the word itself (as corrected), "new" the right entry (n4091); "new": "" takes a false link out
  ref r4 printed  the printed numbers of that reference: only a check that the build reads them so
  paragraph       ⏎ is a paragraph break: "new" has it: put one in; "old" has it: take it out
                  ("new": "new paragraph before: <words>" is read as "⏎ <words>")
                  "en" (written here): the words with which the new paragraph begins in the English. Read them in the output; when a
                  place is wrong, put the right "en" into the line of data/pieces/<key>.source-fixes.json and start again."""
import collections
import difflib
import json
import re
import sys
from pathlib import Path

import common as C

BREAK = "\uefff"                          # a paragraph begins here (a private letter while the text is worked on)
FILE = C.ROOT / "data" / "source-fixes.json"
POINTS = re.compile(r"[\u064b-\u0652\u0670\u0730-\u074a]")
UNSEEN = re.compile(r"[\ue000-\uefff]")
OPEN = re.compile(r"<(\w+)[^>]*>")


# ---- the English of a new paragraph ----

def tokens(text: str) -> collections.Counter:
    """What is the same in both languages: references, numbers, words in other letters."""
    return collections.Counter(re.findall(r"\{r\d+|(?<![\w{])\d{2,}|[\u0370-\u03ff\u0590-\u08ff\u1f00-\u1fff]{2,}", text))


def common(a: str, b: str) -> int:
    return sum((tokens(a) & tokens(b)).values())


def english_start(de: str, at: int, en: str) -> str:
    """The first words of the English paragraph that begins at place `at` of the German one: the end of a sentence with the most
    references, numbers and foreign words on their right side; then the one that begins most like the German."""
    places = [m.end() for m in re.finditer(r"[.?!:;,)\]*] +", en)]
    if not places:
        raise SystemExit(f"no place for a paragraph break in the English: {en[:80]!r}")

    def score(i: int):
        like = difflib.SequenceMatcher(None, de[at:at + 14].lower(), en[i:i + 14].lower()).ratio()
        return common(de[:at], en[:i]) + common(de[at:], en[i:]), like
    i = max(places, key=score)
    words = [m.end() for m in re.finditer(r"\S+", en[i:])]
    return next((en[i:i + n] for n in words[2:] if en.count(en[i:i + n]) == 1), en[i:])


def bare(t: str) -> str:
    """The German of the entries as it is read: no tags, one bracket for a note of Löw, no Syriac or Arabic points."""
    return POINTS.sub("", re.sub(r"</?[^>]+>", "", t).replace("[[", "[").replace("]]", "]"))


def merge(keys: list[str], entries: Path, out: Path) -> None:
    order = {r["id"]: i for i, r in enumerate(C.load_all())}
    fixes = json.loads(out.read_text("utf-8")) if out.exists() else []
    for key in keys:
        path = C.ROOT / "data" / "pieces" / f"{key}.source-fixes.json"
        if not path.exists():
            print(f"{key}: there is no {path.name}")
            continue
        new = json.loads(path.read_text("utf-8"))
        de, en = (json.loads((entries / key / f"{n}.json").read_text("utf-8"))["main"] for n in ("de", "en"))
        for f in new:
            if f["id"] not in order:
                raise SystemExit(f"{key}: there is no entry {f['id']}")
            f["piece"] = key                        # a correction may be for an entry of another page (a page number, a "see" word)
            if f["field"] == "paragraph" and f["new"].startswith("new paragraph before: "):
                f["old"] = f["new"].split(": ", 1)[1]
                f["new"] = "⏎ " + f["old"]
            if f["field"] == "paragraph" and "⏎" in f["new"] and "en" not in f:
                rows = [(bare(a["text"]), b["text"]) for a, b in zip(de, en) if a["id"] == f["id"] and bare(f["old"]) in bare(a["text"])]
                if len(rows) != 1:
                    raise SystemExit(f"{key}: {f['id']}: {f['old']!r} stands in {len(rows)} paragraphs")
                a, b = rows[0]
                f["en"] = english_start(a, a.index(bare(f["old"])), b)
                print(f"  {f['id']}  {f['old']}  |  {f['en']}")
        fixes = [f for f in fixes if f.get("piece") != key] + new
        print(f"{key}: {len(new)} corrections")
    fixes.sort(key=lambda f: order[f["id"]])
    out.write_text("[\n" + ",\n".join(json.dumps(f, ensure_ascii=False) for f in fixes) + "\n]\n", encoding="utf-8", newline="\n")
    print(f"{out}: {len(fixes)} corrections")


# ---- for the build ----

def put_break(html: str, words: str) -> str:
    """A break before the words (as they are read, without tags), and before the tags and page marks that stand directly in front of them."""
    parts = [x for x in re.split(r"(<[^>]+>|&\w+;|[\ue000-\uefff])", html) if x]
    units = []
    for x in parts:
        units += [x] if x[0] in "<&" and len(x) > 1 or UNSEEN.fullmatch(x) else list(x)
    at = [i for i, x in enumerate(units) if not (x.startswith("<") and len(x) > 1 or UNSEEN.fullmatch(x))]
    at = [i for i in at if not POINTS.fullmatch(units[i])]
    text, words = "".join(C.plain(units[i]) for i in at), POINTS.sub("", words)
    if text.count(words) != 1:
        raise SystemExit(f"a paragraph break: {words!r} stands {text.count(words)} times in {text[:80]!r}")
    i = at[text.index(words)]
    while i and (OPEN.fullmatch(units[i - 1]) or UNSEEN.fullmatch(units[i - 1])):
        i -= 1
    return "".join(units[:i]) + BREAK + "".join(units[i:])


def cut(html: str) -> list[str]:
    """The HTML cut at its breaks; a tag that is open at a break is closed before it and opened again after it."""
    out, now, stack = [], "", []
    for x in re.split(rf"(<[^>]+>|{BREAK})", html):
        if x == BREAK:
            out.append(now.rstrip() + "".join(f"</{OPEN.match(t)[1]}>" for t in reversed(stack)))
            now = "".join(stack)
            continue
        if x.startswith("</"):
            stack.pop()
        elif OPEN.fullmatch(x):
            stack.append(x)
        now += x
    return [*out, now]


def load(path: Path = FILE) -> dict[str, list[dict]]:
    """id -> its corrections."""
    out = collections.defaultdict(list)
    for f in json.loads(path.read_text("utf-8")) if path.exists() else []:
        if not re.fullmatch(r"heads|page|text|target|to|transcription|addendum|paragraph|ref r\d+( printed)?", f["field"]):
            raise SystemExit(f"source-fixes.json: {f['id']}: unknown field {f['field']!r}")
        out[f["id"]].append(f)
    return out


def main() -> None:
    a = sys.argv[1:]
    opt = {k: Path(a[a.index(k) + 1]).resolve() for k in ("--entries", "--out") if k in a}
    keys = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] not in ("--entries", "--out"))]
    if not keys:
        raise SystemExit(__doc__)
    merge(keys, opt.get("--entries", C.ROOT / "data" / "entries"), opt.get("--out", FILE))


if __name__ == "__main__":
    main()
