"""Lists the titles of the pages about people in a Wikipedia file, for the mini reader in eyes.py, which holds back any
page whose title is on the list. Nothing here uses the network.

Usage:  .venv\\Scripts\\python.exe library\\build_people.py scan [en|simple]
        .venv\\Scripts\\python.exe library\\build_people.py list <kinds> [en|simple]

"scan" reads the whole file once, on all but two of the processor's threads, and writes a working file beside it
(library\\wikipedia\\people-<wiki>.work.sqlite). For each page that may be about a person it notes which kinds of mark
say so, and it notes every title that only sends the reader on to another page.

"list" writes the list the reader opens (library\\wikipedia\\people-<wiki>.sqlite) from the working file: the pages
with any of the given kinds of mark (a sum of the numbers below), and the titles that send on to them and that the
mini file has as pages of their own, which are pages renamed since the mini file was made.
"""
import bz2
import multiprocessing
import re
import sqlite3
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE / "wikipedia"
WIKIS = {"simple": "simplewiki-20261201-pages-articles-multistream", "en": "enwiki-20261201-pages-articles-multistream"}
ZIM = FOLDER / "wikipedia_en_all_mini_2026-09.zim"

# The kinds of mark, as numbers that add up. PERSON and MANY are copies of Library.PERSON and Library.MANY in eyes.py,
# the rule the program uses today for Simple English (tests\people_list_check.py checks that they are the same).
PERSON = re.compile(r"\[\[\s*Category\s*:\s*(?:Living people|Possibly living people|\d{1,4}s? (?:BC )?births|"
                    r"\d{1,4}s? (?:BC )?deaths|Year of (?:birth|death) [^\]|]*)\s*(?:\|[^\]]*)?\]\]", re.I)
MANY = re.compile(r"\{\{\s*(?:[^{}|]*disambig[^{}|]*|dab|disamb|hndis|geodis|numberdis|schooldis|roaddis|surname|"
                  r"given name)\s*(?:\|[^{}]*)?\}\}", re.I)
KINDS = (
    (1, "the program's rule", PERSON),
    (2, "births or deaths by century", re.compile(
        r"\[\[\s*Category\s*:\s*\d{1,2}(?:st|nd|rd|th)[- ]century (?:BC |BCE )?(?:births|deaths)\s*(?:\|[^\]]*)?\]\]",
        re.I)),
    (4, "place or date of birth or death unknown", re.compile(
        r"\[\[\s*Category\s*:\s*(?:Place|Date) of (?:birth|death) [^\]|]*(?:\|[^\]]*)?\]\]", re.I)),
    (8, "a category with the word people", re.compile(
        r"\[\[\s*Category\s*:\s*[^\]|]*\bpeople\b[^\]|]*(?:\|[^\]]*)?\]\]", re.I)),
    (16, "sorted under a surname", re.compile(r"\{\{\s*DEFAULTSORT\s*:\s*[^{}|,]+,\s*[^{}|]+\}\}", re.I)),
    (32, "a fact box row for birth or death", re.compile(
        r"\|\s*(?:birth_date|death_date|birth_place|death_place)\s*=\s*[^\s|}]", re.I)),
)
MANY_KIND = 64
PAGE = re.compile(r"<page>(.*?)</page>", re.S)
TITLE = re.compile(r"<title>(.*?)</title>")
SPACE = re.compile(r"<ns>(\d+)</ns>")
ONWARD = re.compile(r'<redirect title="([^"]*)"')
TEXT = re.compile(r"<text[^>]*>(.*?)</text>", re.S)


def unescape(text: str) -> str:
    """The dump's XML escapes: what html.unescape gives for them, faster."""
    if "&" not in text:
        return text
    return text.replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"').replace("&#039;", "'").replace("&amp;", "&")


def streams(index: Path) -> list[int]:
    """Where each compressed stream of pages starts, from the index (offset:page number:title per line)."""
    starts, last = [], -1
    with bz2.open(index, "rt", encoding="utf-8", errors="replace") as lines:
        for line in lines:
            at = int(line.split(":", 1)[0])
            if at != last:
                starts.append(at)
                last = at
    return starts


def scan_part(job):
    """Reads streams [start, end) of the dump; writes what it finds to its own file and returns its counts."""
    number, dump, starts, end, out = job
    counts = {"articles": 0, "many": 0, "people": 0, "onward": 0}
    with open(dump, "rb") as file, open(out, "w", encoding="utf-8", newline="\n") as rows:
        for at, until in zip(starts, starts[1:] + [end]):
            file.seek(at)
            data = bz2.decompress(file.read(until - at)).decode("utf-8", "replace")
            for page in PAGE.findall(data):
                if SPACE.search(page).group(1) != "0":
                    continue
                title = unescape(TITLE.search(page).group(1))
                onward = ONWARD.search(page)
                if onward:
                    target = unescape(onward.group(1)).split("#", 1)[0].strip()
                    if target:
                        rows.write(f"R\t{title}\t{target}\n")
                        counts["onward"] += 1
                    continue
                found = TEXT.search(page)
                text = unescape(found.group(1)) if found else ""
                kinds = sum(number for number, _, rule in KINDS if rule.search(text))
                many = bool(MANY.search(text))
                counts["articles"] += 1
                counts["many"] += many
                counts["people"] += bool(kinds & 1) and not many
                if kinds or many:
                    rows.write(f"P\t{title}\t{kinds | (MANY_KIND if many else 0)}\n")
    return number, counts


