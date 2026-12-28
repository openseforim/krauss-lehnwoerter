"""Build the reader: docs/<key>.html for each finished page of data/plan.json (it has data/entries/<key>/de.json and en.json, written by
`scripts/pieces.py merge`), docs/index.html, headwords.html, abbreviations.html, background.html, work.json.

  py -3.13 scripts/build_site.py                                  # writes docs/ and runs the kit's post-build pass
  py -3.13 scripts/build_site.py --entries DIR --out DIR [--fixes FILE]   # another input or output (tests, a preview); no post-build pass

Marks of en.json: {t}, {r3}, {r3:s} (english.py), [[...]] a note of Löw, {tn:a} a translator's note, *italics*, **bold**, \\* a star.
The German comes from data/source, because its links and explanations are there; a correction in de.json is put into it (patch).
Corrections of another kind (headwords, paragraph breaks, "see" words, addenda) are in data/source-fixes.json (source_fixes.py).
A page mark stands where data/pages.json says that the printed page begins. An "X s. Y." entry is written here, on both sides."""
import collections
import difflib
import html
import itertools
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace

import build_sample as S
import common as C
import english as E
import source_fixes as F
import verdicts as V
from oskit import oslib, toc, translit

SLUG = "krauss-lehnwoerter"
GERMAN = "Griechische und lateinische Lehnwörter im Talmud, Midrasch und Targum"
ITKIN = ('Igor Mendel Itkin (ed.), <i>Samuel Krauss – digital edition</i>, version 1.3.0 (2026), <a href="https://doi.org/10.5281/zenodo.24724901">'
         'DOI 10.5281/zenodo.24724901</a>, CC BY 4.0')
NOTICE = ('Notes in green brackets, <span class="lb">[</span>…<span class="lb">]</span>, are by Immanuel Löw and belong to the original. '
          'Plain brackets in the English are additions of the translation.')
LETTER = {slug: (h, name) for h, slug, name in C.LETTERS} | {C.ADDENDA: ("", "Addenda")}
PAGE_MARK = 0xE000                        # chr(PAGE_MARK + 240): page 240 begins here (a private letter while the text is worked on)
MARKS = re.compile(r"[\ue000-\uefff]")
UNSEEN = re.compile(r"[\[\]\ue000-\uefff]")
MEANING = {"s": "see", "siehe": "see", "u": "and", "hinter": "after", "unten": "below"}      # all the words of the "see" entries
STARTS = collections.defaultdict(dict)    # id of a paragraph -> {number of the word: the printed page that begins there}
for (_para, _word), _x in S.STARTS.items():
    STARTS[_para][_word] = _x["page"]


def data(name: str):
    return json.loads((C.ROOT / "data" / name).read_text("utf-8"))


def he(word: str) -> str:
    return f'<bdi class="heb" lang="he" dir="rtl">{word}</bdi>'


# ---- the German ----

def seen(text: str) -> str:
    """The letters of a paragraph of de.json, without tags, tokens and brackets."""
    return UNSEEN.sub("", C.plain(re.sub(r"\{r\d+\}", "", text))).strip()


def added(corrected: str, c: int, d: int) -> str:
    """The letters c to d of seen(corrected), as HTML: a whole note of Löw that is new ("[[?]]") comes with its brackets and color."""
    raw = C.plain(re.sub(r"\{r\d+\}", "", corrected))
    at = [i for i, x in enumerate(raw) if not UNSEEN.fullmatch(x)]
    at = at[next(k for k, i in enumerate(at) if not raw[i].isspace()):]
    i, j = at[c], at[d - 1] + 1
    t = raw[i:j]
    if t.count("[[") < t.count("]]") + raw.startswith("]]", j) and raw[:i].endswith("[["):
        t = "[[" + t
    if t.count("[[") > t.count("]]") and raw.startswith("]]", j):
        t += "]]"
    if t.count("[[") != t.count("]]"):
        t = UNSEEN.sub("", t)
    return html.escape(t, quote=False).replace("[[", '<span class="loew">[').replace("]]]", "]\u2060]]").replace("]]", "]</span>").replace("]\u2060", "]")


def patch(source: str, corrected: str) -> str:
    """The HTML of data/source with the corrections that de.json has. Brackets are left out of the comparison: pieces.py doubles them."""
    units = []                                      # [HTML, letter]: one for each letter that is seen; a tag, a bracket, a mark has no letter
    for x in re.split(r"(<[^>]+>|&\w+;|[\[\]\ue000-\uefff])", source):
        if re.fullmatch(r"&\w+;", x):
            units.append([x, html.unescape(x)])
        elif x.startswith("<") or UNSEEN.fullmatch(x):
            units.append([x, ""])
        else:
            units += [[c, c] for c in x]
    at = [i for i, u in enumerate(units) if u[1]]
    old, new = "".join(units[i][1] for i in at), seen(corrected)
    if old.strip() == new:
        return source
    at, old = at[len(old) - len(old.lstrip()):], old.strip()
    for op, a, b, c, d in reversed(difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes()):
        if op == "equal":
            continue
        put = html.escape(new[c:d], quote=False)
        for i in at[a:b]:
            units[i][0] = ""
        if a < b:
            units[at[a]][0] = put
        elif a:
            units[at[a - 1]][0] += added(corrected, c, d)
        else:
            units[at[0]][0] = put + units[at[0]][0]
    out = "".join(u[0] for u in units)
    if seen(out) != new:
        raise SystemExit(f"a correction could not be put into the German: {new[:80]!r}")
    return out


def corrected_heads(r: dict, first: str) -> list[str]:
    """The headwords, with a correction of the German headword (ם -> ס)."""
    a, b = (re.findall(C.WORD, C.plain(" ".join(re.findall(r"<b>(.*?)</b>", x)))) for x in (r["paras"][0]["html"], first))
    new = dict(zip(a, b)) if len(a) == len(b) else {}
    return [re.sub(C.WORD, lambda m: new.get(m.group(0), m.group(0)), h) for h in r["heads"]]


# "Num r c. 2, 22" stands in Itkin's data as two links ("2, 2" and "2"), "Gen r c. 1, 14" also: one link. The second one stays, empty,
# because the numbers {r1}, {r2} of the pieces count it.
CUT_REF = re.compile(r'<a class="dsrc" data-sref="([^"]* Rabbah \d+)[^"]*">([^<]*\d)</a>((?:,</abbr> |, )?)((?:</abbr>)?)'
                     r'<a class="dsrc" data-sref="[^"]* Rabbah \d+">(\d+)</a>')


# "Dt r c. 1, 16" with only "16" in the link: the chapter goes into the link, or the English would say "Deuteronomy Rabbah 16"
SHORT_REF = re.compile(r'(\d+),</abbr> (<a class="dsrc" data-sref="[^"]* Rabbah \1">)(\d+</a>)')


