"""align_pages.py on a made-up scan: the text of one letter cut into pages, with running heads, page numbers, lost Hebrew and Greek,
and wrong letters, as a machine-read text has them.

  py -3.13 tests/test_align.py"""
import json
import random
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import align_pages as A  # noqa: E402
import common as C  # noqa: E402

FIRST_PAGE = 131


def fake_scan(recs: list[dict], per_page: int, errors: float, seed: int = 7) -> tuple[list[str], list[tuple[str, int]]]:
    """(the pages, where each one starts: paragraph and word)"""
    rnd = random.Random(seed)
    words = [(p["id"], k, w) for r in recs for p in r["paras"] for k, w in enumerate(C.plain(p["text"]).split())]
    pages, truth = ["Title page\nGriechische und lateinische Lehnwörter", "Vorwort\nThe preface has other words"], []
    for n, i in enumerate(range(0, len(words), per_page)):
        chunk = words[i:i + per_page]
        truth.append(chunk[0][:2])
        text = []
        for _, _, w in chunk:
            w = w.translate(A.RAISED)
            w = re.sub(r"[\u0590-\u05ff\u0700-\u074f\u0600-\u06ff\u0370-\u03ff\u1f00-\u1fff]+", lambda m: rnd.choice(["", "ns", "JTID", "v", "D^"]), w)
            w = "".join(rnd.choice("ceoirnlt") if c.isalpha() and rnd.random() < errors else c for c in w)
            text.append(w)
        body = " ".join(x for x in text if x)
        lines = re.findall(r".{1,70}(?:\s|$)", body)
        pages.append(f"{FIRST_PAGE + n} nsD — tfOi\n" + "\n".join(lines))
    return pages, truth


class Align(unittest.TestCase):
    def setUp(self):
        self.recs = json.loads((C.SOURCE / "04-dalet.json").read_text(encoding="utf-8"))["entries"]

    def run_case(self, errors: float, per_page: int, near: int, at_least: float):
        pages, truth = fake_scan(self.recs, per_page, errors)
        got = A.align(pages, self.recs)
        order = {(p["id"], k): i for i, (p, k) in enumerate((p, k) for r in self.recs for p in r["paras"]
                                                            for k in range(len(C.plain(p["text"]).split())))}
        by_leaf = {x["leaf"]: x for x in got}
        good = 0
        for n, t in enumerate(truth):
            x = by_leaf.get(n + 3)          # two leaves stand before the dictionary
            if x and abs(order[(x["para"], x["word"])] - order[t]) <= near:
                good += 1
                self.assertEqual(x["page"], FIRST_PAGE + n)
        print(f"errors {errors:.0%}, {per_page} words a page: {good} of {len(truth)} page starts within {near} words; "
              f"{sum(not x['sure'] for x in got)} marked to check")
        self.assertGreaterEqual(good / len(truth), at_least)
        self.assertNotIn(1, by_leaf)

    def test_clean(self):
        self.run_case(0.0, 380, 6, 0.95)

    def test_bad_letters(self):
        self.run_case(0.06, 380, 10, 0.85)


if __name__ == "__main__":
    unittest.main()
