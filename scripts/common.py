"""Shared small things of the Krauss reader: paths, letters, the normal form of a headword, plain text, anchors."""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
JUDAICA = ROOT.parent
SOURCE = ROOT / "data" / "source"
ITKIN = JUDAICA / "corpora" / "krauss-itkin" / "krauss-lehnwoerter-2.json"

LETTERS = [("א", "alef", "Alef"), ("ב", "bet", "Bet"), ("ג", "gimel", "Gimel"), ("ד", "dalet", "Dalet"), ("ה", "he", "He"),
           ("ו", "vav", "Vav"), ("ז", "zayin", "Zayin"), ("ח", "het", "Ḥet"), ("ט", "tet", "Tet"), ("י", "yod", "Yod"),
           ("כ", "kaf", "Kaf"), ("ל", "lamed", "Lamed"), ("מ", "mem", "Mem"), ("נ", "nun", "Nun"), ("ס", "samekh", "Samekh"),
           ("ע", "ayin", "Ayin"), ("פ", "pe", "Pe"), ("צ", "tsade", "Tsade"), ("ק", "qof", "Qof"), ("ר", "resh", "Resh"),
           ("ש", "shin", "Shin"), ("ת", "tav", "Tav")]
ADDENDA = "addenda"                       # the list of addenda after ת
FILES = [f"{i:02d}-{slug}" for i, (_, slug, _) in enumerate(LETTERS, 1)] + [f"23-{ADDENDA}"]

FINALS = str.maketrans("ךםןףץ", "כמנפצ")
HEB = "\u05d0-\u05ea"
WORD = rf"[{HEB}][{HEB}\u05b0-\u05c7'׳\"״\[\]־]*"        # a Hebrew word, also with points, geresh and restored letters
# headword -> ASCII, letter for letter (an address, not a pronunciation)
ASCII = dict(zip("אבגדהוזחטיכלמנסעפצקרשת",
                 ["a", "b", "g", "d", "h", "u", "z", "ch", "t", "i", "k", "l", "m", "n", "s", "e", "p", "ts", "q", "r", "sh", "th"]))


def norm(word: str) -> str:
    """The letters of a headword, without points, signs and final forms: the key for every comparison."""
    return re.sub(rf"[^{HEB}]", "", word).translate(FINALS)


def twin(word: str) -> str:
    """The same key with a final mem read as samekh: Itkin's text often has ם where the print has ס (אגוסטום, Augustus)."""
    return norm(re.sub(r"ם(?=\W*$|\s)", "ס", word))


def loose(word: str) -> str:
    """Only the firm consonants of a word, for a search of last resort."""
    return re.sub("[אהוי]", "", twin(word))


def plain(html: str) -> str:
    """The text without tags."""
    return re.sub(r"<[^>]+>", "", html).replace("&quot;", '"').replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")


def ascii_anchor(word: str) -> str:
    return "-".join(filter(None, ("".join(ASCII[c] for c in norm(w)) for w in word.split()))) or "x"


def words(text: str) -> int:
    return len(text.split())


def load_all() -> list[dict]:
    """Every record of data/source, in the order of the print."""
    out = []
    for name in FILES:
        out += json.loads((SOURCE / f"{name}.json").read_text(encoding="utf-8"))["entries"]
    path = ROOT / "data" / "entry-pages.json"      # made by align_pages.py: the printed page, the image, and how sure
    where = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    for r in out:
        r["page"], r["leaf"], r["placed"] = where.get(r["id"], (None, None, ""))
    return out


def dump(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
