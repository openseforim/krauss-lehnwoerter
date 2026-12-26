"""Itkin's JSON of Krauss, Lehnwörter II -> data/source/<letter>.json, one record for each entry, and data/irregular.json.

  py -3.13 scripts/extract.py            # writes the files and prints the counts

The input is corpora/krauss-itkin/krauss-lehnwoerter-2.json (CC BY 4.0); it is never changed. Every change made here is a rule of
this file or a line of data/fixes.json, and each one is listed in data/irregular.json.

A record: id        n0001 … n6329 = Itkin's number (from 1), so an id never moves; an entry that Itkin's data runs together with the
                    one before gets the same number with a part: n2189-02
          anchor    readable address, the headword letter for letter in ASCII (apiqurus, apiqurus-2)
          kind      letter (the note on a letter) | entry | xref ("X s. Y.") | addendum (the list after ת)
          heads     the headwords as printed; hom = the number of a homograph (I, II); sign = * or ? before the headword
          paras     [{id, part: main|note|addendum|footnote, by, text, html}]
                    text = plain with <i>, <b>; html = also Itkin's <abbr> and <a data-sref>, and Löw's words in <span class="loew">
                    by = krauss | loew | both
          xref      [{q, hom, to: [ids], how}] of every "s. X" link; refs = [[text, Sefaria address]]; abbr = {short: full}
"""
import collections
import json
import re
import sys

import common as C

FIX = C.ROOT / "data" / "fixes.json"
IRR = collections.defaultdict(list)        # kind of irregularity -> list of lines

# Paragraphs of Itkin's data that open an entry of their own (Itkin's number from 1, paragraph from 0). Found by script: a paragraph
# that begins with a bold Hebrew word, the note on a letter behind the last entry of the letter before, and entry 2189, which
# holds the run of entries from גמיקון to גסטרא; each one was read.
SPLIT = {549: [1], 564: [1], 1651: [1], 1913: [1], 2122: [2], 5676: [1],
         2038: [1], 2559: [1], 2723: [1], 2845: [1], 4021: [2], 4157: [2], 6029: [1]}
LETTER_NOTES = {(2038, 1): "ג", (2559, 1): "ה", (2723, 1): "ו", (2845, 1): "ח", (4021, 2): "נ", (4157, 2): "ס", (6029, 1): "ר"}
SWALLOWED = 2189
NOT_A_HEAD = ("גנוסא, ",)                  # a paragraph of entry 2189 that goes on with the entry before
FIRST_ADDENDUM = 6238
ROMAN = r"(?:IV|V?I{1,3}|V)"


def paragraphs(html: str) -> list[str]:
    ps = re.findall(r'<div class="dl"[^>]*>(.*?)</div>', html, re.S)
    return [re.sub(r"\s+", " ", p.replace("\u200e", "").replace("\xa0", " ")).strip() for p in ps]


def split_swallowed(n: int, ps: list[str]) -> list[list[str]]:
    cuts = SPLIT.get(n, [])
    if n == SWALLOWED:
        head = re.compile(rf"\*?{C.WORD}(?:,? (?:u\. )?{C.WORD})*(?: {ROMAN}\.?)?,? (?:s\. |g²|in |aram)")
        cuts = [k for k, p in enumerate(ps) if k and head.match(C.plain(p)) and not C.plain(p).startswith(NOT_A_HEAD)]
    out, last = [], 0
    for k in [*cuts, len(ps)]:
        out.append(ps[last:k])
        last = k
    return out


ENDS = re.compile(r"[.?!:;)\]“”\"׳']$")
ABBR_END = re.compile(r"(?:\b(?:c|p|S|s|r|u|ib|Ib|No|Nr|Var|Soph|Comm|wahrsch|Flav|Brockelm|Agg|PSm|sing|sg|st|m|Midr|Armen|Sch|Ar|"
                      r"Jahrb|aram|Neubild|Acher|acher)\.|Ad 1\))$")


