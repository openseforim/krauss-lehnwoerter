"""Links from an entry of Krauss to our own readers: the Arukh (the entry of the same word) and Löw's Flora (the rows that name the
word). Writes data/links.json, which stays in git: the build on GitHub has no clone of the other readers.

  py -3.13 scripts/links.py

A match is the same headword, letter for letter (final ם = ס, because Itkin's text mixes them), of three letters or more. It says that
the two books have an entry of that spelling, not that the two words are the same: the page shows it as "Arukh: <headword>"."""
import collections
import html
import json
import re
import unicodedata

import common as C

ARUKH = C.JUDAICA / "arukh"
LOEW = C.JUDAICA / "low-flora"


def slugify(text: str) -> str:
    s = unicodedata.normalize("NFKD", text)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", s.replace("'", "").replace("’", "")).strip("-")


def arukh_entries() -> dict[str, list]:
    """key -> [[address, headword, transliteration]]. The addresses are counted as arukh/scripts/build_site.py counts them (parts in
    the order of the alphabet, "-2" for a repeated one); check() compares them with the built pages on disk."""
    parts = {int(re.search(r"\d+", p.name).group()): p for p in (ARUKH / "data" / "en").glob("part-*.en.txt")}
    he = {k: [b.strip() for b in re.split(r"\n\s*\n", (ARUKH / "data" / "he" / f"part-{k:02d}.he.txt").read_text(encoding="utf-8")) if b.strip()]
          for k in parts}
    order = {x[0]: i for i, x in enumerate(C.LETTERS)}

    def first(k: int) -> int:
        m = re.search(r"<<(.+?)>>", " ".join(he[k][:4]))
        return order.get(C.norm(m.group(1))[:1], 99) if m else 99
    used, out = set(), collections.defaultdict(list)
    for k in sorted(parts, key=lambda k: (first(k), k)):
        en = [b.strip() for b in re.split(r"\n\s*\n", parts[k].read_text(encoding="utf-8")) if b.strip()]
        for h, x in zip(he[k], en):
            m = re.match(r"(?:\(Mussafia's entry\)\s*)?\*([^*]+)\*", x)
            hw = re.search(r"<<(.+?)>>", h)
            if h.startswith("#") or not m:
                continue
            base = slugify(m.group(1))
            slug, n = base, 2
            while slug in used:
                slug, n = f"{base}-{n}", n + 1
            used.add(slug)
            if hw:
                head = re.sub(r"「[^」]*」|[『』\[\]]|צ\"ל ", "", hw.group(1)).strip()
                out[C.twin(head)].append([f"part-{k:02d}.html#{slug}", head, m.group(1)])
    return out


def check(entries: dict) -> tuple[int, int]:
    """How many addresses stand in the built pages of the Arukh on disk."""
    ok = bad = 0
    pages = {}
    for hits in entries.values():
        for url, _, _ in hits:
            name, slug = url.split("#")
            f = ARUKH / "docs" / name
            if not f.exists():
                continue
            if name not in pages:
                pages[name] = set(re.findall(r'<a class="anc" id="([^"]+)"', f.read_text(encoding="utf-8")))
            ok, bad = ok + (slug in pages[name]), bad + (slug not in pages[name])
    return ok, bad


def loew_words() -> tuple[dict, dict]:
    """Hebrew word -> places in the built pages of the Flora; page -> title."""
    places, titles = collections.defaultdict(list), {}
    for f in sorted((LOEW / "docs").glob("*.html")):
        t = f.read_text(encoding="utf-8")
        title = re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S)
        if 'class="he src"' not in t or not title:
            continue
        titles[f.name] = html.unescape(re.sub(r"<[^>]+>", "", title.group(1))).strip()
        for m in re.finditer(r'<div class="row[^"]*" id="(u\d+)".*?<p class="he src"[^>]*>(.*?)</p>', t, re.S):
            for w in dict.fromkeys(re.findall(f"[{C.HEB}]{{4,}}", re.sub(r"<[^>]+>", "", m.group(2)))):
                places[C.twin(w)].append(f"{f.name}#{m.group(1)}")
    return places, titles


def main() -> None:
    recs = [r for r in C.load_all() if r["kind"] in ("entry", "xref")]
    arukh = arukh_entries()
    flora, titles = loew_words()
    out, n_a, n_l = {}, 0, 0
    for r in recs:
        if r["kind"] != "entry":
            continue
        x = {}
        keys = [k for k in dict.fromkeys(C.twin(h) for h in r["heads"]) if len(k) > 2]
        hits = [h for k in keys for h in arukh.get(k, [])]
        if hits:
            x["arukh"] = hits[:4]
            n_a += 1
        rows = [p for k in keys if len(k) > 3 for p in flora.get(k, [])]
        pages = list(dict.fromkeys(p.split("#")[0] for p in rows))
        if pages and len(pages) <= 4:       # a word that stands in more chapters is a common word
            x["loew"] = [[next(p for p in rows if p.startswith(g + "#")), titles[g]] for g in pages]
            n_l += 1
        if x:
            out[r["id"]] = x
    C.dump(C.ROOT / "data" / "links.json", out)
    ok, bad = check(arukh)
    full = sum(r["kind"] == "entry" for r in recs)
    print(f"Arukh: {sum(map(len, arukh.values())):,} entries read; addresses found in its built pages {ok:,}, not found {bad}")
    print(f"Flora: {len(titles)} pages read")
    print(f"of {full:,} full entries of Krauss: {n_a} have the same headword in the Arukh, {n_l} stand in one to four chapters of the Flora")


if __name__ == "__main__":
    main()
