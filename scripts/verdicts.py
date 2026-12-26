"""Löw's verdict on a word, for the reader (owner, 26-Dec-2026): the label at the head of an entry, its popup, and the page of the verdicts.
The data: data/loew-verdicts.json, made by loew_index.py from Löw's word index, printed pp. 655-684."""
import html
import re

from oskit import translit

KIND = {"L": "loanword", "F": "foreign word", "N": "new formation", "tr": "transcription only"}
# class -> (its name in the filter and on the page, what it means)
CLASS = {
    "L": ("Loanword", "a borrowed word that became part of the language"),
    "F": ("Foreign word", "a borrowed word that did not become part of the language"),
    "N": ("New formation", "a word formed inside Hebrew or Aramaic from a borrowed one"),
    "tr": ("Transcription only", "a Greek or Latin word that is only written in Hebrew letters"),
    "poss": ("Possible", "the identification is possible (Löw’s sign: ?)"),
    "impr": ("Improbable", "the identification is improbable (Löw’s sign: ??)"),
    "o": ("False identification", "the identification is impossible in Löw’s view (his sign: o)"),
}
SOURCE = {"g": "Targum", "m": "Mishnaic literature", "j": "Yerushalmi", "b": "Bavli", "d": "Midrash", "s": "Syriac",
          "ψ": "Christian Palestinian Aramaic", "A": "Arabic", "a": "Armenian", "π": "Palmyrene", "t": "Turkish", "P": "Persian", "n": "Modern Syriac"}
WORD = {"mand": "Mandaic", "bibl": "Bible", "samar": "Samaritan", "sam": "Samaritan", "npr": "proper name:", "ngr": "Modern Greek", "tr": "transcribed:"}
GREEK = re.compile(r"(?<![-\u0370-\u03ff\u1f00-\u1fff])[\u0370-\u03ff\u1f00-\u1fff]{2,}(?: [\u0370-\u03ff\u1f00-\u1fff]+)*[\])]*")
TOKEN = re.compile(r"\((\d+)(p?)\s*(\??)\)|(mand|bibl|samar|sam|ngr|npr|tr)\b\.?|([gmjbdsψAaπtPn])\??\??|([()])|([^\s])")


def kinds(verdict: str) -> list[str]:
    return [x for x in verdict.split() if x in KIND]


def cls(verdict: str) -> str:
    """The class of a verdict; '' for a line without a sign (mostly names)."""
    v = verdict.split()
    if "o" in v:
        return "o"
    sure = {"??": "impr", "?": "poss"}.get(v[0] if v else "")
    return sure or next(iter(kinds(verdict)), "")


def words(verdict: str) -> str:
    c, v = cls(verdict), verdict.split()
    if c == "o":
        return "false identification"
    k = " and ".join(KIND[x] for x in kinds(verdict))
    if k and v[-1] in ("?", "??"):                               # "L ?": the sign belongs to the class, not to the identification
        k += "?"
    return {"poss": "possible", "impr": "improbable"}[c] + (f" ({k})" if k else "") if c in ("poss", "impr") else k


def sources(t: str) -> str:
    """'(1p) d (tr s)' -> 'once, and in its parallels: Midrash (transcribed: Syriac)'; '' for a line with something else in it."""
    one = re.fullmatch(r"(\((\d+)(p?)\))\s*([^\d]+)", t.strip())
    if one and (rest := sources(one[4])):                        # one count for the whole line: the count comes last
        n = {"1": "once", "2": "twice"}.get(one[2], f"{one[2]} times")
        return f"{rest}; {n}{', and in the parallels' if one[3] else ''}"
    out, first = "", True
    for m in TOKEN.finditer(re.sub(r"\btr(?=[sjbdgm])", "tr ", t)):
        if m[1]:
            n = {"1": "once", "2": "twice"}.get(m[1], f"{m[1]} times") + (", and in its parallels" if m[2] else "") + (" (?)" if m[3] else "")
            out += ("; " if out and not first else "") + n + ": "
            first = True
        elif m[6] == "(":
            out += "(" if not out or out[-1] == " " else " ("
            first = True
        elif m[6] == ")":
            out, first = out.rstrip(" :") + ")", False
        elif m[7]:
            if m[7] not in ".,":
                return ""
        else:
            w = WORD[m[4]] if m[4] else SOURCE[m[5]] + (" (?)" if m[0].endswith("?") else "")
            out += ("" if first else ", ") + w + (" " if w.endswith(":") else "")
            first = w.endswith(":")
    return re.sub(r"\s+", " ", out).strip(" :;")