def join_lines(rid: str, ps: list[str]) -> list[str]:
    """Join a paragraph with the one before where the break is only a line or page break of the scan."""
    out = []
    for p in ps:
        if out:
            a, t = C.plain(out[-1]), C.plain(p)
            how = None
            if t.startswith(("Fn:", "Nachtrag")) or a.startswith("Fn:"):
                pass
            elif re.search(r"[a-zα-ωά-ώ\u1f00-\u1fff]-$", a) and re.match(r"[a-zα-ω\u1f00-\u1fffά-ώ]", t):
                how = "hyphen"
            elif not ENDS.search(a):
                how = "sentence goes on"
            elif re.match(r"[a-zäöü]", t) and not re.match(r"[jb]\s?[A-Z]", t):
                how = "small letter"
            elif ABBR_END.search(a) and re.match(r"[\da-zäöü]|[jb]\s?[A-Z]", t) and not re.match(r"\d+\. ", t):
                how = "abbreviation"
            elif a.count("(") > a.count(")") and re.match(r"[^()]*\)", t):
                how = "round bracket still open"
            if how:
                IRR["false paragraph break, joined"].append(f"{rid} [{how}] …{a[-35:]} ⏎ {t[:35]}…")
                if how == "hyphen":
                    out[-1] = re.sub(r"-((?:</\w+>)*)$", r"\1", out[-1]) + p
                    out[-1] = re.sub(r"</(i|b)><\1>", "", out[-1])
                else:
                    out[-1] += " " + p
                continue
            if re.match(r"[jb]\s?[A-Z]|\d|[" + C.HEB + "]", t) and not re.match(r"\d+\. ", t):
                IRR["paragraph break to check on the scan (not joined)"].append(f"{rid} …{a[-35:]} ⏎ {t[:35]}…")
        out.append(p)
    return out


LETTER = re.compile(r"[^\W\d_]")
BREAK = "\x00"                              # stands between two paragraphs


def loew_spans(rid: str, text: str) -> list[tuple[int, int]]:
    """The places of Löw's words in the text of an entry. The print gives his notes in square brackets; a short bracket that
    touches a letter holds restored letters (הדרי[נוס]) and is not his."""
    spans, stack, bad = [], [], []
    for i, c in enumerate(text):
        if c == "[":
            stack.append(i)
        elif c == "]":
            if stack:
                a = stack.pop()
                if not stack:
                    spans.append((a, i + 1))
            else:                           # no opening bracket: from the last closing one, or the start of the paragraph
                bad.append(i)
                start = max([text.rfind(BREAK, 0, i) + 1] + [b for _, b in spans])
                spans.append((start if start else i, i + 1))
    if stack:                               # no closing bracket: to the end of the paragraph
        a, end = stack[0], text.find(BREAK, stack[0])
        bad.append(a)
        spans = [s for s in spans if s[0] < a] + [(a, len(text) if end < 0 else end)]
    for i in bad:
        IRR["unbalanced square bracket"].append(f"{rid} " + text[max(0, i - 40):i + 30].replace(BREAK, " ⏎ "))
    keep = []
    for a, b in sorted(spans):
        touch = (a and LETTER.match(text[a - 1])) or (b < len(text) and LETTER.match(text[b]))
        if touch and b - a <= 14 and a not in bad:
            IRR["restored letters in brackets (not Löw)"].append(f"{rid} " + text[max(0, a - 12):b + 8].replace(BREAK, " ⏎ "))
        else:
            keep.append((a, b))
    return keep


