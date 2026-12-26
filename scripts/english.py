"""The parts of the English that a script writes: references, the transcription of a headword, the "see" entries. A translator puts a
token and does not type them:

  {r3}    the third reference of the paragraph (as numbered by `pieces.py` and by --show): "Mishnah Sanhedrin 10:1", with its link
  {r3:s}  the same without the name of the work, after another reference to it: "10:4"
  {t}     Krauss's transcription of the headword in the letters that the English side uses: apīk¹ūroŝ -> apīqūros

  py -3.13 scripts/english.py              # test over the whole work: every reference gets its English, every transcription its letters
  py -3.13 scripts/english.py --show n1381 # one entry with its references numbered"""
import collections
import html
import re
import sys

import common as C

ROMAN = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
RABBAH = {"Bereshit": "Genesis", "Shemot": "Exodus", "Vayikra": "Leviticus", "Bamidbar": "Numbers", "Devarim": "Deuteronomy",
          "Shir HaShirim": "Song of Songs", "Ruth": "Ruth", "Eikhah": "Lamentations", "Eichah": "Lamentations", "Kohelet": "Ecclesiastes", "Esther": "Esther"}
BOOK = {"Gen": "Genesis", "Genes": "Genesis", "Ex": "Exodus", "Exod": "Exodus", "Lev": "Leviticus", "Num": "Numbers", "Dt": "Deuteronomy",
        "Deut": "Deuteronomy", "Jos": "Joshua", "Jud": "Judges", "Judd": "Judges", "Ri": "Judges", "Sam": "Samuel", "Reg": "Kings", "Jes": "Isaiah",
        "Jer": "Jeremiah", "Jerem": "Jeremiah", "Ez": "Ezekiel", "Ezech": "Ezekiel", "Hos": "Hosea", "Joel": "Joel", "Am": "Amos", "Amos": "Amos", "Ob": "Obadiah",
        "Jona": "Jonah", "Mi": "Micah", "Micha": "Micah", "Nah": "Nahum", "Hab": "Habakkuk", "Habak": "Habakkuk", "Zeph": "Zephaniah",
        "Zach": "Zechariah", "Mal": "Malachi", "ψ": "Psalms", "Ps": "Psalms", "Prov": "Proverbs", "Hiob": "Job", "Job": "Job", "Cant": "Song of Songs",
        "Ruth": "Ruth", "Thr": "Lamentations", "Koh": "Ecclesiastes", "Kohel": "Ecclesiastes", "Esth": "Esther", "Dan": "Daniel",
        "Esr": "Ezra", "Neh": "Nehemiah", "Chr": "Chronicles", "Chron": "Chronicles"}
UP = str.maketrans("ᵃᵇᶜᵈ", "abcd")
LOW = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
# Krauss's signs (part I, § 3 and after) -> the letters of the English side
LETTERS = [("k¹", "q"), ("k²", "k"), ("g²", "g"), ("χ", "ḥ"), ("ʒ", "ts"), ("ŝ", "s"), ("š", "sh"), ("φ", "f"), ("ϕ", "f"), ("β", "v"), ("γ", "g"),
           ("δ", "d"), ("θ", "th"), ("ϑ", "th"), ("j", "y"), ("ĕ", "e"), ("ŏ", "o"), ("ă", "a"), ("ê", "ē"), ("â", "ā"), ("î", "ī"), ("ô", "ō"), ("û", "ū"),
           ("ȧ", "a"), ("ǭ", "ō"), ("ụ", "u"), ("ị", "i"), ("ʾ", ""), ("g³", "g"), ("²", ""), ("¹", ""), ("³", "")]


def arabic(numeral: str) -> int:
    ds = [ROMAN[c] for c in numeral]
    return sum(-d if i + 1 < len(ds) and d < ds[i + 1] else d for i, d in enumerate(ds))


def numbers(text: str) -> str:
    """"XVI, 1" -> "16:1", "19, 1" -> "19:1"."""
    text = re.sub(r"\b[IVXLC]+\b", lambda m: str(arabic(m.group(0))), text)
    found = re.findall(r"\d+", text)
    return ":".join(found[-2:])


def reference(printed: str, address: str, short: bool = False) -> str:
    """The English of a reference: `printed` as in Krauss ("38ᵇ", "X, 1"), `address` as resolved by Itkin ("Sanhedrin 38b")."""
    work = re.sub(r"\s[\d:]+[ab]?$", "", address)
    where = address[len(work):].strip()
    first = work.split()[0]
    if work.startswith("Jerusalem Talmud"):
        name = "Yerushalmi " + work[len("Jerusalem Talmud "):]
        m = re.match(r"(\d+)([ᵃᵇᶜᵈ])(.*)", printed)
        if m:
            lines = [x for x in re.split(r"[·‧.]", m.group(3).translate(LOW)) if x.isdigit()]
            where = m.group(1) + m.group(2).translate(UP) + (f", line{'s' if len(lines) > 1 else ''} {', '.join(lines)}" if lines else "")
    elif work.endswith("Rabbah"):
        name = f"{RABBAH.get(work[:-7], work[:-7])} Rabbah"
        where = numbers(printed.replace("r c.", "")) or where
    elif work.startswith("Yalkut"):
        m = re.match(r"((?:I{1,2} )?[^\W\d]+)\.? ?§?", printed)
        key = m.group(1) if m else ""
        num, _, base = key.rpartition(" ")
        book = BOOK.get(base, base)
        name, where = f"Yalkut Shimoni on {str(arabic(num)) + ' ' if num else ''}{book}", "§ " + re.findall(r"\d+", printed)[-1]
    elif work.startswith("Sifrei"):
        name, where = {"Sifrei Bamidbar": "Sifre Numbers", "Sifrei Devarim": "Sifre Deuteronomy"}[work], "§ " + where
    elif work == "Midrash Tehillim":
        name, where = "Midrash Psalms", numbers(printed)
    elif work == "Midrash Mishlei":
        name, where = "Midrash Proverbs", numbers(printed) or where
    elif first == "Tosefta":
        name, where = work, numbers(re.sub(r"\([IVXLC]+\)", "", re.sub(r"^T [^\s]+ ", "", printed))) or where
    elif first == "Mishnah":
        name = work.replace("Pirkei ", "")
    elif re.search(r"[ab]$", where):
        name = "Bavli " + work
    else:
        name = re.sub(r"^III? ", lambda m: f"{len(m.group(0)) - 1} ", re.sub(r"^I ", "1 ", work))
    return where if short else f"{name} {where}".strip()


