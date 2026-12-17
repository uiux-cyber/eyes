"""Build his book finder from the clean copies of his books and letters.
Usage: build_book_finder.py
Reads books/clean/english/*.txt (one copy of each work, see WORKS) and books/clean/letters/letters-english.jsonl;
writes library/books.sqlite and library/books-vectors.npy. Both hold the full text of his books and letters and are kept
out of git. Runs on the processor, offline."""
import json
import pathlib
import re
import sqlite3
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from book_finder import DB_PATH, VEC_PATH, Encoder, ROOT  # noqa: E402

BOOKS = ROOT / "books" / "clean" / "english"
LETTERS = ROOT / "books" / "clean" / "letters" / "letters-english.jsonl"

# One copy of each work (books/LIST.md says which files repeat which). The Will to Power is indexed but flagged.
WORKS = {
    "pg51356": ("The Birth of Tragedy", 1872, ""),
    "pg51580": ("On the Future of our Educational Institutions; Homer and Classical Philology", 1872, ""),
    "pg51548": ("Early Greek Philosophy and other essays", 1873, ""),
    "pg51710": ("Thoughts out of Season, part I", 1873, ""),
    "pg38226": ("Thoughts out of Season, part II", 1874, ""),
    "pg51935": ("Human, All Too Human, part 1", 1878, ""),
    "pg37841": ("Human, All Too Human, part 2", 1879, ""),
    "pg39955": ("The Dawn of Day", 1881, ""),
    "pg52881": ("The Joyful Wisdom", 1882, ""),
    "pg1998": ("Thus Spake Zarathustra", 1883, ""),
    "pg4363": ("Beyond Good and Evil", 1886, ""),
    "pg52319": ("The Genealogy of Morals", 1887, ""),
    "pg52166": ("The Case of Wagner; Nietzsche contra Wagner; We Philologists", 1888, ""),
    "pg52263": ("Twilight of the Idols; The Antichrist", 1888, ""),
    "pg52190": ("Ecce Homo; poems", 1888, ""),
    "pg52914": ("The Will to Power, books I and II (put together by others after his death)", 1888, "will_to_power"),
    "pg52915": ("The Will to Power, books III and IV (put together by others after his death)", 1888, "will_to_power"),
}
MIN_WORDS, MAX_WORDS = 80, 260

# Volumes that hold more than one work: (first line, the text that line must hold, name of the part, year or None).
# Each part is cut into passages on its own, so no passage runs from one work into the next. The line numbers fit only
# the clean files with the fingerprints in books/clean/how-cut/; the check below stops the build if a line differs.
NOT_HIS_BOOK = "not published by him"
PARTS = {
    "pg51580": [(1, "PREFACE.", "On the Future of our Educational Institutions", 1872),
                (3389, "HOMER AND CLASSICAL PHILOLOGY.", "Homer and Classical Philology", 1869)],
    "pg51548": [(1, "THE GREEK STATE", f"The Greek State ({NOT_HIS_BOOK})", None),
                (399, "THE GREEK WOMAN", f"The Greek Woman ({NOT_HIS_BOOK})", None),
                (533, "ON MUSIC AND WORDS", f"On Music and Words ({NOT_HIS_BOOK})", None),
                (993, "HOMER'S CONTEST", f"Homer's Contest ({NOT_HIS_BOOK})", None),
                (1277, "THE RELATION OF SCHOPENHAUER'S PHILOSOPHY TO A GERMAN CULTURE",
                 f"The Relation of Schopenhauer's Philosophy to a German Culture ({NOT_HIS_BOOK})", None),
                (1401, "PHILOSOPHY DURING THE TRAGIC AGE OF THE GREEKS",
                 f"Philosophy during the Tragic Age of the Greeks ({NOT_HIS_BOOK})", None),
                (3907, "ON TRUTH AND FALSITY IN THEIR ULTRAMORAL SENSE",
                 f"On Truth and Falsity in their Ultramoral Sense ({NOT_HIS_BOOK})", None)],
    "pg51710": [(1, "DAVID STRAUSS,", "David Strauss, the Confessor and the Writer", 1873),
                (2352, "RICHARD WAGNER IN BAYREUTH.", "Richard Wagner in Bayreuth", 1876)],
    "pg38226": [(1, "THE USE AND ABUSE OF HISTORY.", "The Use and Abuse of History", 1874),
                (2445, "SCHOPENHAUER AS EDUCATOR.", "Schopenhauer as Educator", 1874)],
    "pg37841": [(1, "PREFACE.", "Human, All Too Human, part 2: the preface of 1886", 1886),
                (242, "PART I. MISCELLANEOUS MAXIMS AND OPINIONS.", "Miscellaneous Maxims and Opinions", 1879),
                (5462, "PART II. THE WANDERER AND HIS SHADOW.", "The Wanderer and His Shadow", 1880)],
    "pg52319": [(1, "PREFACE.", "The Genealogy of Morals", 1887),
                (4949, "1.", f"Peoples and Countries (notes; {NOT_HIS_BOOK})", None)],
    "pg52166": [(1, "THE CASE OF WAGNER", "The Case of Wagner", 1888),
                (1318, "NIETZSCHE _CONTRA_ WAGNER", "Nietzsche contra Wagner", 1888),
                (2002, "SELECTED APHORISMS",
                 f"Selected aphorisms looking back on his friendship with Wagner (notes; {NOT_HIS_BOOK})", None),
                (2625, "WE PHILOLOGISTS", f"We Philologists (notes from his Basel years; {NOT_HIS_BOOK})", None)],
    "pg52263": [(1, "THE TWILIGHT OF THE IDOLS", "Twilight of the Idols", 1888),
                (3306, "THE ANTICHRIST", "The Antichrist", 1888),
                (6061, "I. ETERNAL RECURRENCE", f"Notes on the Eternal Recurrence ({NOT_HIS_BOOK})", None),
                (6672, "EXPLANATORY NOTES TO “THUS SPAKE ZARATHUSTRA”",
                 f"Notes on Thus Spake Zarathustra ({NOT_HIS_BOOK})", None)],
    "pg52190": [(1, "PREFACE", "Ecce Homo", 1888),
                (3587, "SONGS, EPIGRAMS, ETC.", "Poems: songs and epigrams", None),
                (4428, "DIONYSUS-DITHYRAMBS", "Dionysus-Dithyrambs", 1888),
                (4909, "FRAGMENTS OF DIONYSUS-DITHYRAMBS",
                 f"Fragments of the Dionysus-Dithyrambs, with speeches, parables and similes ({NOT_HIS_BOOK})", None)],
}