def mark_loew(rid: str, ps: list[str]) -> list[tuple[str, str]]:
    """Löw's words in <span class="loew">, the nesting of the tags kept right. Returns (html, by) for each paragraph."""
    toks = re.split(r"(<[^>]+>)", BREAK.join(ps))
    text = "".join(t for t in toks if not t.startswith("<"))
    inside_at = set()
    for a, b in loew_spans(rid, text):
        inside_at.update(range(a, b))
    out, pos, inside = [], 0, False
    for t in toks:
        if t.startswith("<"):
            out.append("</span>" + t if inside else t)
            inside = False                  # it opens again at the next letter
            continue
        for c in t:
            want = pos in inside_at and c != BREAK
            if want != inside:
                out.append('<span class="loew">' if want else "</span>")
                inside = want
            out.append(c)
            pos += 1
    if inside:
        out.append("</span>")
    res = []
    for h in "".join(out).split(BREAK):
        letters = lambda s: len(re.sub(r"[\W_]", "", C.plain(s)))
        mine = sum(letters(x) for x in re.findall(r'<span class="loew">(.*?)</span>', h))
        total = letters(re.sub(r"^(<b>)?Nachtrag:", "", h))
        res.append((h, "loew" if mine and mine >= total else "both" if 'class="loew"' in h else "krauss"))
    return res


HEADS = re.compile(rf"^[?*]*\s*(?P<h>{C.WORD}(?: {C.WORD})*(?:(?:, | u\. | oder | od\. | und ){C.WORD}(?: {C.WORD})*)*)")


def heads_of(first: str, itkin_heads: list[str]) -> tuple[str, list[str], str | None]:
    """The headwords of the print: the bold Hebrew words at the start; without bold, the first Hebrew words."""
    sign = re.match(r"[?*]*", C.plain(first)).group(0)
    m = re.match(r"[?*]*\s*((?:<b>[^<]*</b>(?:\s*(?:,|u\.|oder|od\.|und)\s*(?=<b>))?)+)", first)
    if m:
        heads = [w.strip(" .,*") for b in re.findall(r"<b>([^<]*)</b>", m.group(1)) for w in re.split(r",? u\. |, | oder | und ", b)]
        heads, rest = [h for h in heads if C.norm(h)], first[m.end():]
    else:
        g = HEADS.match(C.plain(first))
        if not g:
            return sign, itkin_heads, None
        heads, rest = re.split(r", | u\. | oder | od\. | und ", g.group("h")), C.plain(first)[g.end():]
    hom = re.match(rf"[\s,(*]*({ROMAN})\b(?!,? \d)", C.plain(rest))
    return sign, heads, hom.group(1) if hom else None


H = r"\*?[" + C.HEB + r"][" + C.HEB + r"\u05b0-\u05c7'׳\"״\[\]־()]*(?: [" + C.HEB + r"][" + C.HEB + r"\u05b0-\u05c7'׳\"״\[\]־()]*)*"
ONE = rf"{H}(?:,? {ROMAN}\.?)?(?: u\. {ROMAN}\.?)?"
XREF = re.compile(rf"^[?*]*{ONE}(?:(?:,| u\.| oder| und) {ONE})*,? (?:s\.?|siehe) (?:(?:hinter|unten|oben) )?{ONE}(?:(?:,| u\.| oder| und) {ONE})*[.:,]*$")