# "LXXVIII, 11" with only "LXXVII" in the link (19 places, all Midrash Psalms): the last I and the paragraph go into the link
ROMAN_CUT = re.compile(r'(<a class="dsrc" data-sref="Midrash Tehillim )([^"]*)">([CLXVI]+VI|LXXVII)</a>I(, \d+)?')
CHAPTER = {"LXXVII": 77, "LXXXVI": 86, "CXXXVI": 136}


def roman_cut(m) -> str:
    n = CHAPTER.get(m[3])
    if not n:
        return m[0]
    return f'{m[1]}{n + 1 if m[2] == str(n) else m[2]}">{m[3]}I{m[4] or ""}</a>'          # an address from source-fixes.json stays


def whole_refs(t: str) -> str:
    t = ROMAN_CUT.sub(roman_cut, t)
    t = SHORT_REF.sub(r"</abbr>\2\1, \3", t)
    return CUT_REF.sub(lambda m: f'<a class="dsrc" data-sref="{m[1]}">{m[2]}{", " if m[3] else ""}{m[5]}</a>'
                                 f'{"</abbr>" if "abbr" in m[3] + m[4] else ""}<a class="dsrc" data-sref=""></a>', t)


def one_token(text: str, p: dict) -> str:
    """The same in the English: {r1}{r2:s} or {r10}:{r11:s} is one reference."""
    for k, (_, address) in enumerate(E.para_refs(p), 1):
        if not address:
            text, n = re.subn(rf"(\{{r{k - 1}(?::s)?\}})\s*[:,]?\s*\{{r{k}(?::s)?\}}", r"\1", text)
            if n != 1:
                raise SystemExit(f"{p['id']}: {{r{k - 1}}} and {{r{k}}} are one reference and must stand together in the English")
    return text


def with_marks(p: dict) -> str:
    """The paragraph with a private letter where a printed page begins inside it."""
    t = S.with_page_marks(whole_refs(p["html"]), p["id"])
    t = re.sub(r'<a class="scanlink"[^>]*scans/p(\d+)\.jpg"[^>]*>.*?</a> ', lambda m: chr(PAGE_MARK + int(m.group(1))), t)
    t = re.sub(r"(<(?:a|abbr)\b[^>]*>)([^<]*?)([\ue000-\uefff])", r"\3\1\2", t)          # not inside a link
    return re.sub(r"(<a\b[^>]*>(?:(?!</a>).)*?)([\ue000-\uefff])", r"\2\1", t)          # also when the link has other tags in it


# A Greek letter that stands alone: "for ζ (§ 7)". Not the label of a list ("α) in males", "above, 2, β"), not a letter in brackets that
# belongs to the word before it (ἡμέρα[ν]), not a letter beside other Greek.
GREEK = "\u0300-\u03ff\u1f00-\u1fff"
LETTER_ALONE = re.compile(rf"(?<![\w{GREEK}\[])(?<![{GREEK}] )(?<!\d, )([α-ωΑ-Ω])(?![\w{GREEK})\]]| [{GREEK}])")
IN_NL = re.compile(r'(<span class="nl"[^>]*>.*?</span>|<[^>]+>)', re.S)


def greek_letters(t: str) -> str:
    """The kit gives a single letter no transliteration. It gets one here, as the words have it: on tap, or in brackets in the line."""
    def one(m) -> str:
        x = translit.GREEK[m[1].lower()]
        x = x.capitalize() if m[1].isupper() else x
        return f'<span class="nl" data-tr="{x}" tabindex="-1">{m[1]}</span>'
    return "".join(x if x.startswith("<") else LETTER_ALONE.sub(one, x) for x in IN_NL.split(t))


def loew_brackets(t: str) -> str:
    """The two brackets of a note of Löw in their own color; the note itself looks like the rest of the original (owner, 26-Dec-2026).
    Brackets inside the note ([?], a gloss of the translator) stay plain."""
    spans, depth, out = [], 0, []
    for x in re.split(r"(<[^>]+>)", t):
        if x.startswith("<span"):
            spans.append('class="loew"' in x)
        elif x == "</span>" and spans:
            spans.pop()
        elif not x.startswith("<") and any(spans):
            y = ""
            for c in x:
                outer = c == "[" and depth == 0 or c == "]" and depth <= 1
                depth = depth + 1 if c == "[" else max(0, depth - 1) if c == "]" else depth
                y += f'<span class="lb">{c}</span>' if outer else c
            x = y
        out.append(x)
    return "".join(out)


TRANSLITERATED = re.compile(r'<span class="nl"[^>]*>(.*?)</span>', re.S)


def german(t: str, r: dict, link) -> str:
    t = t.replace('<a class="dsrc" data-sref=""></a>', "")
    t = re.sub(r'<a class="dref" data-q="([^"]*)">(.*?)</a>', lambda m: link(r, html.unescape(m.group(1)), m.group(2)), t)
    t = re.sub(r'<a class="dsrc" data-sref="([^"]*)">(.*?)</a>',
               lambda m: m.group(2) if m.group(1).startswith("plain:") else
               f'<a class="ref sef" href="{html.escape(E.sefaria(html.unescape(m.group(1))))}">{m.group(2)}</a>', t)
    # "Bacher, Ag. der Tann." is his Agada, not Agadath Bereschith (BRIEF.md, "Trap")
    t = re.sub(r'<abbr class="gab" data-t="Agadath[^"]*">(Ag\.)</abbr>(?= d)', r'<abbr class="gab" data-t="Bacher, Die Agada der …">\1</abbr>', t)
    t = t.replace(*KILAYIM)
    t = re.sub(r'<abbr class="gab" data-t="([^"]*)">', r'<abbr title="\1">', t)
    t = t.replace("<b>", '<b class="hw">').replace('<b class="hw">Nachtrag', "<b>Nachtrag")
    t = MARKS.sub(lambda m: S.scan_mark(ord(m.group(0)) - PAGE_MARK) + " ", t)
    # the original has no transliteration (owner, 26-Dec-2026): only the kit's marks of script and direction stay
    return loew_brackets(TRANSLITERATED.sub(r"\1", translit.mark_html(S.hebrew(t))))


# ---- the English ----

def inline(text: str) -> str:
    """The marks of a translator -> HTML: also for the text of a note."""
    t = html.escape(text, quote=False).replace("\\*", "\u0001")
    t = re.sub(r"&lt;(/?(?:i|b|sup|sub|small))&gt;", r"<\1>", t)
    t = t.replace("[[", '<span class="loew">[').replace("]]]", "]\u2060]]").replace("]]", "]</span>").replace("]\u2060", "]")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", t).replace("\u0001", "*")


# a reference that the translator wrote out, in the form of BRIEF.md
PLAIN_REF = re.compile(r"\b(?:(?:Mishnah|Bavli|Yerushalmi|Tosefta) (?:[A-ZḤ][\w'’]+ ){1,3}|(?:Song of Songs|[A-Z][a-z]+) Rabbah (?:on )?"
                       r"|Yalkut Shimoni on (?:\d )?(?:[A-Z][a-z]+ ){1,2}§ )\d+[a-d]?(?::\d+)*(?:, lines? \d+(?:, \d+)*)?")