def parts(file, work, year, text):
    """The volume cut into its works: (name, year, text) for each."""
    if file not in PARTS:
        return [(work, year, text)]
    lines = text.split("\n")
    spec = PARTS[file]
    out = []
    for i, (first, must, name, yr) in enumerate(spec):
        if lines[first - 1].strip() != must:
            raise SystemExit(f"{file} line {first} is {lines[first - 1].strip()!r}, not {must!r}: the file has changed")
        last = spec[i + 1][0] - 1 if i + 1 < len(spec) else len(lines)
        out.append((name, yr, "\n".join(lines[first - 1:last])))
    return out


def passages(text):
    """Paragraphs joined until a passage has at least MIN_WORDS words; long paragraphs cut at sentence ends."""
    paras = [" ".join(p.split()) for p in re.split(r"\n\s*\n", text) if p.strip()]
    pieces = []
    for p in paras:
        words = p.split()
        if len(words) <= MAX_WORDS:
            pieces.append(p)
            continue
        cur = []
        for sent in re.split(r"(?<=[.!?])\s+(?=[A-Z\"'(])", p):
            cur.append(sent)
            if sum(len(s.split()) for s in cur) >= 200:
                pieces.append(" ".join(cur))
                cur = []
        if cur:
            pieces.append(" ".join(cur))
    out, cur = [], []
    for p in pieces:
        cur.append(p)
        if sum(len(x.split()) for x in cur) >= MIN_WORDS:
            out.append("\n\n".join(cur))
            cur = []
    if cur:
        if out and sum(len(x.split()) for x in cur) < MIN_WORDS // 2:
            out[-1] += "\n\n" + "\n\n".join(cur)
        else:
            out.append("\n\n".join(cur))
    return out


def main():
    rows = []
    for file, (work, year, flag) in WORKS.items():
        text = (BOOKS / f"{file}.txt").read_text(encoding="utf-8")
        for name, yr, part in parts(file, work, year, text):
            for p in passages(part):
                rows.append(("book", file, work, name, yr, flag, p))
    for line in LETTERS.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        label = f"Letter to {r['to']}, {r['date']}"
        flag = "sister_edition" if r["sister_edition"] else ""
        for p in passages(r["text"]):
            rows.append(("letter", r["id"], "Letters", label, r["year"], flag, p))
    print(f"{len(rows)} passages", flush=True)

    t0 = time.time()
    enc = Encoder()
    vecs = enc.encode([r[6] for r in rows], "passage")
    print(f"vectors made in {time.time() - t0:.0f} s", flush=True)

    tmp_db = DB_PATH.with_suffix(".sqlite.tmp")
    tmp_db.unlink(missing_ok=True)
    con = sqlite3.connect(tmp_db)
    con.execute("CREATE TABLE passages (id INTEGER PRIMARY KEY, kind TEXT, file TEXT, work TEXT, label TEXT, "
                "year INTEGER, flag TEXT, text TEXT)")
    con.executemany("INSERT INTO passages (id, kind, file, work, label, year, flag, text) VALUES (?,?,?,?,?,?,?,?)",
                    [(i,) + r for i, r in enumerate(rows)])
    con.execute("CREATE VIRTUAL TABLE passages_fts USING fts5(text, content='passages', content_rowid='id')")
    con.execute("INSERT INTO passages_fts (rowid, text) SELECT id, text FROM passages")
    con.commit()
    con.close()
    np.save(VEC_PATH.with_suffix(".tmp.npy"), vecs)
    tmp_db.replace(DB_PATH)
    VEC_PATH.with_suffix(".tmp.npy").replace(VEC_PATH)
    print(f"wrote {DB_PATH.name} and {VEC_PATH.name}")


if __name__ == "__main__":
    sys.exit(main())