def record(n: int, part: int, ps: list[str], itkin_heads: list[str], kind: str) -> dict:
    rid = f"n{n:04d}" + (f"-{part:02d}" if part > 1 else "")
    ps = [re.sub(r"^(<b>Nachtrag:</b>) \. ", r"\1 ", p) for p in join_lines(rid, ps)]
    sign, heads, hom = heads_of(ps[0], itkin_heads)
    paras = []
    for k, (h, by) in enumerate(mark_loew(rid, ps)):
        t = C.plain(h)
        what = "addendum" if t.startswith("Nachtrag") else "footnote" if t.startswith("Fn:") else "main" if k == 0 else "note"
        if what == "footnote":
            IRR["footnote set as a paragraph (its place in the text is to be found)"].append(f"{rid} {t[:70]}")
            h = h.replace("Fn: ", "", 1)
        text = re.sub(r"</?(?:a|abbr|span)\b[^>]*>", "", h)
        paras.append({"id": f"{rid}p{k + 1}", "part": what, "by": by, "text": text, "html": h})
    joined = " ".join(p["html"] for p in paras)
    body = C.plain(" ".join(p["text"] for p in paras)).strip()
    if kind == "entry" and len(paras) == 1 and XREF.match(body):
        kind = "xref"
    refs = [[C.plain(t), s] for s, t in re.findall(r'<a class="dsrc" data-sref="([^"]*)">(.*?)</a>', joined)]
    abbr = {C.plain(t): f for f, t in re.findall(r'<abbr class="gab" data-t="([^"]*)">(.*?)</abbr>', joined)}
    xref = []
    for m in re.finditer(r'<a class="dref" data-q="([^"]*)">(.*?)</a>', joined):
        num = re.match(rf"\s*{ROMAN}\b(?:\.? (?:u\.|,) {ROMAN}\b)*", C.plain(joined[m.end():m.end() + 60]))
        xref.append({"q": C.plain(m.group(2)) or m.group(1), "hom": re.findall(ROMAN, num.group(0)) if num else []})
    if kind == "xref" and not xref:         # Itkin has no link in "X s. hinter Y."
        xref = [{"q": w, "hom": []} for w in re.findall(C.WORD, re.split(r" (?:s\.?|siehe) ", body, maxsplit=1)[1])[:1]]
    return {"id": rid, "anchor": "", "kind": kind, "sign": sign, "heads": heads, "hom": hom, "page": None,
            "words": C.words(body), "loew": any(p["by"] != "krauss" for p in paras),
            "addendum": next((p["by"] for p in paras if p["part"] == "addendum"), None),
            "paras": paras, "xref": xref, "refs": refs, "abbr": abbr}


def apply_fixes(entries: list[dict]) -> int:
    """data/fixes.json: [{"n": Itkin's number, "find", "to", "why", "scan": true|false}]; each fix must match exactly one time (or "times")."""
    fixes = json.loads(FIX.read_text(encoding="utf-8")) if FIX.exists() else []
    for f in fixes:
        e = entries[f["n"] - 1]
        times = e["html"].count(f["find"])
        if times != f.get("times", 1):
            sys.exit(f"fixes.json: n{f['n']:04d}: {f['find']!r} is there {times} times")
        e["html"] = e["html"].replace(f["find"], f["to"])
    return len(fixes)


def by_letter(recs: list[dict]) -> dict:
    """The records of each file; the order inside a letter is reported."""
    order = [x[0] for x in C.LETTERS]
    files = {f: [] for f in C.FILES}
    cur, prev = "", None
    for r in recs:
        if r["kind"] == "addendum":
            files[C.FILES[-1]].append(r)
            continue
        key = C.norm(r["heads"][0]) if r["heads"] else ""
        first = key[:1] or cur
        if first != cur and order.index(first) != (order.index(cur) + 1 if cur else 0):
            IRR["entry under another letter"].append(f"{r['id']} {r['heads']}")
            first = cur
        cur = first
        files[C.FILES[order.index(cur)]].append(r)
        key = C.twin(r["heads"][0]) if r["heads"] else key
        if prev and key < prev[0] and r["kind"] != "letter":
            IRR["out of alphabetical order (a step back)"].append(f"{r['id']} {r['heads'][0]} after {prev[1]}")
        prev = (key, r["heads"][0] if r["heads"] else "")
    for rs in files.values():               # far from its place: more than 12 records
        rs = [r for r in rs if r["kind"] in ("entry", "xref") and r["heads"]]
        place = {r["id"]: i for i, r in enumerate(sorted(rs, key=lambda r: C.twin(r["heads"][0])))}
        for i, r in enumerate(rs):
            if abs(place[r["id"]] - i) > 12:
                IRR["far from its alphabetical place (more than 12 entries)"].append(f"{r['id']} {r['heads'][0]}: {place[r['id']] - i:+d}")
    return files