CITED = re.compile(r'(<a class="ref sef".*?</a>)')


def cited(t: str) -> str:
    """References small and gray in a sentence; in a line of nothing but references they stay as they are."""
    rest = PLAIN_REF.sub(" ", C.plain(CITED.sub(" ", t)))
    if not re.search(r"[^\W\d_]", re.sub(r"\b(?:[Ss]ee|[Cc]f|also|and|[Ii]bid|on|p|pp|lines?|ch)\b", " ", rest)):
        return t
    return "".join(f'<span class="cit">{x}</span>' if x.startswith('<a class="ref sef"')
                   else S.on_text(x, lambda s: PLAIN_REF.sub(lambda m: f'<span class="cit">{m.group(0)}</span>', s)) for x in CITED.split(t))


def english(text: str, r: dict, p: dict, link) -> str:
    r = {**r, "paras": [{**r["paras"][0], "text": re.sub(r"<(?!/?i>)[^>]*>", "", MARKS.sub("", r["paras"][0]["html"]))}]}     # for {t}
    t = cited(E.fill(inline(one_token(text, p)), r, p))
    t = re.sub(r"\{tn:([a-z]+)\}", r'<sup class="tn"><a href="#tn-\1" id="tnr-\1" title="Translator’s note \1">\1</a></sup>', t)
    t = S.hebrew(t)
    for q in dict.fromkeys(x["q"] for x in r["xref"]):         # the "see" words of the German are links in the English too
        if q in C.plain(p["html"]):
            before = r"((?:\b[Ss]ee(?: also)?|\b[Cc]f\.) (?:<bdi[^>]*>[^<]*</bdi>(?:, and|,| and) )?)"
            t = re.sub(before + re.escape(he(q)), lambda m, q=q: m.group(1) + link(r, q, he(q)), t, count=1)
    return loew_brackets(greek_letters(translit.mark_html(t)))


def headline(r: dict, heads: list[str], text: str) -> str:
    """The headword of the English side: its sign (*, ?) and its number (I, II) as in the print, and the space before the text."""
    words = [f'<b class="hw">{he(h)}</b>' for h in heads]
    if r["hom"] and len(heads) > 1:                 # "זוסטא I and זוסטה": the number stands where the print has it
        k = [i for i, x in enumerate(r["paras"][0]["html"].split("</b>")[1:]) if re.match(rf"\s*{r['hom']}\b", x)]
        words[k[0] if k and k[0] < len(words) else -1] += f" {r['hom']}"
        r = {**r, "hom": None}
    out = r["sign"] + " and ".join(filter(None, [", ".join(words[:-1]), words[-1]]))
    if r["hom"] and not re.match(r"[IV]+\b", text):
        comma = re.search(rf"</b>\s*{r['hom']}\.?,", r["paras"][0]["html"])        # "זונין II., richtiger זינון"
        out += f" {r['hom']}" + ("" if text[:1] in ".,;" else "," if comma else ".")
    elif r["kind"] == "letter":
        out += "."
    return out + ("" if text[:1] in ",.;:" else " ")


def see(r: dict, link) -> str:
    """The English of what follows the headword in an "X s. Y." entry: "I. see זום and זומן."""
    tail = C.plain(r["paras"][0]["html"].rpartition("</b>")[2])
    words = [x["q"] for x in r["xref"]]
    out = []
    for x in re.findall(rf"{C.WORD}(?: {C.WORD})*|[^\W\d_]+\.?|\W+|\w", tail):
        key = x.rstrip(".")
        if re.match(rf"[{C.HEB}]", x):
            out.append(link(r, x, he(x)) if x in words else he(x))
        elif key in MEANING:
            out.append(MEANING[key])
        elif re.fullmatch(r"[IV]+\.?|\W+", x):
            out.append(x)
        else:                                       # a word that is not known here: only the words that the entry leads to
            return "see " + ", ".join(link(r, q, he(q)) for q in words) + "."
    return "".join(out).strip()


def letters(t: str) -> str:
    """Letters and digits only: a lost "[?]" or a full stop must not hide the place of a paragraph break."""
    return re.sub(r"\W+", "", F.bare(t))


# ---- the pages ----

def title(page: dict) -> str:
    return LETTER[page['file'].split('-', 1)[1]][1] + (f", {page['page']}" if page['of'] > 1 else "")


def write(path: Path, head: str, body: str) -> None:
    page = oslib.HEAD_OWN_CSS.format(title=html.escape(head))
    page = page.replace("<script src", S.FONTS + f"<style>\n{translit.CSS}</style>\n<script src", 1) + body + "</body>\n</html>\n"
    c = S.Check()
    c.feed(page)
    if c.open or c.bad:
        lines = page.split("\n")
        for line, col in (map(int, re.findall(r"\d+", x)[-2:]) for x in c.bad[:3]):
            print("  near:", lines[line - 1][max(0, col - 250):col + 20])
        raise SystemExit(f"{path.name}: tags left open {c.open}, wrong order {c.bad[:5]} (often * or [[ ]] that cross each other)")
    left = re.findall(r"\{(?:r\d|t\}|tn:)[^}]*\}?|\[\[|\]\]", re.sub(r"<(script|style)\b.*?</\1>", "", page, flags=re.S))
    if left:
        raise SystemExit(f"{path.name}: marks left in the text: {left[:5]}")
    path.write_text(page, encoding="utf-8", newline="\n")


def head_of(here: str, h1: str, de: str, pager: str = "") -> str:
    """The head of every page but the first: the path, the English title, the German under it."""
    return f"""<header class="chapter">
<nav class="crumb" aria-label="Letters"><span><a href="index.html">All letters</a> · {here}</span>{pager}</nav>
<h1>{h1}</h1>
<p class="title-he src" lang="de">{de}</p>
</header>
<main class="prose krauss">
"""


# Entries that Itkin's data runs together with the "see" entry before them (pp. 182-183): id -> number of the paragraph -> their headwords
KILAYIM = 'Traktat Kelim">MKilaj', 'Traktat Kilajim">MKilaj'                 # the book's errata: MKilajim for MKelim (n1373)
INNER = {"n2189-31": {1: ["גפא", "גפה"]}, "n2189-32": {1: ["גפס"]}, "n2189-34": {1: ["גץ"], 3: ["גצרא", "גצטרא"]}, "n2189-37": {1: ["גרגים"]}}


