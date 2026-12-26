"""The page numbers of the print. Itkin's data has none: this script finds where each printed page starts by comparing the text with the
machine-read text of the scan, and then places each entry.

  py -3.13 scripts/scan_text.py && py -3.13 scripts/align_pages.py      # -> data/pages.json, data/entry-pages.json

How: Latin and Hebrew words and numbers are compared (the machine text has no usable Greek or Syriac). Three such words in a row that
stand one time in the text and one time in the scan are an anchor; the longest chain of anchors in the same order is kept; between two
anchors the words are compared one by one. The printed number of a page is leaf - offset (data/scan.json, checked by eye).
A line of pages.json: leaf (from 1), page (as printed), para (the paragraph where the page starts), word (how many words of it stand on
the page before), text (the next words), sure (false: to be checked by eye). entry-pages.json: id -> [page, leaf, how], see place()."""
import bisect
import collections
import difflib
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

import common as C

SCANS = C.JUDAICA / "openseforim-scans" / "scans" / "krauss-lehnwoerter"
RAISED = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉ᵃᵇᶜᵈ", "01234567890123456789    ")


def tokens(text: str) -> list[str]:
    """Latin and Hebrew words of three letters or more, and numbers, without accents and points: what both texts have in common."""
    text = unicodedata.normalize("NFD", text.translate(RAISED).replace("ß", "ss"))
    text = "".join(c for c in text if not unicodedata.combining(c)).lower()
    return re.findall(r"[a-z]{3,}|\d+|[\u05d0-\u05ea]{3,}", text)


def read_pages(path: Path) -> list[str]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix == ".xml":
        out = []
        for obj in re.findall(r"<OBJECT\b.*?</OBJECT>", raw, re.S):
            lines = [" ".join(re.findall(r"<WORD\b[^>]*>(.*?)</WORD>", ln, re.S)) for ln in re.findall(r"<LINE\b.*?</LINE>", obj, re.S)]
            out.append(html.unescape("\n".join(lines)))
        return out
    pages = raw.split("\f")
    if len(pages) < 10 and "--few" not in sys.argv:
        sys.exit(f"{path.name} has no form feeds ({len(pages)} pages found): take the _djvu.xml of the same item")
    return pages


def source_words(recs: list[dict]) -> tuple[list[str], list[tuple[str, int]]]:
    """The tokens of the whole dictionary, and for each one its paragraph and the number of the word in it."""
    toks, at = [], []
    for r in recs:
        for p in r["paras"]:
            for k, w in enumerate(C.plain(p["text"]).split()):
                for t in tokens(w):
                    toks.append(t)
                    at.append((p["id"], k))
    return toks, at