def anchors(recs: list[dict]) -> None:
    used = collections.Counter()
    for r in recs:
        base = C.ascii_anchor(r["heads"][0]) if r["heads"] else r["id"]
        if r["kind"] == "letter":
            base = "letter-" + next(s for h, s, _ in C.LETTERS if h == C.norm(r["heads"][0]))
        if r["kind"] == "addendum":
            base += "-add"
        used[base] += 1
        r["anchor"] = base if used[base] == 1 else f"{base}-{used[base]}"
    if len({r["anchor"] for r in recs}) != len(recs):
        sys.exit("two entries have the same anchor")


def resolve(recs: list[dict]) -> collections.Counter:
    """Give every "s. X" its target entries."""
    index, forms, twin, loose = (collections.defaultdict(list) for _ in range(4))
    for r in recs:
        if r["kind"] == "addendum":
            continue
        for h in dict.fromkeys(C.norm(h) for h in r["heads"]):
            index[h].append(r)
        for h in dict.fromkeys(C.twin(h) for h in r["heads"]):
            twin[h].append(r)
        for h in dict.fromkeys(C.loose(h) for h in r["heads"]):
            loose[h].append(r)
        if r["kind"] == "entry":            # other spellings named at the start of the entry ("auch …", "pl. …")
            for w in dict.fromkeys(C.norm(w) for w in re.findall(C.WORD, C.plain(r["paras"][0]["text"])[:260])):
                if len(w) > 2:
                    forms[w].append(r)
    stat = collections.Counter()
    for r in recs:
        name = r["heads"][0] if r["heads"] else ""
        for x in r["xref"]:
            q, how = C.norm(x["q"]), "headword"
            hits = [t for t in index.get(q, []) if t is not r]
            if x["hom"]:
                hits = [t for t in hits if t["hom"] in x["hom"]] or hits
            if len(hits) > 1:               # better a full entry than another "see"
                hits = [t for t in hits if t["kind"] != "xref"] or hits
            if not hits and re.search(r"[׳'־]$", x["q"]) and len(q) > 1:
                hits = [t for t in recs if t["heads"] and t is not r and C.norm(t["heads"][0]).startswith(q)]
                hits, how = sorted(hits, key=lambda t: t["kind"] == "xref")[:1], "group of words"
            if not hits:                    # final mem read for samekh, in the headword or in the "see"
                hits, how = [t for t in twin.get(C.twin(x["q"]), []) if t is not r][:1], "ס read as ם"
            if not hits:
                hits, how = [t for t in forms.get(q, []) if t is not r][:1], "spelling inside an entry"
            if not hits:                    # the same consonants (ו, י, א, ה left out), and only one such entry
                near = [t for t in loose.get(C.loose(x["q"]), []) if t is not r and t["kind"] == "entry"]
                if len(near) == 1 and len(C.loose(x["q"])) > 2:
                    hits, how = near, "same consonants"
            x["to"], x["how"] = [t["id"] for t in hits], how if hits else "none"
            stat[x["how"] if len(hits) < 2 else "several homographs"] += 1
            if not hits:
                IRR["cross-reference with no target"].append(f"{r['id']} {name} ({r['kind']}) -> {x['q']}")
            elif len(hits) > 1:
                IRR["cross-reference to several homographs"].append(f"{r['id']} {name} -> {x['q']} {' '.join(x['hom'])}: {' '.join(x['to'])}")
            elif how in ("spelling inside an entry", "same consonants", "ס read as ם"):
                IRR[f"cross-reference found by: {how}"].append(f"{r['id']} {name} -> {x['q']}: {x['to'][0]}")
    byid = {r["id"]: r for r in recs}
    for r in recs:
        if r["kind"] == "xref" and r["xref"] and all(x["to"] and all(byid[t]["kind"] == "xref" for t in x["to"]) for x in r["xref"]):
            IRR["\"see\" that leads only to another \"see\""].append(f"{r['id']} {r['heads'][0]} -> {r['xref'][0]['q']}")
        if r["kind"] == "addendum":
            hits = [t for h in r["heads"] for t in index.get(C.norm(h), []) or twin.get(C.twin(h), [])]
            hits = [t for t in hits if not r["hom"] or t["hom"] == r["hom"]] or hits
            r["to_entry"] = list(dict.fromkeys(t["id"] for t in hits))
            if hits:
                IRR["entry of the addenda that belongs to an entry of the dictionary"].append(f"{r['id']} {r['heads'][0]} -> {' '.join(r['to_entry'])}")
    return stat


