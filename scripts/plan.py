"""The parts: letters cut into reading pages, pages cut into pieces for one agent. Writes data/plan.json and the table in README.md.

  py -3.13 scripts/plan.py

A page has at most MAX_PAGE words, so that one page is one piece of 2,000 to 3,500 words that an agent translates (the "X s. Y." entries are made
by script and are not counted). A cut stands between two entries, where possible at a new second letter. The short pieces of the small
letters go together to one agent ("batch")."""
import json
import math
import re

import common as C

MAX_PAGE, MAX_PIECE, MIN_PIECE = 3600, 3600, 2000
START, END = "<!-- plan: made by scripts/plan.py -->", "<!-- end of plan -->"


def cost(r: dict) -> int:
    """The words of an entry that an agent translates."""
    return 0 if r["kind"] == "xref" else r["words"]


def second(r: dict) -> str:
    return C.norm(r["heads"][0])[:2] if r["heads"] else ""


def cut(recs: list[dict], parts: int, size) -> list[list[dict]]:
    """Cut into `parts` runs of nearly the same size; a cut near the even place moves to a new second letter."""
    total, run, sums = sum(size(r) for r in recs), 0, []
    for r in recs:
        sums.append(run)
        run += size(r)
    cuts = [0]
    for k in range(1, parts):
        want = total * k / parts
        room = 0.10 * total / parts
        cand = [i for i in range(cuts[-1] + 1, len(recs)) if abs(sums[i] - want) <= room] or \
               [min(range(cuts[-1] + 1, len(recs)), key=lambda i: abs(sums[i] - want))]
        new = [i for i in cand if second(recs[i]) != second(recs[i - 1])]
        cuts.append(min(new or cand, key=lambda i: abs(sums[i] - want)))
    return [recs[a:b] for a, b in zip(cuts, [*cuts[1:], len(recs)])]


def pages_of(recs: list[dict]) -> list[list[dict]]:
    total = sum(r["words"] for r in recs)
    for n in range(max(1, math.ceil(total / MAX_PAGE)), 99):
        out = cut(recs, n, lambda r: r["words"])
        if all(sum(r["words"] for r in p) <= MAX_PAGE for p in out):
            return out
    raise SystemExit("no cut found")


def print_pages(recs: list[dict]) -> list[int]:
    """The first and the last printed page (where the last entry starts)."""
    ps = [r["page"] for r in recs if r["page"]]
    return [min(ps), max(ps)] if ps else []


def label(r: dict) -> str:
    return re.sub(r"[\[\]]", "", r["heads"][0]) if r["heads"] else r["id"]


def main() -> None:
    plan, small = [], []
    everything = C.load_all()                   # with the printed page of each entry (align_pages.py)
    ids = {n: {r["id"] for r in json.loads((C.SOURCE / f"{n}.json").read_text(encoding="utf-8"))["entries"]} for n in C.FILES}
    for name in C.FILES:
        recs = [r for r in everything if r["id"] in ids[name]]
        slug = name[3:]
        pages = pages_of(recs)
        for i, p in enumerate(pages, 1):
            key = slug if len(pages) == 1 else f"{slug}-{i:02d}"
            work = sum(cost(r) for r in p)
            n = 1 if work <= MAX_PIECE else math.ceil(work / MAX_PIECE)
            pieces = []
            for k, q in enumerate(cut(p, n, cost)):
                pieces.append({"key": key + ("-" + "abcd"[k] if n > 1 else ""), "first": q[0]["id"], "last": q[-1]["id"],
                               "words": sum(cost(r) for r in q), "entries": sum(r["kind"] != "xref" for r in q), "batch": 0})
            plan.append({"key": key, "file": name, "page": i, "of": len(pages), "first": p[0]["id"], "last": p[-1]["id"],
                         "from": label(next(r for r in p if r["kind"] != "letter")), "to": label(p[-1]),
                         "print": print_pages(p), "words": sum(r["words"] for r in p), "to_translate": work,
                         "entries": sum(r["kind"] != "xref" for r in p), "see": sum(r["kind"] == "xref" for r in p), "pieces": pieces})
    # one agent for each piece; pieces under MIN_PIECE are put together
    batch, load = 0, 0
    for x in (x for p in plan for x in p["pieces"]):
        if x["words"] >= MIN_PIECE:
            batch += 1
            x["batch"] = batch
        else:
            small.append(x)
    for x in small:
        if load == 0 or load + x["words"] > MAX_PIECE:
            batch, load = batch + 1, 0
        load += x["words"]
        x["batch"] = batch
    todo = sum(p["to_translate"] for p in plan)
    C.dump(C.ROOT / "data" / "plan.json", {"pages": plan, "words": sum(p["words"] for p in plan), "to_translate": todo, "batches": batch})

    rows = ["| Letter | Pages | Pieces | Entries | \"See\" (by script) | Words | Print, pp. | From – to |", "|---|---|---|---|---|---|---|---|"]
    names = dict([(s, f"{h} {n}") for h, s, n in C.LETTERS] + [(C.ADDENDA, "Addenda after ת")])
    for name in C.FILES:
        ps = [p for p in plan if p["file"] == name]
        rows.append(f"| {names[name[3:]]} | {len(ps)} | {sum(len(p['pieces']) for p in ps)} | {sum(p['entries'] for p in ps):,} | "
                    f"{sum(p['see'] for p in ps):,} | {sum(p['words'] for p in ps):,} | {ps[0]['print'][0]}–{ps[-1]['print'][1]} | {ps[0]['from']} – {ps[-1]['to']} |")
    rows.append(f"| **All** | **{len(plan)}** | **{sum(len(p['pieces']) for p in plan)}** | **{sum(p['entries'] for p in plan):,}** | "
                f"**{sum(p['see'] for p in plan):,}** | **{sum(p['words'] for p in plan):,}** | {plan[0]['print'][0]}–615 | |")
    readme = C.ROOT / "README.md"
    if readme.exists() and START in readme.read_text(encoding="utf-8"):
        t = readme.read_text(encoding="utf-8")
        t = t[:t.index(START) + len(START)] + "\n" + "\n".join(rows) + "\n" + t[t.index(END):]
        readme.write_text(t, encoding="utf-8", newline="\n")
    print("\n".join(rows))
    ws = [x["words"] for p in plan for x in p["pieces"]]
    print(f"pages {min(p['words'] for p in plan)}–{max(p['words'] for p in plan)} words; pieces {min(ws)}–{max(ws)} words; "
          f"{todo:,} words to translate, {batch} agents of about {todo // batch:,} words")


if __name__ == "__main__":
    main()
