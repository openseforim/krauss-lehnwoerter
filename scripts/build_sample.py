"""The preview page data/sample/sample.html from data/sample/sample.json (German beside English). For the layout only; the real pages will
come from a build script of the same rules (DESIGN.md).

  py -3.13 scripts/build_sample.py      # writes data/sample/sample.html (and the scans of its pages, if they are missing) and checks it
  look at it: py -3.13 ..\\openseforim-site\\tools\\serve_reader.py krauss docs 8791 -> http://127.0.0.1:8791/krauss/sample.html"""
import html
import json
import re
import sys
from html.parser import HTMLParser

import common as C
import english as E
from oskit import translit
from oskit.oslib import HEAD_OWN_CSS

sys.stdout.reconfigure(encoding="utf-8")
HEB = re.compile(r"[\u0590-\u05ff][\u0590-\u05ff'׳״]*(?:(?: \.)* [\u05d0-\u05ff][\u0590-\u05ff'׳״]*)*")
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Syriac&family=Noto+Naskh+Arabic&display=swap">\n')
SCAN = json.loads((C.ROOT / "data/scan.json").read_text("utf-8"))
STARTS = {(x["para"], x["word"]): x for x in json.loads((C.ROOT / "data/pages.json").read_text("utf-8"))}
USED: set[int] = set()


def on_text(page: str, fn) -> str:
    """fn on the text between the tags."""
    return "".join(x if x.startswith("<") else fn(x) for x in re.split(r"(<[^>]+>)", page))


def hebrew(page: str) -> str:
    return on_text(page, lambda s: HEB.sub(lambda m: f'<bdi class="heb" lang="he" dir="rtl">{m.group(0)}</bdi>', s))


def scan_mark(page: int) -> str:
    USED.add(page)
    leaf = page + SCAN["offset"]
    return (f'<a class="scanlink" href="{SCAN["item"]}/page/n{leaf - 1}/mode/1up" data-scan-img="scans/p{page:03d}.jpg" '
            f'data-scan-label="Part II, p. {page}" title="Scan of p. {page}">p.&nbsp;{page}</a>')


def with_page_marks(page: str, para: str) -> str:
    """The mark of a page that starts inside the paragraph, before its first word (counted as in align_pages.py)."""
    marks = {w: x["page"] for (p, w), x in STARTS.items() if p == para and w}
    n, gap = 0, True

    def words(s):
        nonlocal n, gap
        out = []
        for piece in re.split(r"(\s+)", s):
            if not piece:
                continue
            if piece.isspace():
                gap = True
            elif gap:
                gap = False
                if n in marks:
                    out.append(scan_mark(marks[n]) + " ")
                n += 1
            out.append(piece)
        return "".join(out)
    return on_text(page, words)


def link(q: str, inner: str, rec: dict, where: dict) -> str:
    """A "see" word -> a link to its entry on this page, or a dotted word that names the entry."""
    for x in rec["xref"]:
        if x["q"] == q:
            for to in x["to"]:
                if to in where:
                    return f'<a class="see" href="#{where[to]}">{inner}</a>'
            if x["to"]:
                return f'<span class="see off" title="entry {x["to"][0]}: not in this sample">{inner}</span>'
    return inner


def german(p: dict, r: dict, where: dict, first: bool) -> str:
    """The German paragraph: Itkin's marks -> ours."""
    t = with_page_marks(p["html"], p["id"])
    t = re.sub(r'<a class="dref" data-q="([^"]*)">(.*?)</a>', lambda m: link(C.plain(m.group(2)), m.group(2), r, where), t)
    t = re.sub(r'<a class="dsrc" data-sref="([^"]*)">(.*?)</a>', lambda m: f'<a class="ref sef" href="{E.sefaria(m.group(1))}">{m.group(2)}</a>', t)
    t = re.sub(r'<abbr class="gab" data-t="([^"]*)">', r'<abbr title="\1">', t)
    t = t.replace("<b>", '<b class="hw">').replace('<b class="hw">Nachtrag', "<b>Nachtrag")
    if first and r["leaf"]:
        t = scan_mark(r["page"]) + " " + t
    return translit.mark_html(hebrew(t))