# names in Itkin's links that Sefaria does not know (tested 26-Dec-2026: "Could not find title")
SEFARIA = [("Tosefta Kelim Bava ", "Tosefta Kelim "), ("Mishnah Pirkei Avot", "Pirkei Avot"), ("Mishnah Tohorot", "Mishnah Tahorot"),
           ("Tosefta Tohorot", "Tosefta Tahorot"), ("Tosefta Oktzin", "Tosefta Oktsin")]


def sefaria(address: str) -> str:
    for x, y in SEFARIA:
        address = address.replace(x, y)
    return "https://www.sefaria.org/" + re.sub(r"\s(\d+[ab]?)", r".\1", address).replace(":", ".").replace(" ", "_") + "?lang=bi"


def transcription(r: dict) -> tuple[str, str] | None:
    """(as printed, in the letters of the English side): the first word in italics behind the headword."""
    for m in re.finditer(r"<i>([^<]*)</i>", r["paras"][0]["text"][:400]):
        w = re.split(r"[,;]| (?:m|f|n|pl)\b", C.plain(m.group(1)).strip())[0].strip(" .")
        if len(w) > 2 and re.search(r"[a-zāēīōūâêîôû]", w) and not re.search(r"[\u1f00-\u1fffäöüßάέήίόύώαεζηικλμνξοπρστυψω]|^(?:pl|n|nom|st|aram|Adj|Verb|sing|Adv)\b", w):
            out = w
            for a, b in LETTERS:
                out = out.replace(a, b)
            return w, out
        if len(w) > 2:
            return None                     # something else stands first: no transcription
    return None


def para_refs(p: dict) -> list[list[str]]:
    return [[C.plain(t), s] for s, t in re.findall(r'<a class="dsrc" data-sref="([^"]*)">(.*?)</a>', p["html"])]


def fill(text: str, r: dict, p: dict) -> str:
    """The tokens of a translated paragraph -> HTML."""
    refs = para_refs(p)

    def ref(m):
        k = int(m.group(1)) - 1
        if k >= len(refs):
            raise SystemExit(f"{p['id']}: there is no reference {{r{k + 1}}} (the paragraph has {len(refs)})")
        t, s = refs[k]
        if s.startswith("plain:"):              # no reference to a text: source-fixes.json has the words ("plain:p. 145")
            return html.escape(s[6:])
        return f'<a class="ref sef" href="{html.escape(sefaria(s))}">{html.escape(reference(t, s, bool(m.group(2))))}</a>'
    text = re.sub(r"\{r(\d+)(:s)?\}", ref, text)
    if "{t}" in text:
        tr = transcription(r)
        if not tr:
            raise SystemExit(f"{p['id']}: no transcription for {{t}}")
        text = text.replace("{t}", f'<i class="tr" title="Krauss: {html.escape(tr[0])}">{tr[1]}</i>')
    return text


def main() -> None:
    recs = C.load_all()
    if "--show" in sys.argv:
        for r in recs:
            if r["id"] in sys.argv:
                print(r["id"], r["anchor"], "{t} =", transcription(r))
                for p in r["paras"]:
                    print(p["id"], p["text"])
                    for k, (t, s) in enumerate(para_refs(p), 1):
                        print(f"   {{r{k}}} {t} = {reference(t, s)}")
        return
    kinds, bad, letters, n_tr, full = {}, [], collections.Counter(), 0, 0
    total = 0
    for r in recs:
        for p in r["paras"]:
            for t, s in para_refs(p):
                total += 1
                x = reference(t, s)
                if not re.search(r"\d", x) or re.search(r"[IVXLC]{2,}|[ᵃᵇᶜᵈ₀-₉]", x):
                    bad.append(f"{p['id']} {t} / {s} -> {x}")
                kinds.setdefault(re.sub(r"[\d:, §]+.*$", "", x), f"{t} -> {x}")
        if r["kind"] == "entry":
            full += 1
            tr = transcription(r)
            if tr:
                n_tr += 1
                letters.update(c for c in tr[1] if not re.match(r"[a-zA-Z āēīōūʿḥ*?()\-]", c))
    print(f"{total:,} references: {total - len(bad):,} with a full English form, {len(bad)} without a number: {bad[:12]}")
    print("examples:", " | ".join(v for k, v in list(kinds.items())[::11]))
    print(f"transcription found in {n_tr:,} of {full:,} full entries; letters left that have no rule: {dict(letters)}")


if __name__ == "__main__":
    main()