def chain(pairs: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """The longest run of pairs that rise in both texts."""
    pairs = sorted(pairs)
    tails, idx, back = [], [], [-1] * len(pairs)
    for i, (_, b) in enumerate(pairs):
        k = bisect.bisect_left(tails, b)
        back[i] = idx[k - 1] if k else -1
        if k == len(tails):
            tails.append(b)
            idx.append(i)
        else:
            tails[k], idx[k] = b, i
    out, i = [], idx[-1] if idx else -1
    while i >= 0:
        out.append(pairs[i])
        i = back[i]
    return out[::-1]


def anchors(ocr: list[str], src: list[str], n: int = 3) -> list[tuple[int, int]]:
    def once(t):
        seen = collections.defaultdict(list)
        for i in range(len(t) - n + 1):
            seen[tuple(t[i:i + n])].append(i)
        return {k: v[0] for k, v in seen.items() if len(v) == 1}
    a, b = once(ocr), once(src)
    return chain([(a[k], b[k]) for k in a.keys() & b.keys()])


def printed_numbers(pages: list[str]) -> list[int | None]:
    """The number of each page. Each page has many numbers in its text; the difference (number - leaf) that the most pages of a wide
    neighbourhood have in their first lines is the true one."""
    seen = []
    for p in pages:
        lines = [x for x in p.splitlines() if x.strip()]
        near = " ".join(lines[:6] + lines[-2:])
        seen.append({int(x) for x in re.findall(r"(?<!\d)\d{1,3}(?!\d)", near)})
    out = []
    for i in range(len(pages)):
        votes = collections.Counter(x - j for j in range(max(0, i - 40), min(len(pages), i + 41)) for x in seen[j])
        best = votes.most_common(1)
        out.append(i + best[0][0] if best and best[0][1] >= 3 and i + best[0][0] > 0 else None)
    return out


def align(pages: list[str], recs: list[dict]) -> list[dict]:
    src, at = source_words(recs)
    ocr, starts = [], []
    for p in pages:
        starts.append(len(ocr))
        ocr += tokens(p)
    starts.append(len(ocr))
    pairs = anchors(ocr, src)
    if not pairs:
        sys.exit("no common words found: is this the right volume?")
    left = [a for a, _ in pairs]
    numbers = printed_numbers(pages)
    words = {p["id"]: C.plain(p["text"]).split() for r in recs for p in r["paras"]}
    out, seen_src = [], set()
    for leaf, (s, e) in enumerate(zip(starts, starts[1:])):
        k, j = bisect.bisect_left(left, s), bisect.bisect_left(left, e)
        if j - k < 3:                       # fewer than three anchors: not a page of the dictionary (title, preface, plates)
            continue
        a0, b0 = pairs[k - 1] if k else (s, max(0, pairs[k][1] - (pairs[k][0] - s) - 30))
        a1, b1 = pairs[k]
        a0 = max(a0, s - 60)
        b0 = max(b0, b1 - (a1 - a0) - 60)
        pos, sure = b1, a1 == s             # the first anchor of the page, if nothing better is found
        sm = difflib.SequenceMatcher(None, ocr[a0:a1 + 3], src[b0:b1 + 3], autojunk=False)
        for x, y, size in sm.get_matching_blocks():
            if size and a0 + x + size > s:
                shift = max(0, s - a0 - x)
                pos, first = b0 + y + shift, a0 + x + shift
                sure = first - s <= 12      # the running head and a few badly read words may stand before it
                break
        para, word = at[pos]
        if word <= 2 and para.endswith("p1"):
            word = 0                        # a page that starts with a new entry: the headword is Hebrew and is not compared
        if (para, word) in seen_src:
            sure = False
        seen_src.add((para, word))
        out.append({"leaf": leaf + 1, "page": numbers[leaf], "para": para, "word": word,
                    "text": " ".join(words[para][word:word + 6]), "sure": bool(sure)})
    for x, y in zip(out, out[1:]):
        if x["page"] and y["page"] and y["page"] != x["page"] + 1:
            y["sure"] = False
    return out


def place(pages: list[str], starts: list[dict], recs: list[dict], scan: dict) -> dict[str, list]:
    """Each entry -> [page, leaf, how]. The page follows from the page starts; `how` says what supports it:
      own         its headword or most of its first words stand in the machine text of that page, and not better on the next one
      neighbours  not itself recognised, but the nearest recognised entries before and after it are on the same page
      doubt       at the edge of a page: this page or the one beside it
      no scan     the page is not in the scan"""
    order = {p["id"]: k for k, p in enumerate(p for r in recs for p in r["paras"])}
    marks = [(order[x["para"]], x["word"]) for x in starts]
    bags = [set(map(C.twin, re.findall(r"[^\W_]+", p))) for p in pages]
    toks = [collections.Counter(tokens(p)) for p in pages]
    out, own, fits = {}, [], []
    for r in recs:
        k = bisect.bisect_right(marks, (order[r["paras"][0]["id"]], 0)) - 1
        leaf = starts[max(k, 0)]["leaf"]
        first = tokens(C.plain(r["paras"][0]["text"]))[:12]
        words = [w for h in r["heads"] for w in map(C.twin, C.plain(h).split()) if len(w) > 2]

        def fit(n, first=first, words=words):
            if not 1 <= n <= len(pages) or str(n) in scan.get("wrong", {}):
                return 0
            share = sum(t in toks[n - 1] for t in first) / max(4, len(first))
            return share + (0.6 if words and any(w in bags[n - 1] for w in words) else 0)
        here, beside = fit(leaf), max(fit(leaf - 1), fit(leaf + 1))
        r_own = here >= 0.6 and here >= beside + (0.0 if here > 1.2 else 0.15)
        out[r["id"]] = [leaf - scan["offset"], leaf, "own" if r_own else ""]
        own.append(r_own)
        fits.append(fit)
    ids = [r["id"] for r in recs]
    gap = [int(x) for x in scan.get("wrong", {})]
    for i, d in enumerate(ids):
        if own[i]:
            continue
        a = next((out[ids[j]][1] for j in range(i - 1, -1, -1) if own[j]), 0)
        b = next((out[ids[j]][1] for j in range(i + 1, len(ids)) if own[j]), 0)
        out[d][2] = "neighbours" if a == b == out[d][1] else "doubt"
        if a < b:                            # between two recognised entries on different pages: the one page that has its words
            best = sorted(((fits[i](n), n) for n in range(a, b + 1)), reverse=True)
            if best[0][0] >= 0.6 and best[0][0] >= best[1][0] + 0.15:
                out[d] = [best[0][1] - scan["offset"], best[0][1], "own"]
                own[i] = True
    if gap:                                  # the entries of the missing pages: after the last own entry before them, to the first after
        before = max((i for i in range(len(ids)) if own[i] and out[ids[i]][1] == gap[0] - 1), default=None)
        after = min((i for i in range(len(ids)) if own[i] and out[ids[i]][1] == gap[-1] + 1), default=None)
        if before is not None and after is not None:
            for i in range(before + 1, after):
                out[ids[i]] = [gap[0] - scan["offset"], None, "no scan"]
    return out


def main() -> None:
    names = [a for a in sys.argv[1:] if not a.startswith("--")]
    path = Path(names[0]) if names else C.ROOT / "data" / "cache" / "scan-pages.txt"
    if not path.exists():
        sys.exit(f"{path} is not there: run scripts/scan_text.py")
    scan = json.loads((C.ROOT / "data" / "scan.json").read_text("utf-8"))
    pages, recs = read_pages(path), C.load_all()
    body = [p if scan["first"] <= n <= scan["last"] and str(n) not in scan["wrong"] else "" for n, p in enumerate(pages, 1)]
    starts = align(body, recs)
    for x in starts:
        x["page"] = x["leaf"] - scan["offset"]
    C.dump(C.ROOT / "data" / "pages.json", starts)
    where = place(body, starts, recs, scan)
    C.dump(C.ROOT / "data" / "entry-pages.json", where)
    have = {x["leaf"] for x in starts}
    lost = [n - scan["offset"] for n in range(scan["first"], scan["last"] + 1) if n not in have]
    print(f"{path.name}: the start of {len(starts)} of {scan['last'] - scan['first'] + 1} pages found; not found: pp. {lost}")
    print(f"page starts to check by eye: {sum(not x['sure'] for x in starts)}")
    how = collections.Counter(v[2] for v in where.values())
    print(f"{len(where):,} entries: {dict(how)}")
    for kind in ("entry", "xref", "addendum", "letter"):
        print("  ", kind, dict(collections.Counter(where[r["id"]][2] for r in recs if r["kind"] == kind)))


if __name__ == "__main__":
    main()