ODD = re.compile(r"[\u0300\u0301\u0302\u0304-\u0307\u0309-\u036f\u05c4\u05bf‧‚′ɔ\u06cc\u06ad\u2070⁴-⁹₀-₉ₐₛ·½]")


def samekh_mem(recs: list[dict]) -> list[dict]:
    """Final mem in Itkin's text where the print has samekh. Proof by script: Krauss's own transcription of the headword ends in
    ŝ (אבגינום aβg²īnoŝ), or the same word has ס in another place. Nothing is changed: each one is to be seen on the scan."""
    count = collections.Counter(w for r in recs for p in r["paras"] for w in re.findall(f"[{C.HEB}]{{4,}}", C.plain(p["text"])))
    out = []
    for r in recs:
        for k, h in enumerate(r["heads"]):
            if not h.endswith("ם"):
                continue
            m = re.search(r"<i>([^<]*)</i>", r["paras"][0]["text"]) if k == 0 and r["kind"] == "entry" else None
            tr = re.split(r"[ ,]", m.group(1).strip())[0] if m else ""
            by = [f"transcription {tr}"] if re.search(r"[ŝš]$", tr) else []
            if count[h[:-1] + "ס"]:
                by.append(f"{h[:-1]}ס {count[h[:-1] + 'ס']} times, {h} {count[h]} times")
            if by:
                out.append({"id": r["id"], "head": h, "likely": h[:-1] + "ס", "why": by})
    text = sorted(w for w in count if w.endswith("ם") and count[w[:-1] + "ס"])
    print(f"ס read as ם: {sum('transcription' in w for x in out for w in x['why'])} headwords by the transcription, {len(out)} headwords in all; "
          f"{len(text)} different words of the text stand with both letters")
    return out


def wrong_expansions(recs: list[dict]) -> None:
    """"Ag." is explained as Agadath Bereschith everywhere in Itkin's data, also in the titles of Bacher's books (Die Agada der …)."""
    for r in recs:
        for p in r["paras"]:
            for m in re.finditer(r'<abbr class="gab" data-t="Agadath[^"]*">Ag\.</abbr>(?:</span>)? ?(?:<span class="loew">)?(?:d\.|der|pal)', p["html"]):
                IRR["abbreviation with a wrong expansion (Ag. = Agada in Bacher's titles)"].append(f"{p['id']} {C.plain(p['html'][max(0, m.start() - 30):m.end() + 20])}")


def odd_characters(recs: list[dict]) -> None:
    for r in recs:
        t = C.plain(" ".join(p["text"] for p in r["paras"]))
        for m in ODD.finditer(t):
            if m.group(0) not in "₀₁₂₃₄₅₆₇₈₉" or (m.start() and re.match(r"[A-Za-zא-תα-ω]", t[m.start() - 1])):
                IRR["odd character"].append(f"{r['id']} U+{ord(m.group(0)):04X} in {t[max(0, m.start() - 12):m.end() + 8]}")
        for m in re.finditer(r"\S*?([^\W\d_])?([¹²³])\S*", t):
            if (m.group(1) or "") + m.group(2) not in ("k¹", "k²", "g²"):
                IRR["raised number that is not the k¹, k² or g² of the transcription"].append(f"{r['id']} {t[max(0, m.start(2) - 12):m.end(2) + 8]}")
        for m in re.finditer(r"\b(?=[^\W\d_]*[a-z])(?=[^\W\d_]*[αεηικλμνορστυω])[^\W\d_]{3,}\b", t):
            IRR["Latin and Greek letters in one word"].append(f"{r['id']} {m.group(0)}")