def english(text: str, rec: dict, p: dict | None, notes: dict, calls: list, where: dict) -> str:
    t = html.escape(text, quote=False)
    t = t.replace("[[", '<span class="loew">[').replace("]]", "]</span>").replace("\\*", "\u0001")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*(.+?)\*", r"<i>\1</i>", t).replace("\u0001", "*")
    if p:
        t = E.fill(t, rec, p)

    def call(m):
        kind, body = notes[m.group(1)]
        calls.append((kind, body))
        k = len(calls)
        if kind == "tn":
            return f'<sup class="tn" id="tnr-{k}"><a href="#tn-{k}">{k}</a></sup>'
        return f'<a class="warn" id="tnr-{k}" href="#tn-{k}" title="doubtful reading">⚠{k}</a>'
    t = hebrew(re.sub(r"\{n:(\w+)\}", call, t))
    for x in rec["xref"]:                      # the "see" words of the German are links in the English too
        word = f'<bdi class="heb" lang="he" dir="rtl">{x["q"]}</bdi>'
        t = t.replace(word, link(x["q"], word, rec, where), 1)
    return translit.mark_html(t)


def heads(r: dict) -> str:
    return " and ".join(f'<b class="hw"><bdi class="heb" lang="he" dir="rtl">{h}</bdi></b>' for h in r["heads"])


def beside(r: dict, links: dict) -> str:
    out = [f'<a href="/arukh/{u}"><i>Arukh</i>, <bdi class="heb" lang="he" dir="rtl">{h}</bdi></a>' for u, h, _ in links.get("arukh", [])]
    out += [f'<a href="/loew/{u}">Löw, <i>Flora</i>: {html.escape(t)}</a>' for u, t in links.get("loew", [])]
    return f'<p class="beside">The same word in: {" · ".join(out)}</p>\n' if out else ""