class Reader:
    def __init__(self, entries: Path, fixes: Path = F.FILE):
        self.entries = entries
        self.plan = data("plan.json")["pages"]
        self.recs = C.load_all()
        self.place = {r["id"]: i for i, r in enumerate(self.recs)}
        self.done = [p for p in self.plan if all((entries / p["key"] / f"{n}.json").exists() for n in ("de", "en"))]
        self.page_of = {r["id"]: p["key"] for p in self.done for r in self.of(p)}
        self.heads = {}                             # id -> headwords as shown (build)
        self.at, now = {}, 1                        # id of a paragraph -> the printed page on which it begins
        for p in (p for r in self.recs for p in r["paras"]):
            self.at[p["id"]] = now = max(now, STARTS[p["id"]].get(0, 0))
            now = max([now, *STARTS[p["id"]].values()])
        self.fixes = F.load(fixes)
        self.correct()
        # An addendum of pp. 594-615 with a headword of its own stands under the entry to which it belongs; the page "Addenda" keeps the others.
        self.under = dict(x.split("\t") for x in (C.ROOT / "data" / "addenda-entries.tsv").read_text("utf-8").split("\n") if x)
        self.under = {a: e for a, e in self.under.items() if a in self.page_of and e in self.page_of}
        for a, e in self.under.items():
            self.fixes[a].append({"id": a, "field": "addendum", "new": e, "whole": True})
            self.page_of[a] = self.page_of[e]
        self.verdicts = data("loew-verdicts.json")
        self.greek = collections.defaultdict(list)
        for w in data("index-greek.json"):
            for i in w["main"]:
                self.greek[i].append(w["word"])

    def correct(self) -> None:
        """The source fixes that need no translation: headwords, pages, words of the German with the links of the "see" words."""
        for i, fixes in self.fixes.items():
            r = self.recs[self.place[i]]
            for f in fixes:
                if f["field"] == "heads":
                    if r["heads"] != f["old"]:
                        raise SystemExit(f"source-fixes.json: {i}: the headwords are {r['heads']}")
                    r["heads"], p = f["new"], r["paras"][0]
                    for a, b in zip(f["old"], f["new"]) if len(f["old"]) == len(f["new"]) else []:
                        p["html"] = re.sub(rf"(<b>[^<]*){re.escape(a)}", lambda m, b=b: m[1] + b, p["html"], count=1)
                elif f["field"] == "page":
                    p = r["paras"][0]["id"]
                    if self.at[p] != f["new"]:
                        print(f"note: {i} begins on p. {f['new']} by source-fixes.json, on p. {self.at[p]} by pages.json")
                        self.at[p] = f["new"]
                elif m := re.fullmatch(r"ref r(\d+)( printed)?", f["field"]):
                    k = int(m[1]) - 1
                    hits = [p for p in r["paras"] if (E.para_refs(p)[k:k + 1] or [["", ""]])[0][0 if m[2] else 1] == f["old"]]
                    if f.get("in"):                                                     # "in": German words of the one paragraph that is meant
                        hits = [p for p in hits if f["in"] in C.plain(p["html"])]
                    if len(hits) != 1 and not (hits and f.get("all")):                   # "all": the same wrong address in several paragraphs
                        raise SystemExit(f"source-fixes.json: {i}: {f['field']} is not {f['old']!r} in data/source")
                    if m[2]:
                        got = E.para_refs({**hits[0], "html": whole_refs(hits[0]["html"])})[k][0]
                        if got != f["new"]:
                            raise SystemExit(f"source-fixes.json: {i}: {f['field']}: the build reads {got!r}, not {f['new']!r}")
                        continue
                    for p in hits:
                        n = itertools.count()
                        p["html"] = re.sub(r'(<a class="dsrc" data-sref=")([^"]*)', lambda x, n=n, k=k, f=f: x[1] + (
                            html.escape(f["new"]) if next(n) == k else x[2]), p["html"])
        def lead() -> None:
            for i, f in ((i, f) for i, x in self.fixes.items() for f in x if f["field"] == "to"):       # the entry of a "see" word
                hits = [x for x in self.recs[self.place[i]]["xref"] if f["old"] in (x["to"] or [x["q"]]) or f["old"] == x["q"]]
                if hits and not f["new"]:                                       # not a "see" word: the link goes out
                    r = self.recs[self.place[i]]
                    r["xref"] = [x for x in r["xref"] if x not in hits]
                    for p in r["paras"]:
                        for x in hits:
                            p["html"] = re.sub(rf'<a class="dref" data-q="{re.escape(x["q"])}"[^>]*>(.*?)</a>', r"\1", p["html"])
                    continue
                if not hits and any(x["to"] == [f["new"]] for x in self.recs[self.place[i]]["xref"]):
                    continue                                                    # a corrected word leads there by itself
                if not hits or f["new"] not in self.place:
                    raise SystemExit(f"source-fixes.json: {i}: no \"see\" word that leads to {f['old']!r}, or no entry {f['new']!r}")
                for x in hits:
                    x["to"] = [f["new"]]
        for i, f in ((i, f) for i, x in self.fixes.items() for f in x if f["field"] in ("text", "target", "transcription")):
            r = self.recs[self.place[i]]
            hits = [p for p in r["paras"] if f["old"] in C.plain(p["html"])]
            if not hits:
                raise SystemExit(f"source-fixes.json: {i}: {f['old']!r} is not in data/source")
            p = hits[0]
            a, _, b = C.plain(p["html"]).rpartition(f["old"]) if f["field"] == "target" else C.plain(p["html"]).partition(f["old"])
            p["html"] = patch(p["html"], html.escape(a + f["new"] + b, quote=False))
            for a, b in zip(re.findall(C.WORD, f["old"]), re.findall(C.WORD, f["new"])):
                p["html"] = p["html"].replace(f'data-q="{a}"', f'data-q="{b}"')
                for x in (x for x in r["xref"] if a != b and x["q"] == a):       # the link goes to the entry that has the corrected word
                    x["q"] = b
                    x["to"] = ([t for t in x["to"] if b in self.recs[self.place[t]]["heads"]]
                               or [y["id"] for y in self.recs if y["kind"] != "xref" and b in y["heads"]] or x["to"])
        for p in self.plan:                                                   # the first and the last headword in the title of a page
            for f in (f for r in self.of(p) for f in self.fixes.get(r["id"], []) if f["field"] == "heads"):
                for w in ("from", "to"):
                    if p[w] == re.sub(r"[\[\]]", "", f["old"][0]):
                        p[w] = re.sub(r"[\[\]]", "", f["new"][0])
        lead()

    def paragraphs(self, page: dict, link, moved: bool = True) -> dict[str, list[dict]]:
        """id of an entry -> its paragraphs {"de", "en", "at", "addendum"}, with the paragraph breaks and the addenda of source-fixes.json."""
        out, k, gone = {}, 0, {}                                              # gone: addenda that belong to another page
        text = {}
        for name in ("de", "en"):
            text[name] = collections.defaultdict(list)                        # a paragraph that a translator cut is one again
            for b in json.loads((self.entries / page["key"] / f"{name}.json").read_text("utf-8"))["main"]:
                text[name][b["para"]].append(b["text"])
        for r in (r for r in self.of(page) if r["kind"] != "xref"):
            breaks = [f for f in self.fixes.get(r["id"], []) if f["field"] == "paragraph"]
            parts = out[r["id"]] = []
            done = set()
            for p in r["paras"]:
                k += 1
                if not text["de"][k] or not text["en"][k]:
                    raise SystemExit(f"{page['key']}: paragraph {k} ({p['id']}) is missing in data/entries")
                de, en = " ".join(text["de"][k]), " ".join(text["en"][k])
                if p is r["paras"][0]:                                         # the piece can still have the headword that source-fixes.json corrects
                    for x, y in ((x, y) for f in self.fixes.get(r["id"], []) if f["field"] == "heads" and len(f["old"]) == len(f["new"])
                                 for x, y in zip(f["old"], f["new"])):
                        de = re.sub(rf"(<b>[^<]*){re.escape(x)}(?=[^<]*</b>)", lambda m, y=y: m[1] + y, de, count=1)
                de = patch(with_marks(p), de)
                if p is r["paras"][0]:
                    r["heads"] = corrected_heads(r, de)
                    r["paras"][0] = p = {**p, "html": MARKS.sub("", de)}      # {t} and the number read the corrected paragraph
                    if len(r["heads"]) > 1:                                    # the build writes both headwords
                        en = re.sub(rf"^and {re.escape(r['heads'][-1])},? ", "", en)
                    first = en
                for j, f in enumerate(breaks):
                    if "⏎" in f["new"] and F.bare(f["old"]) in F.bare(C.plain(MARKS.sub("", de))):
                        if en.count(f.get("en", "\0")) != 1:
                            raise SystemExit(f"source-fixes.json: {r['id']}: the English of the new paragraph is not there: {f.get('en')!r}; "
                                             "run scripts/source_fixes.py again")
                        de, en = F.put_break(de, f["old"]), en.replace(f["en"], F.BREAK + f["en"])
                        done.add(j)
                en = english(en, r, {**p, "html": MARKS.sub("", de)}, link)
                a, b = F.cut(de), F.cut(en)
                at = self.at[p["id"]]
                for x, y in zip(a, b, strict=True):
                    parts.append({"de": x, "en": y, "at": at, "addendum": p["part"] == "addendum"})
                    at = max([at, *(ord(c) - PAGE_MARK for c in MARKS.findall(x))])
            for j, f in enumerate(breaks):
                if "⏎" in f["old"]:
                    a, b = (letters(x) for x in f["old"].split("⏎"))
                    seen = [letters(C.plain(MARKS.sub("", q["de"]))) for q in parts]
                    foreign = [letters(g["begins"]) for g in self.fixes[r["id"]] if g["field"] == "addendum" and g.get("begins")]
                    for n in range(len(parts) - 1):
                        m = n + 2 if n + 2 < len(parts) and any(seen[n + 1].startswith(g) for g in foreign) else n + 1     # over a footnote of another entry
                        if seen[n].endswith(a) and seen[m].startswith(b):
                            last = max([parts[n]["at"], *(ord(c) - PAGE_MARK for c in MARKS.findall(parts[n]["de"]))])
                            mark = chr(PAGE_MARK + parts[m]["at"]) if parts[m]["at"] > last else ""      # the printed page begins at the join
                            parts[n:m + 1] = [{**parts[n], "de": f"{parts[n]['de']} {mark}{parts[m]['de']}", "en": f"{parts[n]['en']} {parts[m]['en']}"}, *parts[n + 1:m]]
                            done.add(j)
                            break
            if len(done) != len(breaks):
                raise SystemExit(f"source-fixes.json: {r['id']}: no place for {[f['old'] for j, f in enumerate(breaks) if j not in done]}")
            parts[0]["en"] = headline(r, r["heads"], first) + parts[0]["en"]
        if k != max(text["de"]):
            raise SystemExit(f"{page['key']}: data/entries has {max(text['de'])} paragraphs, data/source {k}")
        for i, f in ((i, f) for i in list(out) for f in self.fixes.get(i, []) if f["field"] == "addendum"):
            if f["new"] not in self.place or self.recs[self.place[f["new"]]]["kind"] == "xref":
                raise SystemExit(f"source-fixes.json: {i}: the addendum goes to {f['new']}, which is not a full entry")
            if f["new"] not in self.page_of:
                continue                                                       # that page is not translated yet: it stays here until then
            begins = letters(f.get("begins", ""))
            if f.get("whole"):
                r = self.recs[self.place[i]]
                notes = {n["id"]: n["text"] for n in json.loads((self.entries / page["key"] / "en.json").read_text("utf-8")).get("trans_notes", [])}
                out[i][0] = {**out[i][0], "de": f"<b>Nachtrag:</b> {out[i][0]['de']}", "en": f"<b>Addendum:</b> {out[i][0]['en']}", "anchor": r["anchor"]}
                out[i] = [{**x, "de": MARKS.sub("", x["de"]), "addendum": True, "r": r, "notes": {n: notes[n] for n in re.findall(r'id="tnr-([a-z]+)"', x["en"])}} for x in out[i]]
            move = [x for x in out[i] if (x["addendum"] or begins and x is not out[i][0]) and letters(C.plain(MARKS.sub("", x["de"]))).removeprefix("Nachtrag").startswith(begins)]
            if not move:
                raise SystemExit(f"source-fixes.json: {i}: no addendum begins with {f.get('begins')!r}")
            out[i] = [x for x in out[i] if x not in move]
            move = [{**x, "moved": True} for x in move]                        # its own page mark would stand before the marks of its new place
            if f["new"] in out:
                out[f["new"]] += move
            else:
                gone.setdefault(f["new"], []).extend(move)
        if not moved:
            return {f"to {i}": x for i, x in gone.items()}
        for other in (p for p in self.done if p is not page and any(f["field"] == "addendum" and f["new"] in out for r in self.of(p) for f in self.fixes.get(r["id"], []))):
            for i, parts in self.paragraphs(other, link, moved=False).items():      # with the links of this page
                if i.startswith("to ") and i[3:] in out:
                    out[i[3:]] += parts
        return out

    def of(self, page: dict) -> list[dict]:
        return self.recs[self.place[page["first"]]:self.place[page["last"]] + 1]

    def link(self, here: str):
        """A "see" word -> a link to its entry, if that is on a finished page; else the word with its place in the print."""
        def one(r: dict, q: str, inner: str) -> str:
            to = [self.recs[self.place[i]] for x in r["xref"] if x["q"] == q for i in x["to"]]
            for x in to:
                if x["id"] in self.page_of:
                    file = self.page_of[x["id"]]
                    return f'<a class="see" href="{"" if file == here else file + ".html"}#{x["anchor"]}">{inner}</a>'
            if to:
                return f'<span class="see off" title="p. {self.at[to[0]["paras"][0]["id"]]} of the print; not translated yet">{inner}</span>'
            return inner
        return one

    def build(self, page: dict, out: Path) -> None:
        key, link = page["key"], self.link(page["key"])
        trans = json.loads((self.entries / key / "en.json").read_text("utf-8")).get("trans_notes", [])
        parts = self.paragraphs(page, link)
        rows, contents, shown, n = [], [], 0, 0

        def cell(t: str, at: int) -> str:
            """Page marks: at the top of the page, and where a printed page begins with this paragraph."""
            nonlocal shown
            if at > shown:
                t = chr(PAGE_MARK + at) + t
            shown = max([shown, *(ord(c) - PAGE_MARK for c in MARKS.findall(t))])
            return t

        def row(cls: str, head: str, at: int, left: str, right: str) -> str:
            nonlocal n
            n += 1
            return (f'<div class="row {cls}" id="u{n}" data-label="{html.escape(head)}, p. {at}"><a class="ln" href="#u{n}">{n}</a>'
                    f'<p class="he src" lang="de" dir="ltr">{left}</p><p class="en" lang="en">{right}</p></div>\n')
        for r in self.of(page):
            heads = self.heads[r["id"]] = r["heads"]
            if r["id"] in self.under:
                continue
            rows.append(f'<a class="anc" id="{r["anchor"]}" aria-hidden="true"></a>')
            if r["kind"] == "xref":
                words, at = see(r, link), self.at[r["paras"][0]["id"]]
                rows.append(row("xref", heads[0], at, german(cell(with_marks(r["paras"][0]), at), r, link), headline({**r, "hom": None}, heads, words) + words))
                continue
            contents.append(f'<a href="#{r["anchor"]}">{he(heads[0])}</a>')
            for j, x in enumerate(parts[r["id"]]):
                if x.get("anchor"):
                    rows.append(f'<a class="anc" id="{x["anchor"]}" aria-hidden="true"></a>')
                for old, text in x.get("notes", {}).items():                   # the note of an addendum goes with it
                    new = chr(ord("a") + len(trans))
                    trans = [*trans, {"id": new, "text": text}]
                    x["en"] = re.sub(rf'(#tn-|id="tnr-|note |">){old}(?=["<])', rf"\g<1>{new}", x["en"])
                if inner := INNER.get(r["id"], {}).get(j):
                    rows.append(f'<a class="anc" id="{r["anchor"]}-{j}" aria-hidden="true"></a>')
                    contents.append(f'<a href="#{r["anchor"]}-{j}">{he(inner[0])}</a>')
                    x["de"] = re.sub(rf"({C.WORD})", r"<b>\1</b>", x["de"], count=1)
                    x["en"] = re.sub(rf"(<[^>]+>)?({C.WORD})(</[^>]+>)?", lambda m: f'<b class="hw">{he(inner[0])}</b>', x["en"], count=1)
                at = shown if x.get("moved") and shown else x["at"]
                rows.append(row("sub" if j and not inner else "entry", (inner or heads)[0], at, german(cell(x["de"], at), x.get("r", r), link),
                                ("" if j else V.label(self.verdicts.get(r["id"], []))) + x["en"]))
        trans = [n for n in trans if page["file"][3:] != C.ADDENDA or any(f'id="tnr-{n["id"]}"' in x for x in rows)]      # its other notes went with their addenda
        notes = "".join(f'<li id="tn-{t["id"]}"><span class="tn-lbl">{t["id"]}.</span> {translit.mark_html(S.hebrew(inline(t["text"])))} '
                        f'<a class="fnback" href="#tnr-{t["id"]}" aria-label="Back to the text">↩</a></li>\n' for t in trans)
        notes = f'<section class="trans-notes"><h2 class="fnhead">Translator’s notes</h2>\n<ol class="tn-list">\n{notes}</ol></section>\n' if notes else ""
        names = {p["key"]: title(p) for p in self.done}
        pager = oslib.pager(list(names), key, lambda x: x + ".html", names.get)
        span = f"{page['from']} – {page['to']}"
        lede, scans = NOTICE, ""
        if page["file"].endswith(C.ADDENDA):
            left = [self.heads[r["id"]][0] for r in self.of(page) if r["id"] not in self.under]
            span = f"{left[0]} – {left[-1]}"
            lede += " Most of the addenda of pp. 594–615 stand under the entries to which they belong. This page has the new words, and the headwords that point to an entry."
            a, b = map(int, self.span(page).split("–"))                        # the pages whose addenda all stand under their entries, too
            scans = f'<p>The scan of the addenda: {" ".join(S.scan_mark(n) for n in range(a, b + 1))}</p>\n'
        write(out / f"{key}.html", f"{title(page)}: {span} — Krauss, Lehnwörter",
              head_of(title(page), f"{title(page)}: {he(span)}", f"{GERMAN}, Teil II, S. {self.span(page)}", pager) + f"""<p class="lede">{lede}</p>
<p class="contents">{" · ".join(contents)}</p>
{scans}<div class="blk">
{"".join(rows)}</div>
{notes}<p class="source-attrib">German text: {ITKIN}. Scan: <a href="{S.SCAN["item"]}">Internet Archive</a>. English: Open Seforim, CC BY-SA 4.0.</p>
</main>
<footer><nav class="crumb foot" aria-label="Letters"><span><a href="index.html">All letters</a> · <a href="headwords.html">Headwords</a> · <a href="abbreviations.html">Abbreviations</a></span>{pager}</nav></footer>
""")
        print(f"wrote {key}.html: {len(contents)} entries, {n} rows, {len(trans)} notes")

    def span(self, page: dict) -> str:
        """The printed pages, by the page marks: "239–244"."""
        paras = [p["id"] for r in self.of(page) for p in r["paras"]]
        a, b = self.at[paras[0]], max([self.at[paras[-1]], *STARTS[paras[-1]].values()])
        return f"{a}–{b}" if a != b else str(a)

    def percent(self) -> int:
        return round(100 * sum(p["words"] for p in self.done) / sum(p["words"] for p in self.plan))

    def index(self, out: Path) -> None:
        groups, ready = [], {p["key"] for p in self.done}
        whole = len(self.done) == len(self.plan)
        for file in dict.fromkeys(p["file"] for p in self.plan):
            pages = [p for p in self.plan if p["file"] == file]
            letter, name = LETTER[file.split("-", 1)[1]]
            items = [{"href": p["key"] + ".html" if p["key"] in ready else "", "n": p["page"],
                      "title": f'{he(p["from"] + " – " + p["to"])} <span class="cnt">{p["entries"]} entries, pp. {self.span(p)}</span>'} for p in pages]
            got = sum(p["key"] in ready for p in pages)
            desc = f"{sum(p['entries'] for p in pages):,} entries · {len(pages)} page{'s' if len(pages) > 1 else ''}"
            desc += "" if not got or whole else " · translated" if got == len(pages) else f" · {got} translated"
            groups.append({"title": f"{letter} {name}".strip(), "desc": desc, "open": bool(got), "sections": [{"items": items}]})
        note = f"{len(self.done)} of {len(self.plan)} pages are translated. "
        note += f"About {self.percent()}% of the work is done, counted in words." if self.done else ""
        if whole:
            note = "The whole dictionary is translated: the 22 letters and the addenda."
        extras = [("headwords.html", "Headwords" if whole else "Headwords of the translated pages"), ("loew-verdicts.html", "Löw’s verdicts")] if self.done else []
        contents = toc.render(groups, extras=("Indexes", extras + [("abbreviations.html", "Abbreviations")]), note=note)
        contents = re.sub(r'<a href="">(.*?)</a>', r'<span class="todo">\1</span>', contents)       # not translated: no link
        about = '<p class="about-link"><a href="background.html">Background for the reader →</a> · <a href="loew-verdicts.html">Löw’s verdicts on the words →</a></p>\n' if (C.ROOT / "BACKGROUND.md").exists() else ""
        write(out / "index.html", "Samuel Krauss, Greek and Latin Loanwords: German and English", f"""<header class="home">
<h1>Greek and Latin Loanwords in the Talmud, Midrash and Targum</h1>
<p class="title-he src" lang="de">{GERMAN}</p>
<p class="sub">Samuel Krauss, with notes by Immanuel Löw · Part II, the dictionary (Berlin, 1899)</p>
</header>
<article>
<p>A dictionary of the Greek and Latin words in rabbinic literature, in the order of the Hebrew alphabet: {sum(p["entries"] for p in self.plan):,} entries
with their forms, sources and etymologies, and {sum(p["see"] for p in self.plan):,} cross-references. The German text stands beside an English translation.</p>
{about}{contents}
<p class="source-attrib">Scan: <a href="{S.SCAN["item"]}">Internet Archive</a>. German text: {ITKIN}.</p>
</article>
""")

    def headwords(self, out: Path) -> None:
        items, link = [], self.link("")
        for r in (r for p in self.done for r in self.of(p)):
            if r["kind"] == "xref":
                more = [see(r, link).rstrip(".")]
            else:
                tr = E.transcription(r)
                more = ([r["hom"]] if r["hom"] else []) + ([f"<i>{html.escape(tr[1])}</i>"] if tr else [])
                more = [" ".join(more)] + [f'<span lang="el">{html.escape(w)}</span>' for w in self.greek.get(r["id"], [])]
            heads = self.heads[r["id"]]
            got = V.classes(self.verdicts.get(r["id"], []))
            mark = "" if r["kind"] == "xref" else f' data-v="{" ".join(got) or "none"}"'
            more += [f'<span class="lw">Löw: {" / ".join(V.CLASS[c][0].lower() for c in got)}</span>'] if got else []
            items.append((C.norm(heads[0]), len(items), f'<li{mark}><a href="{self.page_of[r["id"]]}.html#{r["anchor"]}">{", ".join(map(he, heads))}</a> '
                                                        f'{" · ".join(filter(None, more))}</li>'))
            for j, words in INNER.get(r["id"], {}).items():
                items.append((C.norm(words[0]), len(items), f'<li data-v="none"><a href="{self.page_of[r["id"]]}.html#{r["anchor"]}-{j}">{", ".join(map(he, words))}</a></li>'))
        write(out / "headwords.html", "Headwords — Krauss, Lehnwörter", head_of("Headwords", "Headwords", "Stichwörter") + f"""<p class="lede">The {len(items):,} headwords{" of the translated pages" if len(self.done) < len(self.plan) else ""}, with Krauss’s transcription and the Greek word.</p>
<p class="hw-find"><label>Find: <input id="hw-find" type="search" autocomplete="off" spellcheck="false" placeholder="זוג, zug or ζυγόν" dir="auto"></label>
<label>Löw’s verdict: <select id="hw-v">{V.options()}</select></label> <span id="hw-count" role="status"></span></p>
<ul class="hw-list">
{chr(10).join(x[2] for x in sorted(items))}
</ul>
</main>
{FILTER}""")

    def loew(self, out: Path) -> None:
        """The page of Löw's verdicts: the signs, the numbers, and the words that he does not accept, letter by letter."""
        done = [(r, self.verdicts.get(r["id"], []), p) for p in self.done for r in self.of(p) if r["kind"] == "entry"]
        with_one = sum(bool(V.classes(v)) for _, v, _ in done)
        rows = "".join(f'<tr><td><span class="lv lv-{c}">{name}</span></td><td>{mean[0].upper() + mean[1:]}.</td>'
                       f'<td class="num"><a href="headwords.html?v={c}">{sum(c in V.classes(v) for _, v, _ in done):,}</a></td></tr>\n' for c, (name, mean) in V.CLASS.items())
        parts = []
        for file in dict.fromkeys(p["file"] for p in self.done):
            letter, name = LETTER[file.split("-", 1)[1]]
            of = [(r, v) for r, v, p in done if p["file"] == file]
            for c in ("o", "impr"):
                li = [(r, [x for x in v if V.cls(x["verdict"]) == c]) for r, v in of]
                li = [(r, v) for r, v in li if v]
                parts.append((f"{letter} {name}".strip(), c, "".join(
                    f'<li><a href="{self.page_of[r["id"]]}.html#{r["anchor"]}">{he(self.heads[r["id"]][0])}</a> '
                    + ", ".join(dict.fromkeys(html.escape(V.latin(x["word"])) for x in v)) + "</li>\n" for r, v in li), len(li), len(of)))
        lists = ""
        for title_ in dict.fromkeys(x[0] for x in parts):
            a, b = (x for x in parts if x[0] == title_)
            lists += (f'<details class="lwl"><summary>{title_} <span class="cnt">{a[3]} false, {b[3]} improbable, of {a[4]} entries</span></summary>\n'
                      + "".join(f"<h3>{V.CLASS[c][0]}</h3>\n<ul class=\"hw-list\">\n{li}</ul>\n" for _, c, li, n, _ in (a, b) if n) + "</details>\n")
        write(out / "loew-verdicts.html", "Löw’s verdicts — Krauss, Lehnwörter", head_of("Löw’s verdicts", "Löw’s verdicts", "Löws Wortregister") + f"""<p class="lede">Immanuel Löw made the word index
of the dictionary (pp. 655–684) and gave most of the Greek and Latin words a verdict. He accepts nearly 1,160 loanwords and about 295 foreign words, and
says that for about 800 words he cannot share Krauss’s opinion.</p>
<p>The scan of the index: {" ".join(S.scan_mark(n) for n in range(655, 685))}</p>
<p>Each entry shows his verdict as a label above the English. Tap the label to see what it means, where the word occurs, and the pages of the dictionary. The index is arranged by
Greek and Latin words. When Löw judges a word that is not the source word of the entry, the label names the word. {with_one:,} of the {len(done):,}
entries have a label. An entry has none when Löw gives the word no sign, as with many names, or when his line could not be tied to one entry.</p>
<table class="abbr"><thead><tr><th>Verdict</th><th>Meaning</th><th class="num">Entries</th></tr></thead><tbody>
{rows}</tbody></table>
<h2>Abbreviations of the index</h2>
<p>The index itself has only signs: “εὐγενής 1. 21. 223 Lds” is a word of pp. 1, 21 and 223, a loanword (L), found in the Midrash (d) and in Syriac (s).
The labels write them out.</p>
<table class="abbr"><thead><tr><th>Sign</th><th>Meaning</th></tr></thead><tbody>
{V.key()}</tbody></table>
<h2>The words that Löw rejects</h2>
<p>By letter, with the Greek or Latin word. For the other verdicts choose one in the <a href="headwords.html">list of headwords</a>.</p>
{lists}</main>
""")

    def abbreviations(self, out: Path) -> None:
        found = collections.defaultdict(collections.Counter)
        for p in (p for r in self.recs for p in r["paras"]):
            for t, a in re.findall(r'<abbr class="gab" data-t="([^"]*)">(.*?)</abbr>', p["html"].replace(*KILAYIM)):
                found[C.plain(a)][html.unescape(t)] += 1
        forms = collections.defaultdict(collections.Counter)                  # one line for each meaning: "Ex r c.", "Ex. r." and "Ex r c. 1, 17" are one
        for a, c in found.items():
            short = re.sub(r"(\s+\d[\d,.\s]*|\s+[\u0590-\u05ff].*)$", "", a.strip()).strip()
            if re.search(r"\w", short):
                forms[c.most_common(1)[0][0].replace(" (Midrasch Rabba)", "")][short] += sum(c.values())
        rows = []
        for m, c in sorted(forms.items(), key=lambda x: (x[1].most_common(1)[0][0].casefold(), x[0])):
            names = [a for a, _ in c.most_common()]
            names = [a for k, a in enumerate(names) if a.replace(".", "") not in [b.replace(".", "") for b in names[:k]]]      # "Ex. r c." is no other form than "Ex r c."
            m += "; before “der” or “d.”: Bacher, Die Agada der …" if names[0] == "Ag." else ""
            rows.append(f'<tr><td lang="de">{", ".join(S.hebrew(html.escape(a)) for a in names)}</td><td lang="de">{S.hebrew(html.escape(m))}</td><td class="num">{sum(c.values()):,}</td></tr>')
        write(out / "abbreviations.html", "Abbreviations — Krauss, Lehnwörter", head_of("Abbreviations", "Abbreviations", "Abkürzungen") + f"""<p class="lede">The {len(rows)} abbreviations of the German dictionary, with Itkin’s explanations, in German, and the number of places. In the German
text, point at an abbreviation to see its explanation. The English writes them out.</p>
<table class="abbr"><thead><tr><th>Abbreviation</th><th>Explanation</th><th class="num">Places</th></tr></thead><tbody>
{chr(10).join(rows)}
</tbody></table>
</main>
""")

    def work(self, out: Path) -> None:
        letters = [LETTER[f.split("-", 1)[1]][0] or "addenda" for f in dict.fromkeys(p["file"] for p in self.done)]
        which = f"letter{'s' if len(letters) > 1 else ''} {', '.join(letters)} " if letters else ""
        w = {"schema": 1, "slug": SLUG, "order": 71, "kind": "translation", "source_lang": "de",
             "title": f"Samuel Krauss, *{GERMAN}*", "short_title": "*Lehnwörter*", "author": "Samuel Krauss (1866–1948)",
             "status_label": f"In progress · {which}({len(self.done)} of {len(self.plan)} pages)" if len(self.done) < len(self.plan) else "Complete · part II, the dictionary (22 letters and the addenda)"}
        if self.done:
            w |= {"start": self.done[0]["key"] + ".html", "start_label": title(self.done[0])}
        w |= {"summary": "Krauss's dictionary of the Greek and Latin words in the Talmud, Midrash and Targum (Berlin, 1899), with the notes of Immanuel Löw: "
                         "the German text beside an English translation, with links to the sources.",
              "base_edition": {"label": "Part II, Berlin 1899; scan: Internet Archive", "scan_url": S.SCAN["item"], "scan_rights": {"name": "public domain"}},
              "method": "German text from Igor Mendel Itkin (ed.), Samuel Krauss – digital edition (version 1.3.0, 2026, DOI 10.5281/zenodo.24724901, CC BY 4.0), compared "
                        "with the scan and corrected; English translation with AI models.",
              "cite": f"Samuel Krauss, *{GERMAN}*, German text with English translation, ed. Ezra Brand. Open Seforim",
              "url": f"https://openseforim.org/{SLUG}/", "repo": f"https://github.com/openseforim/{SLUG}", "doi": "10.5281/zenodo.25715880",
              "licence": {"name": "CC BY-SA 4.0 (texts and translations); code: MIT", "url": "https://creativecommons.org/licenses/by-sa/4.0/"}}
        oslib.work_json(out, w)