def main() -> None:
    data = json.loads(C.ITKIN.read_text(encoding="utf-8"))["entries"]
    n_fix = apply_fixes(data)
    recs = []
    for n, e in enumerate(data, 1):
        ps = paragraphs(e["html"])
        parts = split_swallowed(n, ps)
        if len(parts) > 1:
            IRR["entries run together in Itkin's data, split"].append(f"n{n:04d} {e['heads'][0]}: {len(parts)} entries")
        for k, sub in enumerate(parts, 1):
            note = LETTER_NOTES.get((n, sum(len(p) for p in parts[:k - 1])))
            kind = "addendum" if n >= FIRST_ADDENDUM else "letter" if note or e["heads"] in [[x[0]] for x in C.LETTERS] else "entry"
            r = record(n, k, sub, e["heads"] if k == 1 else [], kind)
            if note:
                r["heads"], r["hom"] = [note], None
            recs.append(r)
            if not r["heads"]:
                IRR["no headword"].append(f"{r['id']} {C.plain(sub[0])[:60]}")
            if len({C.norm(h) for h in r["heads"]}) < len(r["heads"]):
                IRR["one headword two times in an entry"].append(f"{r['id']} {', '.join(r['heads'])}")
    files = by_letter(recs)
    anchors(recs)
    stat = resolve(recs)
    odd_characters(recs)
    wrong_expansions(recs)
    C.dump(C.ROOT / "data" / "samekh-mem.json", samekh_mem(recs))

    kept = sum(C.words(C.plain(p).replace("Fn: ", "")) for e in data for p in paragraphs(e["html"]))
    for f, rs in files.items():
        C.dump(C.SOURCE / f"{f}.json", {"letter": f, "source": "Itkin, Samuel Krauss – digital edition (CC BY 4.0)", "entries": rs})
    C.dump(C.ROOT / "data" / "irregular.json", dict(sorted(IRR.items())))

    kinds = collections.Counter(r["kind"] for r in recs)
    print(f"{len(data)} entries of Itkin ({kept:,} words) -> {len(recs)} records ({n_fix} fixes), {sum(r['words'] for r in recs):,} words")
    print("kinds:", dict(kinds), "| words:", {k: sum(r["words"] for r in recs if r["kind"] == k) for k in kinds})
    print("paragraphs:", dict(collections.Counter(p["part"] for r in recs for p in r["paras"])),
          "| by:", dict(collections.Counter(p["by"] for r in recs for p in r["paras"])))
    print("records with Löw's notes:", sum(r["loew"] for r in recs), "| with a 'Nachtrag' in the entry:",
          dict(collections.Counter(r["addendum"] for r in recs if r["addendum"])))
    loew = sum(C.words(C.plain(x)) for r in recs for p in r["paras"] for x in re.findall(r'<span class="loew">(.*?)</span>', p["html"]))
    print(f"Löw's words: about {loew:,}")
    print("signs before the headword:", dict(collections.Counter(r["sign"] for r in recs if r["sign"])))
    print("references with an address:", sum(len(r["refs"]) for r in recs), "| links between entries:", sum(len(r["xref"]) for r in recs), dict(stat))
    for f, rs in files.items():
        print(f"  {f:12} {len(rs):5} records, {sum(r['kind'] == 'xref' for r in rs):5} see, {sum(r['words'] for r in rs):7,} words")
    print("irregular (data/irregular.json):")
    for k, v in sorted(IRR.items()):
        print(f"  {len(v):4}  {k}; e.g. {v[0][:120]}")


if __name__ == "__main__":
    main()