def scan(wiki: str):
    stem = WIKIS[wiki]
    dump, index = FOLDER / f"{stem}.xml.bz2", FOLDER / f"{stem}-index.txt.bz2"
    work, fresh = FOLDER / f"people-{wiki}.work.sqlite", FOLDER / f"people-{wiki}.work.sqlite.new"
    parts = FOLDER / f"people-{wiki}.parts"
    parts.mkdir(exist_ok=True)
    started = time.time()
    print(f"{wiki}: reading where the streams start ...", flush=True)
    starts = streams(index)
    size = dump.stat().st_size
    print(f"{wiki}: {len(starts):,} streams in {time.time() - started:.0f} s", flush=True)
    jobs, piece = [], max(1, len(starts) // 400)       # about 400 parts, so the threads stay busy to the end
    for number, first in enumerate(range(0, len(starts), piece)):
        chunk = starts[first:first + piece]
        end = starts[first + piece] if first + piece < len(starts) else size
        jobs.append((number, str(dump), chunk, end, str(parts / f"{number:04d}.tsv")))
    totals = {}
    workers = max(1, (multiprocessing.cpu_count() or 4) - 2)
    with multiprocessing.Pool(workers) as pool:
        for done, (number, counts) in enumerate(pool.imap_unordered(scan_part, jobs), 1):
            for key, value in counts.items():
                totals[key] = totals.get(key, 0) + value
            print(f"{wiki}: {done}/{len(jobs)} parts, {totals.get('articles', 0):,} pages, "
                  f"{time.time() - started:.0f} s", end="\r", flush=True)
    print(f"\n{wiki}: read in {time.time() - started:.0f} s: {totals}", flush=True)
    fresh.unlink(missing_ok=True)
    db = sqlite3.connect(fresh)
    db.execute("PRAGMA journal_mode = OFF")
    db.execute("PRAGMA synchronous = OFF")
    db.execute("CREATE TABLE pages (title TEXT PRIMARY KEY, kinds INTEGER NOT NULL) WITHOUT ROWID")
    db.execute("CREATE TABLE onward (title TEXT NOT NULL, target TEXT NOT NULL)")
    db.execute("CREATE TABLE about (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    for number in range(len(jobs)):
        pages, onward = [], []
        with open(parts / f"{number:04d}.tsv", encoding="utf-8") as rows:
            for row in rows:
                kind, title, rest = row.rstrip("\n").split("\t", 2)
                (pages if kind == "P" else onward).append((title, int(rest) if kind == "P" else rest))
        db.executemany("INSERT OR REPLACE INTO pages VALUES (?, ?)", pages)
        db.executemany("INSERT INTO onward VALUES (?, ?)", onward)
    db.executemany("INSERT INTO about VALUES (?, ?)", [("file", dump.name), *((k, str(v)) for k, v in totals.items())])
    db.commit()
    db.close()
    fresh.replace(work)
    for part in parts.glob("*.tsv"):
        part.unlink()
    parts.rmdir()
    print(f"wrote {work} ({work.stat().st_size / 1e6:,.0f} MB) in {time.time() - started:.0f} s", flush=True)


def make_list(wiki: str, kinds: int):
    work = FOLDER / f"people-{wiki}.work.sqlite"
    out, fresh = FOLDER / f"people-{wiki}.sqlite", FOLDER / f"people-{wiki}.sqlite.new"
    db = sqlite3.connect(work.resolve().as_uri() + "?mode=ro", uri=True)
    pages = [title for title, in db.execute("SELECT title FROM pages WHERE kinds & ?", (kinds,))]
    sent = db.execute("SELECT o.title FROM onward o JOIN pages p ON p.title = o.target WHERE p.kinds & ?", (kinds,))
    from libzim.reader import Archive                # reads the Kiwix file; it opens no connection
    zim, renamed = Archive(str(ZIM)), []
    for title, in sent:
        path = title.replace(" ", "_")
        if zim.has_entry_by_path(path) and not zim.get_entry_by_path(path).is_redirect:
            renamed.append(title)
    about = dict(db.execute("SELECT key, value FROM about"))
    db.close()
    fresh.unlink(missing_ok=True)
    db = sqlite3.connect(fresh)
    db.execute("CREATE TABLE people (title TEXT PRIMARY KEY) WITHOUT ROWID")
    db.execute("CREATE TABLE about (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    db.executemany("INSERT OR IGNORE INTO people VALUES (?)", ((title,) for title in pages + renamed))
    about.update({"kinds": str(kinds), "pages": str(len(pages)), "renamed": str(len(renamed)), "mini file": ZIM.name})
    db.executemany("INSERT INTO about VALUES (?, ?)", about.items())
    db.commit()
    db.close()
    fresh.replace(out)
    print(f"wrote {out}: {len(pages):,} pages and {len(renamed):,} renamed titles ({out.stat().st_size / 1e6:,.0f} MB)")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "scan":
        scan(sys.argv[2] if len(sys.argv) > 2 else "en")
    elif len(sys.argv) >= 3 and sys.argv[1] == "list":
        make_list(sys.argv[3] if len(sys.argv) > 3 else "en", int(sys.argv[2]))
    else:
        sys.exit(__doc__)
