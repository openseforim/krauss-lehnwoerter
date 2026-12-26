"""Tests of the site build: reference tokens, Löw's notes, corrections in the German, and a whole build from made-up entries.

  py -3.13 tests/test_build.py                 # everything, in a temporary folder
  py -3.13 tests/test_build.py --demo DIR      # keep the made-up entries (DIR/entries) and their pages (DIR/docs), to look at"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_site as B  # noqa: E402
import common as C  # noqa: E402
import english as E  # noqa: E402
import pieces  # noqa: E402
import source_fixes as F  # noqa: E402

RECS = {r["id"]: r for r in C.load_all()}


def no_link(r, q, inner):
    return inner


def test_references():
    assert E.reference("X, 1", "Mishnah Sanhedrin 10:1") == "Mishnah Sanhedrin 10:1"
    assert E.reference("X, 4", "Mishnah Sanhedrin 10:4", True) == "10:4"
    assert E.reference("9ᵃ", "Megillah 9a") == "Bavli Megillah 9a"
    assert E.reference("68ᵈ₄₇", "Jerusalem Talmud Taanit 4:5:7") == "Yerushalmi Taanit 68d, line 47"
    r = RECS["n2762"]
    p = r["paras"][0]
    t = B.english("in {r1} the word is a reading; Yerushalmi Berakhot 12d, line 76.", r, p, no_link)
    assert '<span class="cit"><a class="ref sef" href="https://www.sefaria.org/Megillah.9a?lang=bi">Bavli Megillah 9a</a></span>' in t, t
    assert '<span class="cit">Yerushalmi Berakhot 12d, line 76</span>' in t, t
    assert "cit" not in B.english("See {r1}; {r3}.", r, p, no_link)              # a line of nothing but references
    try:
        B.english("{r99}", r, p, no_link)
    except SystemExit:
        return
    raise AssertionError("a reference that is not there must stop the build")


def test_loew():
    assert pieces.loew_marks('a <span class="loew">[nein]</span> b') == "a [[nein]] b"
    assert B.inline("a [[No, *zythum* [beer].]] b") == 'a <span class="loew">[No, <i>zythum</i> [beer].]</span> b'
    assert B.inline(r"\*ζωμός & <x>") == "*ζωμός &amp; &lt;x&gt;"


def test_patch():
    s = '<b>אגוסטום</b>, <abbr class="gab" data-t="x">bMeg</abbr> [a &amp; b] c'
    assert B.patch(s, "<b>אגוסטום</b>, bMeg{r1} [[a & b]] c") == s
    assert B.patch(s, "<b>אגוסטוס</b>, bMeg{r1} [[a & bb]] c") == s.replace("טום", "טוס").replace("b]", "bb]")
    r = {"heads": ["אגוסטום"], "paras": [{"html": s}]}
    assert B.corrected_heads(r, s.replace("טום", "טוס")) == ["אגוסטוס"]


def test_see():
    def link(r, q, inner):
        return f"({q})"
    got = {i: B.see(RECS[i], link) for i in ("n2764", "n2781", "n2796", "n2789")}
    assert got == {"n2764": "see (זוג).", "n2781": "I. see (זום) and (זומן).", "n2796": "see (זונין) II.", "n2789": "see (זוני)."}, got
    for r in RECS.values():                          # no German word is left in any "see" entry
        if r["kind"] == "xref":
            assert not re.search(r"\b(?:s|u|siehe|hinter|unten)\b", C.plain(B.see(r, link))), r["id"]


def test_whole_refs():
    p = RECS["n2816"]["paras"][0]
    q = {**p, "html": B.whole_refs(p["html"])}
    assert E.para_refs(q)[:2] == [["Num r c. 2, 22", "Bamidbar Rabbah 2"], ["", ""]] and C.plain(q["html"]) == C.plain(p["html"])
    assert "Numbers Rabbah 2:22</a></span>: x" in B.english("{r1}{r2:s}: x word", RECS["n2816"], q, no_link)
    p = RECS["n2773"]["paras"][0]
    assert E.para_refs({**p, "html": B.whole_refs(p["html"])})[23] == ["1, 16", "Devarim Rabbah 1"]
    q = B.whole_refs(RECS["n2821"]["paras"][0]["html"])
    assert 'data-sref="Bereshit Rabbah 1">Gen r c. 1, 14</a></abbr>' in q


def test_breaks():
    h = B.F.put_break('a <span class="loew">[b <i>c</i></span> d <i>L. I</i>, 5.', "c")
    assert F.cut(h) == ['a <span class="loew">[b</span>', '<span class="loew"><i>c</i></span> d <i>L. I</i>, 5.'], F.cut(h)
    de, en = "x ζωή 388{r1}. Syr. ܙܘܡܐ 1101. [[nein.]]", "x, ζωή 388 {r1}. Syriac ܙܘܡܐ, Payne Smith 1101. [[No.]]"
    assert F.english_start(de, de.index("Syr."), en) == "Syriac ܙܘܡܐ, Payne"


def made_up(folder: Path, key: str) -> None:
    """Entries of the form that `pieces.py merge` writes; the "English" is the German text with its tokens."""
    src = pieces.source(key)
    de, en, notes = [], [], []
    for n, b in enumerate(src["main"], 1):
        head = {k: v for k, v in b.items() if k != "text"} | {"para": n}
        first = n == 1 or src["main"][n - 2]["id"] != b["id"]                  # the build writes the headword, not the translator
        t = (re.sub(r"^[*?]*<b>.*?</b>\s*(?:[IV]+\.\s*)?", "", b["text"]) if first else b["text"]).replace("*", r"\*")
        t = t.replace("<b>", "**").replace("</b>", "**")
        t = re.sub(r"(\{r\d+\})(?:,? ?\d+)(\{r\d+\})", r"\1\2", t)               # "2, 2{r1}2{r2}": one reference in two links
        if n in (2, 5):
            notes.append({"id": "ab"[len(notes)], "text": "A made-up note on *zythum* and זוג."})
            t += "{tn:%s}" % notes[-1]["id"]
        de.append({**head, "text": b["text"]})
        en.append({**head, "text": t})
    (folder / key).mkdir(parents=True, exist_ok=True)
    for name, d in (("de", {**src, "main": de}), ("en", {"main": en, "notes": [], "trans_notes": notes, "meta": src["meta"]})):
        (folder / key / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")


def build(folder: Path, fixes: tuple = ()) -> dict[str, str]:
    (folder / "fixes.json").write_text(json.dumps(fixes), encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "scripts/build_site.py"), "--entries", str(folder / "entries"), "--out", str(folder / "docs"),
                    "--fixes", str(folder / "fixes.json")], check=True)
    return {p.name: p.read_text("utf-8") for p in (folder / "docs").glob("*.html")}


FIXES = ({"id": "n2799", "field": "heads", "old": ["זוסטא"], "new": ["זוסטא", "זוסטה"]},
         {"id": "n2792", "field": "addendum", "old": "n2792", "new": "n2793"},
         {"id": "n2832", "field": "text", "old": "s. זיתום", "new": "s. זיתוס"},
         {"id": "n2765", "field": "target", "old": "זוגדם", "new": "זוגדס"},
         {"id": "n2773", "field": "ref r10", "old": "Jerusalem Talmud Kiddushin 3:9:3", "new": "Jerusalem Talmud Kiddushin 3:12:5"},
         {"id": "n2773", "field": "ref r24 printed", "old": "16", "new": "1, 16"},
         {"id": "n2800", "field": "paragraph", "old": "Jastrow 388ᵇ", "new": "⏎ Jastrow 388ᵇ", "en": "Jastrow 388ᵇ giebt"})


def test_pieces_applied():
    """Every translator's file of corrections (data/pieces, not in git) is in data/source-fixes.json: on 26-Dec-2026 eight of alef were not."""
    used = {f.get("piece") for f in json.loads((ROOT / "data/source-fixes.json").read_text("utf-8"))}
    lost = [p.name for p in (ROOT / "data/pieces").glob("*.source-fixes.json") if len(p.read_text("utf-8")) > 5 and p.name.split(".")[0] not in used]
    assert not lost, lost


