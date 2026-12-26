"""Löw's verdict on a word, for the reader (owner, 26-Dec-2026): the label at the head of an entry, its popup, and the page of the verdicts.
The data: data/loew-verdicts.json, made by loew_index.py from Löw's word index, printed pp. 655-684."""
import html
import re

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
TOKEN = re.compile(r"\((\d+)(p?)\s*(\??)\)|(mand|bibl|samar|sam|ngr|npr|tr)\b\.?|([gmjbdsψAaπtPn])|([()])|([^\s])")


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
            w = WORD[m[4]] if m[4] else SOURCE[m[5]]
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


def tip(x: dict) -> str:
    c, src = cls(x["verdict"]), sources(x["sources"])
    return "\n".join(filter(None, (f"Löw’s index, p. {x['at'].split(':')[0]}: {printed(x)}", f"{CLASS[c][0]}: {CLASS[c][1]}.",
                                   src and f"Where it occurs: {src}.")))


def label(items: list[dict]) -> str:
    """The labels of one entry. The word stands in a label when it is not the source word of the entry, or when there are several words."""
    items = list({(x["word"], x["pages"], x["verdict"]): x for x in items if cls(x["verdict"])}.values())
    many = len({x["word"] for x in items}) > 1
    out = []
    for x in items:
        word = f"{html.escape(x['word'])}, " if many or not x["own"] else ""
        t = html.escape(tip(x)).replace("\n", "&#10;")
        out.append(f'<span class="lv lv-{cls(x["verdict"])}" tabindex="0" data-tip="{t}">Löw: {word}{words(x["verdict"])}</span>')
    return f'<span class="lvs">{" ".join(out)}</span> ' if out else ""


def classes(items: list[dict]) -> list[str]:
    return list(dict.fromkeys(c for x in items if (c := cls(x["verdict"]))))


def options() -> str:
    return '<option value="">All words</option>' + "".join(f'<option value="{k}">{n}</option>' for k, (n, _) in CLASS.items()) \
        + '<option value="none">No verdict</option>'