def printed(x: dict) -> str:
    """The line as the index has it: a sign of doubt stands before the pages."""
    v = x["verdict"].split()
    before = v[:1] if v[:1] in (["o"], ["?"], ["??"]) else []
    letters = "".join(v[len(before):])
    return " ".join(filter(None, [x["word"], *before, x["pages"].replace(", ", ". "),
                                  letters + (" " if letters and x["sources"][:1] == "(" else "") + x["sources"]])) + "."


def latin(word: str) -> str:
    """The word with the Latin letters of its Greek in brackets, as the text of the entries has them (owner, 26-Dec-2026)."""
    return GREEK.sub(lambda m: f"{m[0]} [{' '.join(map(translit.greek, m[0].strip('])').split()))}]", word)


def pages(t: str) -> str:
    """'1, 21, 223' -> 'pp. 1, 21 and 223'"""
    p = [x for x in re.split(r"\s*,\s*", t.strip()) if x]
    if not p:
        return ""
    return ("p. " if len(p) == 1 and "f" not in p[0] else "pp. ") + (", ".join(p[:-1]) + " and " + p[-1] if len(p) > 1 else p[0])


def tip(x: dict) -> str:
    """The popup, in plain words. Löw's own line, with his abbreviations, stands in it only when its letters could not all be explained."""
    c, src, own = cls(x["verdict"]), sources(x["sources"]), words(x["verdict"])
    at = pages(x["pages"])
    return "\n".join(filter(None, (
        latin(x["word"]), f"{own[0].upper() + own[1:]}: {CLASS[c][1]}.",
        f"Where it occurs: {src}." if src else x["sources"] and f"In the index: {printed(x)}",
        at and f"In Krauss’s dictionary: {at}{'' if at.endswith('.') else '.'}", f"Source: Löw’s index, p. {x['at'].split(':')[0]}.")))


def key() -> str:
    """The abbreviations of the index, for the page of the verdicts."""
    rows = [("L", "loanword (Lehnwort)"), ("F", "foreign word (Fremdwort)"), ("N", "new formation (Neubildung)"), ("tr", "transcription only"),
            ("?", "the identification is possible"), ("??", "the identification is improbable"), ("o", "the identification is impossible"),
            *SOURCE.items(), ("(1)", "occurs once"), ("(1p)", "occurs once, and in the parallels of that passage")]
    return "".join(f"<tr><td>{a}</td><td>{b}</td></tr>\n" for a, b in rows)


def label(items: list[dict]) -> str:
    """The labels of one entry. The word stands in a label when it is not the source word of the entry, or when there are several words."""
    items = list({(x["word"], x["pages"], x["verdict"]): x for x in items if cls(x["verdict"])}.values())
    many = len({x["word"] for x in items}) > 1
    out = []
    for x in items:
        word = f"{html.escape(latin(x['word']))}, " if many or not x["own"] else ""
        t = html.escape(tip(x)).replace("\n", "&#10;")
        out.append(f'<span class="lv lv-{cls(x["verdict"])}" tabindex="0" data-tip="{t}">Löw: {word}{words(x["verdict"])}</span>')
    return f'<span class="lvs">{" ".join(out)}</span> ' if out else ""


def classes(items: list[dict]) -> list[str]:
    return list(dict.fromkeys(c for x in items if (c := cls(x["verdict"]))))


def options() -> str:
    return '<option value="">All words</option>' + "".join(f'<option value="{k}">{n}</option>' for k, (n, _) in CLASS.items()) \
        + '<option value="none">No verdict</option>'
