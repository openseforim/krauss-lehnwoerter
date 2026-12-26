"""The indexes of the reader, made from the text: headwords, Greek words, Latin words. Writes data/index-heads.json,
data/index-greek.json and data/index-latin.json.

  py -3.13 scripts/word_index.py

Greek: every Greek word of two letters or more; "main" = the word that the entry gives as its source (the first Greek words of the
first paragraph, in Krauss's own text, before any reference). Latin: the words in italics that are neither Greek, nor Krauss's
transcription of the headword, nor a label of the grammar. Latin that Itkin's data does not have in italics is not found."""
import collections
import json
import re
import unicodedata

import common as C

GREEK = "\u0370-\u03ff\u1f00-\u1fff"
GWORD = re.compile(rf"[{GREEK}][{GREEK}\u0300-\u036f᾽’]*[{GREEK}]")
LABELS = set("""m f n pl sing adj adv verb pr n.pr aram hebr st emph cstr abs acc nom gen dat gent fem masc part inf conj tr etc nur ib
ibid sc scil sic resp opp var ms edd codd cod ed vgl lat gr syr arab palm subst dim imp perf pass act a b c d e g h i k l o p q r s t u
v x y z oder und auch von in zu der die das od l lies""".split())
SIGNS = re.compile(r"[ŝāēīōūăĕβγδφχθʒʿʾȧǭụị¹²³]")     # letters of Krauss's transcription
NOT_LATIN = re.compile(r"[ŝβγδφχθʒʿʾȧǭụịäöüßjkw¹²³ŏḥṣṭāēīōūăĕĭ]", re.I)


def gkey(w: str) -> str:
    """Greek without accents, for the order and the search."""
    s = "".join(c for c in unicodedata.normalize("NFD", w) if not unicodedata.combining(c)).lower()
    return s.replace("ϑ", "θ").replace("ϱ", "ρ").replace("ϰ", "κ").replace("ϲ", "σ").replace("ς", "σ").strip("᾽’")


def krauss_only(html: str) -> str:
    return re.sub(r'<span class="loew">.*?</span>', " ", html)


def main_greek(r: dict) -> list[str]:
    """The Greek words that Krauss puts behind the headword: up to the first reference."""
    head = krauss_only(r["paras"][0]["html"])
    head = re.split(r'<a class="dsrc"|<abbr class="gab" data-t="(?:Babyl|Jerus|Misch|Tosef|Genes|Levit|Pesik|Targ|Jalk|Tanch|Midr)', head)[0]
    head = re.sub(rf"[^\W{C.HEB}]*[A-Za-zāēīōūŝĕŏ][^\W{C.HEB}]*", " ", C.plain(head))     # β, φ, χ inside a transcription (βolrin)
    m = re.search(rf"[{GREEK}][{GREEK}\u0300-\u036f᾽’]+(?:[ =]*[{GREEK}\u0300-\u036f᾽’]+)*", head)
    first = m.group(0) if m else ""
    return [w for w in GWORD.findall(first) if len(w) > 1]


def latin(r: dict) -> list[str]:
    out = []
    for k, p in enumerate(r["paras"]):
        for j, m in enumerate(re.finditer(r"<i>(.*?)</i>", p["text"])):
            t = C.plain(m.group(1)).strip(" .,;:()[]*?=„“")
            if k == 0 and j == 0 and (SIGNS.search(t) or re.match(r"[a-z]+$", t) and not re.search(r"[=]\s*$", p["text"][:m.start()])):
                continue                    # the transcription of the headword
            for q in re.split(r"[,;=]", t):
                q = q.strip(" .*?()-")
                ws = q.split()
                if not ws or len(ws) > 3 or NOT_LATIN.search(q) or re.search(rf"[{GREEK}{C.HEB}\d]", q):
                    continue
                if all(w.strip(".,").lower() in LABELS for w in ws) or max(len(w) for w in ws) < 3:
                    continue
                out.append(" ".join(w for w in ws if w.strip(".").lower() not in LABELS))
    return [w for w in dict.fromkeys(out) if w]


def main() -> None:
    recs = C.load_all()
    page = {}
    plan = json.loads((C.ROOT / "data" / "plan.json").read_text(encoding="utf-8"))["pages"]
    ids = [r["id"] for r in recs]
    for p in plan:
        for i in ids[ids.index(p["first"]):ids.index(p["last"]) + 1]:
            page[i] = p["key"]
    where = lambda r: f"{page[r['id']]}.html#{r['anchor']}"
    heads = [[h, r["hom"] or "", where(r), r["kind"]] for r in recs for h in r["heads"]]

    greek = collections.defaultdict(lambda: {"forms": collections.Counter(), "main": [], "other": []})
    lat = collections.defaultdict(lambda: {"forms": collections.Counter(), "at": []})
    with_main = 0
    for r in recs:
        if r["kind"] == "entry":
            first = {gkey(w) for w in main_greek(r)}
            with_main += bool(first)
        else:
            first = set()
        for w in GWORD.findall(C.plain(" ".join(p["text"] for p in r["paras"]))):
            g = greek[gkey(w)]
            g["forms"][w] += 1
            slot = g["main" if gkey(w) in first else "other"]
            if r["id"] not in slot:
                slot.append(r["id"])
        for w in latin(r):
            x = lat[w.lower()]
            x["forms"][w] += 1
            if r["id"] not in x["at"]:
                x["at"].append(r["id"])
    g_out = [{"word": v["forms"].most_common(1)[0][0], "key": k, "main": v["main"], "other": v["other"]} for k, v in sorted(greek.items())]
    l_out = [{"word": v["forms"].most_common(1)[0][0], "at": v["at"]} for k, v in sorted(lat.items())]
    C.dump(C.ROOT / "data" / "index-heads.json", heads)
    C.dump(C.ROOT / "data" / "index-greek.json", g_out)
    C.dump(C.ROOT / "data" / "index-latin.json", l_out)
    n = sum(r["kind"] == "entry" for r in recs)
    print(f"headwords: {len(heads):,} forms of {len(recs):,} entries")
    print(f"Greek: {len(g_out):,} words, {sum(bool(x['main']) for x in g_out):,} of them the source word of an entry; "
          f"{with_main:,} of {n:,} full entries have a Greek source word")
    print(f"Latin: {len(l_out):,} words and short phrases")
    byid = {r["id"]: r for r in recs}
    for x in g_out[600:4200:400]:
        print("  ", x["word"], "<-", ", ".join(byid[i]["heads"][0] for i in x["main"][:4]) or "(only named)", f"+{len(x['other'])}")
    print("  ", " · ".join(x["word"] for x in l_out[::25]))


if __name__ == "__main__":
    main()
