"""Propose the table of letters in the 1921 Selected Letters scan text, for reading by eye.
Usage: letters_find.py <source file> <settings json> <table json to write>
Headings are found by pattern; the settings' "letter_overrides" (keyed by the heading's line number) then decide the
end line, the date, the year and whether a letter is kept. The table written here is what letters_cut.py uses."""
import json
import re
import sys

sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
from letters_pages import norm, furniture  # noqa: E402

src, settings_path, table_path = sys.argv[1:4]
L = open(src, encoding="utf-8").read().split("\n")
cfg = json.load(open(settings_path, encoding="utf-8"))
first = cfg["first_line"]
furn = furniture(L, first, cfg["extra_furniture"])
fn = set()
for a, b in cfg["footnotes"]:
    fn.update(range(a, b + 1))
blocks = [(r["lines"][0], r["lines"][1], r["what"]) for r in cfg["not_letters"]]
inblock = set()
for a, b, _ in blocks:
    inblock.update(range(a, b + 1))
skip = set(cfg["not_headings"])


def caps_ratio(s):
    letters = [c for c in s if c.isalpha()]
    return sum(c.isupper() for c in letters) / len(letters) if letters else 0


FROM = re.compile(r"^(NIETZSCHE\s+)?T[Oo]\s+(.+?)\s*[.:,]?$")
TOHIM = re.compile(r"^(.{3,70}?)\s+TO\s+NIETZSCHE\.?$", re.I)
YEAR = re.compile(r"\b18\d\d\b|185f|\b\d\.\s?\d\.\s?89\b")


NAMES = [  # the scan misreads names; these are labels for the record, not his words
    (r"MOTHER AND SISTER", "his mother and sister"), (r"SISTER AND BROTHER", "his sister and brother-in-law"),
    (r"His MOTHER", "his mother"), (r"His SISTER", "his sister"), (r"PUBLISHER", "his publisher"),
    (r"EDUCATIONAL", "the President of the Educational Council, Basel"), (r"GERSDORF", "Karl von Gersdorff"),
    (r"FRAU RITSCHL", "Frau Ritschl"), (r"R[lI]TSCHL", "Friedrich Ritschl"), (r"ROHD|KOIIDE", "Erwin Rohde"),
    (r"MEYSENBUG", "Malwida von Meysenbug"), (r"GAST|OAST|PIETRO", "Peter Gast"), (r"SEYDLITZ", "Reinhart von Seydlitz"),
    (r"LOUISE", "Madame Louise O."), (r"KRUG", "Gustav Krug"), (r"MARIE VON", "Marie von Bulow"),
    (r"B\S{1,3}L\S?OW", "Hans von Bulow"), (r"BURCKHARDT", "Jacob Burckhardt"), (r"TAINE", "Hippolyte Taine"),
    (r"STRINDBERG", "August Strindberg"), (r"B\S?ANDES|GEORG", "Georg Brandes"), (r"KNORTZ", "Karl Knortz"),
    (r"FUCHS|KARL FUCES", "Karl Fuchs"),
]


def canon(name):
    for pat, label in NAMES:
        if re.search(pat, name, re.I):
            return label
    return name


def text_lines(a, b):
    return [i for i in range(a, b + 1) if i not in furn and i not in fn and norm(L[i - 1])]


heads = []
for i in range(first + 5, len(L) + 1):
    if i in skip or i in furn or i in fn or i in inblock:
        continue
    s = norm(L[i - 1])
    if not s or len(s) > 70:
        continue
    m = TOHIM.match(s)
    if m and caps_ratio(m.group(1)) > 0.6:
        heads.append((i, "to him", s))
        continue
    m = FROM.match(s)
    if m and (m.group(1) or caps_ratio(m.group(2).replace("His", "")) > 0.6 or i in cfg.get("extra_headings", [])):
        heads.append((i, "from him", s))

over = {int(k): v for k, v in (cfg.get("letter_overrides") or {}).items()}
stops = sorted([h[0] for h in heads] + [a for a, _, _ in blocks] + [len(L) + 1])
table = []
for n, (h, kind, head) in enumerate(heads, 1):
    nxt = min(x for x in stops if x > h)
    body = text_lines(h + 1, nxt - 1)
    head_lines = [h]
    # a heading broken over two lines ("... OF THE EDUCATIONAL" / "COUNCIL.")
    if not re.search(r"[.:,]$", head) and body and caps_ratio(norm(L[body[0] - 1])) > 0.9 \
            and not re.search(r"\d", L[body[0] - 1]):
        head_lines.append(body.pop(0))
        head = head + " " + norm(L[head_lines[-1] - 1])
    def is_greeting(i):
        s = norm(L[i - 1])
        return caps_ratio(s) > 0.7 and bool(re.search(r"[:;,]$", s)) and not YEAR.search(s)

    date_lines, greet = [], None
    for k, i in enumerate(body[:5]):
        if YEAR.search(L[i - 1]) or re.search(r"\b\d{1,2}-\d{1,2}-\d\d\b", L[i - 1]):
            date_lines = [x for x in body[: k + 1] if not is_greeting(x)]
            break
    for i in body[:6]:
        if i not in date_lines and is_greeting(i):
            greet = i
            break
    o = over.get(h, {})
    if "date_lines" in o:
        date_lines = o["date_lines"]
    end = o.get("end", body[-1] if body else h)
    date = " ".join(norm(L[i - 1]) for i in date_lines)
    years = re.findall(r"18\d\d", o.get("date", date))
    greet = o.get("greeting_line", greet)
    year = o.get("year", int(years[-1]) if years else None)
    to = re.sub(r"^(NIETZSCHE\s+)?T[Oo]\s+", "", head) if kind == "from him" else re.sub(r"\s+TO\s+NIETZSCHE\.?$", "", head, flags=re.I)
    to = canon(to)
    status = "kept" if kind == "from him" else "out: written to him"
    if o.get("status"):
        status = o["status"]
    table.append({
        "n": n, "start": h, "end": end, "head_lines": head_lines, "kind": kind, "heading": head, "to": o.get("to", to.strip(" .:,")),
        "date_lines": date_lines, "date": o.get("date", date), "year": year, "greeting_line": greet,
        "sister_edition": bool(re.search(r"SISTER", head, re.I)), "status": status, "note": o.get("note", ""),
    })
json.dump(table, open(table_path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(table), "letters:", sum(t["kind"] == "from him" for t in table), "from him,",
      sum(t["kind"] == "to him" for t in table), "to him")