class Check(HTMLParser):
    """Every tag closed in order; ids unique; links inside the page have a target."""
    VOID = {"meta", "link", "br", "input", "img", "hr"}

    def __init__(self):
        super().__init__()
        self.open, self.ids, self.to, self.bad = [], [], [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in self.VOID:
            self.open.append(tag)
        if "id" in a:
            self.ids.append(a["id"])
        if a.get("href", "").startswith("#"):
            self.to.append(a["href"][1:])

    def handle_endtag(self, tag):
        if not self.open or self.open.pop() != tag:
            self.bad.append(f"</{tag}> at {self.getpos()}")


def scans() -> None:
    """The page images of the sample: 900 px wide, from the PDF of the scan."""
    out = C.ROOT / "docs" / "scans"
    need = [p for p in sorted(USED) if not (out / f"p{p:03d}.jpg").exists()]
    if need:
        import pymupdf
        doc = pymupdf.open(C.JUDAICA / "openseforim-scans/scans/krauss-lehnwoerter/griechischeundla01krau.pdf")
        out.mkdir(exist_ok=True)
        for p in need:
            pg = doc[p + SCAN["offset"] - 1]
            z = 900 / pg.rect.width
            pg.get_pixmap(matrix=pymupdf.Matrix(z, z)).save(out / f"p{p:03d}.jpg", jpg_quality=72)
    print(f"scans: pp. {sorted(USED)} ({len(need)} new)")


def main() -> None:
    recs = {r["id"]: r for r in C.load_all()}
    links = json.loads((C.ROOT / "data/links.json").read_text("utf-8"))
    sample = json.loads((C.ROOT / "data/sample/sample.json").read_text("utf-8"))["entries"]
    where = {e["id"]: recs[e["id"]]["anchor"] for e in sample}
    rows, calls, greek, contents = [], [], [], []
    n = n_see = 0
    for e in sample:
        r = recs[e["id"]]
        head = r["heads"][0]
        contents.append(f'<a href="#{r["anchor"]}"><bdi class="heb" lang="he" dir="rtl">{head}</bdi></a>')
        anc = f'<a class="anc" id="{r["anchor"]}" aria-hidden="true"></a>'
        if r["kind"] == "xref":                # written by the script: one short line, no translation
            n_see += 1
            n += 1
            to = ", ".join(link(x["q"], f'<bdi class="heb" lang="he" dir="rtl">{x["q"]}</bdi>', r, where) for x in r["xref"])
            rows.append(f'{anc}<div class="row xref" id="u{n}" data-label="{head}"><a class="ln" href="#u{n}">{n}</a>'
                        f'<p class="he src" lang="de" dir="ltr">{german(r["paras"][0], r, where, False)}</p><p class="en" lang="en">{heads(r)}: see {to}.</p></div>\n')
            continue
        body = []
        for k, p in enumerate(r["paras"]):
            n += 1
            en = english(e["paras"][p["id"]], r, p, e.get("notes", {}), calls, where)
            if k == 0:
                en = f"{heads(r)}{'.' if r['kind'] == 'letter' else ''} {en}"
            body.append(f'<div class="row {"sub" if k else "entry"}" id="u{n}" data-label="{head}, p. {r["page"]}"><a class="ln" href="#u{n}">{n}</a>'
                        f'<p class="he src" lang="de" dir="ltr">{german(p, r, where, not k)}</p><p class="en" lang="en">{en}</p></div>\n')
        rows.append(anc + "".join(body) + beside(r, links.get(r["id"], {})))
    index = json.loads((C.ROOT / "data/index-greek.json").read_text("utf-8"))
    for w in index:
        for i in w["main"]:
            if i in where:
                greek.append(f'<a href="#{where[i]}"><span lang="el">{w["word"]}</span></a>')
    notes = []
    for k, (kind, body) in enumerate(calls, 1):
        b = hebrew(re.sub(r"\*(.+?)\*", r"<i>\1</i>", html.escape(body, quote=False)))
        lab = "Translator’s note" if kind == "tn" else "⚠"
        notes.append(f'<li id="tn-{k}"><span class="{kind}-lbl">{k} {lab}</span> {translit.mark_html(b)} <a href="#tnr-{k}">↩</a></li>')
    page = HEAD_OWN_CSS.format(title="Sample entries — Krauss, Lehnwörter").replace("<script src", FONTS + "<script src", 1) + f"""<header class="chapter">
<nav class="crumb"><span><a href="/">Open Seforim</a> › Krauss, <i>Griechische und lateinische Lehnwörter</i> › Sample</span></nav>
<h1>Greek and Latin loanwords: sample entries</h1>
<p class="title-he src" lang="de">Samuel Krauss, Griechische und lateinische Lehnwörter im Talmud, Midrasch und Targum, Teil II (Berlin 1899)</p>
</header>
<main class="prose krauss">
<p class="lede">The etymologies are those of Krauss (1899) and of Immanuel Löw, whose notes stand in square brackets and <span class="loew">[in this color]</span>. Many are out of date; the page gives them as they were written.</p>
<p class="contents">{" · ".join(contents)}</p>
<div class="blk">
{"".join(rows)}</div>
<h2 class="fnhead">Greek words on this page</h2>
<p class="contents">{" · ".join(greek)}</p>
<section class="trans-notes"><h2 class="fnhead">Notes</h2>
<ol class="tn-list">{"".join(notes)}</ol></section>
<p class="source-attrib">German text: Igor Mendel Itkin (ed.), <i>Samuel Krauss – digital edition</i> (2026), <a href="https://doi.org/10.5281/zenodo.24465261">DOI 10.5281/zenodo.24465261</a>, CC BY 4.0. Scan: <a href="{SCAN["item"]}">Internet Archive</a>. English: Open Seforim, CC BY-SA 4.0.</p>
</main>
</body>
</html>
"""
    (C.ROOT / "docs").mkdir(exist_ok=True)
    (C.ROOT / "data/sample/sample.html").write_text(page, encoding="utf-8", newline="\n")
    scans()
    c = Check()
    c.feed(page)
    twice = {i for i in c.ids if c.ids.count(i) > 1}
    lost = [t for t in c.to if t and t not in c.ids]
    he, en = len(re.findall(r'<p class="he src"', page)), len(re.findall(r'<p class="en"', page))
    want = sum(len(recs[e["id"]]["paras"]) for e in sample)
    left = re.findall(r"\{[a-z]\w*[:}]|\[\[|\]\]", page)
    print(f"data/sample/sample.html: {len(sample)} entries ({n_see} 'see'), {n} rows, {he} German and {en} English cells, {len(calls)} notes, {len(greek)} Greek words")
    print(f"tags left open {c.open}, wrong order {c.bad}, ids twice {twice}, links with no target {lost}, marks left {left}")
    if c.open or c.bad or twice or lost or left or not he == en == n == want:
        raise SystemExit("the page is not right")


if __name__ == "__main__":
    main()