def test_build(folder: Path):
    made_up(folder / "entries", "zayin-01")
    one = build(folder)
    assert 'class="see off"' in one["zayin-01.html"] and 'href="zayin-02.html' not in one["zayin-01.html"] + one["index.html"]   # no broken link
    made_up(folder / "entries", "zayin-02")
    both = build(folder)
    a, b = both["zayin-01.html"], both["zayin-02.html"]
    assert "Zayin, 1: <bdi" in a and 'href="zayin-02.html#' in a and 'href="zayin-01.html#' in b
    marks = [int(x) for x in re.findall(r'data-scan-label="Part II, p. (\d+)"', a + b)]
    assert marks == [239, 240, 241, 242, 243, 244, 244, 245, 246, 247, 248, 249], marks
    for page in (a, b):
        assert page.count('<p class="he src"') == page.count('<p class="en"') == len(re.findall(r'<div class="row ', page))
    b = build(folder, FIXES)
    assert "Kiddushin.3.12.5" in b["zayin-01.html"] and "Kiddushin.3.9.3" not in b["zayin-01.html"] and "Kiddushin.3.9.3" in both["zayin-01.html"]
    assert "זוגדס" in b["zayin-01.html"] and "זוגדס" not in both["zayin-01.html"]
    b = b["zayin-02.html"]
    assert "</bdi></b> I and <b" in b and 'data-label="זוסטא, p. 246"' in b and b.count('<div class="row ') == both["zayin-02.html"].count('<div class="row ') + 1
    order = [b.index(x) for x in ('id="zunin"', 'id="zunin-2"', "<b>Nachtrag:</b> Zu 3)", 'id="zuniruth"')]
    assert order == sorted(order), order                                          # the addendum of the first זונין stands under the second one
    work = json.loads((folder / "docs/work.json").read_text("utf-8"))
    assert work["status_label"] == "In progress · letter ז (2 of 85 pages)", work["status_label"]
    assert "About 2% of the work is done, counted in words." in both["index.html"]


if __name__ == "__main__":
    for f in (test_references, test_loew, test_patch, test_see, test_whole_refs, test_breaks, test_pieces_applied):
        f()
        print("ok", f.__name__, flush=True)
    if "--demo" in sys.argv:
        test_build(Path(sys.argv[sys.argv.index("--demo") + 1]))
    else:
        with tempfile.TemporaryDirectory() as d:
            test_build(Path(d))
    print("ok test_build")
