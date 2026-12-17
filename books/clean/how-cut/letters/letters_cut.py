"""Make the clean copy of his letters from the 1921 Selected Letters scan text, without touching the download.
Usage: letters_cut.py <source file> <settings json> <letters table json> <clean english books folder> <output folder> <log file>
Writes <output>/letters-english.jsonl (one letter per line: who it is to, the date and year as labels, and his words)
and <output>/letters-english.txt (the same, for reading). The log lists every word joined across a line end and every
footnote number taken out, with the words around it; it holds book text, so keep it outside how-cut."""
import collections
import hashlib
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from letters_pages import norm, furniture  # noqa: E402

src, settings_path, table_path, books_dir, out_dir, log_path = sys.argv[1:7]
raw = pathlib.Path(src).read_bytes()
cfg = json.load(open(settings_path, encoding="utf-8"))
if hashlib.sha256(raw).hexdigest() != cfg["source_sha256"]:
    raise SystemExit("the source file is not the one these settings were made for")
L = raw.decode("utf-8").split("\n")
table = json.load(open(table_path, encoding="utf-8"))

furn = furniture(L, cfg["first_line"], cfg["extra_furniture"])
fn = set()
for a, b in cfg["footnotes"]:
    fn.update(range(a, b + 1))
blocked = set()
for r in cfg["not_letters"]:
    blocked.update(range(r["lines"][0], r["lines"][1] + 1))
own_notes = {}
for r in cfg["his_own_notes"]:
    own_notes[tuple(r["lines"])] = r["delete"]
    fn.difference_update(range(r["lines"][0], r["lines"][1] + 1))
own_note_lines = {i for a, b in own_notes for i in range(a, b + 1)}
cuts = collections.defaultdict(list)
for n, s in cfg["delete_strings"]:
    cuts[n].append(s)

# Vocabulary of his clean English books, for joining words split at a line end.
words, pairs = collections.Counter(), collections.Counter()
for p in sorted(pathlib.Path(books_dir).glob("*.txt")):
    toks = re.findall(r"[a-z]+(?:-[a-z]+)*", p.read_text(encoding="utf-8").lower())
    words.update(toks)
    pairs.update(zip(toks, toks[1:]))

log = []
# pairs read in the log and found to be two words, not one word broken at a line end
NEVER = {("every", "day"), ("gurgite", "rasto"), ("fortunates", "nimium"), ("amoov", "cpqoveetv"), ("evt", "leivoiai")}
MARK = re.compile(r"(?<=[A-Za-z.,;:!?'\")])[1-4*](?=[\s,.;:!?'\")]|$)")


def bare(w):
    return re.sub(r"^[^A-Za-z]+|[^A-Za-z]+$", "", w)


def join(prev, nxt, where):
    """Join two lines of one paragraph, mending a word broken at the line end."""
    if not prev:
        return nxt
    if not nxt:
        return prev
    a_tok, rest = prev.rsplit(" ", 1) if " " in prev else ("", prev)
    b_tok, tail = (nxt.split(" ", 1) + [""])[:2]
    if rest.endswith("-") and rest[:-1] and b_tok:
        a, b = bare(rest[:-1]), bare(b_tok)
        whole = (a + b).lower()
        if a and b and words[whole] > 0 and words[(a + "-" + b).lower()] == 0:
            log.append(f"{where}\tjoin-hyphen\t{rest} {b_tok} -> {rest[:-1] + b_tok}")
            return (a_tok + " " if a_tok else "") + rest[:-1] + b_tok + (" " + tail if tail else "")
        return prev + nxt
    a, b = bare(rest), bare(b_tok)
    if (a.lower(), b.lower()) in NEVER:
        return prev + " " + nxt
    if a and b and a == rest and b_tok.startswith(b) and a.isalpha() and b.isalpha():
        whole, al, bl = (a + b).lower(), a.lower(), b.lower()
        ok = False
        if words[whole] > 0 and (words[al] == 0 or words[bl] == 0):
            ok = True
        elif words[whole] > 0 and words[whole] > pairs[(al, bl)]:
            ok = True
        elif words[whole] == 0 and words[al] == 0 and words[bl] == 0 and b[0].islower():
            ok = True
        if ok:
            log.append(f"{where}\tjoin\t{a} {b} -> {a + b}")
            return (a_tok + " " if a_tok else "") + a + b_tok + (" " + tail if tail else "")
    return prev + " " + nxt


def clean_line(i):
    s = norm(L[i - 1])
    for c in cuts.pop(i, []):
        if s.count(c) != 1:
            raise SystemExit(f"line {i} does not hold {c!r} exactly once: {s!r}")
        s = s.replace(c, "").strip()
    def unmark(m):
        log.append(f"{i}\tmarker\t...{s[max(0, m.start() - 25):m.end() + 10]}...")
        return ""
    return MARK.sub(unmark, s)


out_dir = pathlib.Path(out_dir)
out_dir.mkdir(parents=True, exist_ok=True)
records, kept_lines = [], 0
for t in table:
    if t["status"] != "kept":
        continue
    skip = set(t["date_lines"]) | set(t["head_lines"])
    paras, cur, last_i, notes = [], "", None, []
    for i in range(t["start"], t["end"] + 1):
        if i in skip or i in furn or i in fn or i in blocked:
            continue
        if i in own_note_lines:
            notes.append(i)
            continue
        s = norm(L[i - 1])
        if not s:
            continue
        s = clean_line(i)
        if not s:
            continue
        kept_lines += 1
        if last_i is not None:
            gap = range(last_i + 1, i)
            blank = any(not norm(L[k - 1]) for k in gap)
            interrupted = any(k in furn or k in fn or k in blocked or k in own_note_lines for k in gap)
            new_para = blank and not interrupted
            if interrupted and blank and re.search(r"[.!?:\"')]$", cur) and s[:1].isupper():
                new_para = True
            if new_para:
                paras.append(cur)
                cur = s
            else:
                cur = join(cur, s, i)
        else:
            cur = s
        last_i = i
    if cur:
        paras.append(cur)
    if notes:
        note = ""
        for i in notes:
            s = norm(L[i - 1])
            for (a, b), label in own_notes.items():
                if a <= i <= b and label in s:
                    s = s.replace(label, "").strip()
            note = join(note, s, i) if note else s
        paras.append(note)
    records.append({
        "id": f"letter-{t['start']}", "to": t["to"], "date": t["date"], "year": t["year"],
        "sister_edition": t["sister_edition"], "note": t["note"], "source_lines": [t["start"], t["end"]],
        "text": "\n\n".join(paras),
    })
if cuts:
    raise SystemExit(f"delete_strings on lines that were not used: {sorted(cuts)}")

with open(out_dir / "letters-english.jsonl", "w", encoding="utf-8", newline="\n") as f:
    for r in records:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
with open(out_dir / "letters-english.txt", "w", encoding="utf-8", newline="\n") as f:
    for r in records:
        flag = "  [through his sister's edition]" if r["sister_edition"] else ""
        f.write(f"=== To {r['to']}. {r['date']}{flag} ===\n\n{r['text']}\n\n\n")
pathlib.Path(log_path).write_text("\n".join(log) + "\n", encoding="utf-8")
print(f"{len(records)} letters, {kept_lines} lines kept; {sum('join' in x for x in log)} joins, "
      f"{sum(chr(9) + 'marker' + chr(9) in x for x in log)} footnote numbers taken out")