# the filter of headwords.html: Hebrew without points, Latin and Greek without accents
FILTER = """<script>
(function () {
  var box = document.getElementById('hw-find'), sel = document.getElementById('hw-v'), count = document.getElementById('hw-count');
  function norm(s) { return s.normalize('NFKD').replace(/[\\u0300-\\u036f\\u0591-\\u05c7'’ʿʾ\\-]/g, '').toLowerCase().trim(); }
  var items = Array.prototype.map.call(document.querySelectorAll('.hw-list li'), function (li) { return [li, norm(li.textContent)]; });
  function run() {
    var q = norm(box.value), v = sel.value, n = 0;
    items.forEach(function (p) {
      var ok = (!q || p[1].indexOf(q) >= 0) && (!v || (' ' + (p[0].getAttribute('data-v') || '') + ' ').indexOf(' ' + v + ' ') >= 0);
      p[0].hidden = !ok; if (ok) n++;
    });
    count.textContent = q || v ? n + (n === 1 ? ' headword' : ' headwords') : '';
  }
  box.addEventListener('input', run);
  sel.addEventListener('change', run);
  sel.value = new URLSearchParams(location.search).get("v") || "";
  run();
})();
</script>
"""


def arg(name: str, default: Path) -> Path:
    return Path(sys.argv[sys.argv.index(name) + 1]).resolve() if name in sys.argv else default


def main() -> None:
    docs = C.ROOT / "docs"
    out = arg("--out", docs)
    out.mkdir(parents=True, exist_ok=True)
    b = Reader(arg("--entries", C.ROOT / "data" / "entries"), arg("--fixes", F.FILE))
    for p in b.done:
        b.build(p, out)
    b.index(out)
    if b.done:
        b.headwords(out)
        b.loew(out)
    b.abbreviations(out)
    oslib.background_page(C.ROOT, out, SimpleNamespace(SHORT="Krauss, Lehnwörter", SRC_NAME="German", TITLE_HE=GERMAN))
    b.work(out)
    lost = [n for n in sorted(S.USED) if not (docs / "scans" / f"p{n:03d}.jpg").exists()]
    if lost:
        raise SystemExit(f"no scan image in docs/scans for pp. {lost} (README, \"Build and publish\")")
    print(f"{len(b.done)} of {len(b.plan)} pages, {b.percent()}% of the words")
    if out == docs:
        sample = docs / "sample.html"               # the preview of the layout is not a page of the reader: it stays as it is
        old = sample.read_bytes() if sample.exists() else None
        oslib.postbuild(SLUG, docs)
        if old is not None:
            sample.write_bytes(old)


if __name__ == "__main__":
    main()
