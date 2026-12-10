"""Builds the list of page titles his library is looked up in, from the Wikipedia files that fetch_wikipedia.bat
brought. Run it once after the download, and again whenever a file has changed. Nothing here uses the network.

Usage:  .venv\\Scripts\\python.exe library\\build_library.py

It writes library\\titles.sqlite: for every page its title, which Wikipedia it is in, and where in that file its text
starts. A Wikipedia whose file is still downloading is left out and named, so run this again once it is there.
"""
import bz2
import sqlite3
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
WIKIS = {       # the name used in his memory, the file names, and the size each file has when it is whole
    "simple": ("simplewiki-20261201-pages-articles-multistream", 5283145, 391867777),
    "en": ("enwiki-20261201-pages-articles-multistream", 286507574, 27131096080),
}
# Pages that are not articles: talk, help, templates, files and the like.
NOT_ARTICLES = ("talk:", "user:", "user talk:", "wikipedia:", "wikipedia talk:", "file:", "file talk:", "mediawiki:",
                "mediawiki talk:", "template:", "template talk:", "help:", "help talk:", "category:", "category talk:",
                "portal:", "portal talk:", "draft:", "draft talk:", "timedtext:", "timedtext talk:", "module:",
                "module talk:", "book:", "book talk:", "mos:", "wp:", "h:", "cat:", "t:", "p:")


def fold(title: str) -> str:
    """The same folding eyes.py uses for names: case and spacing do not count."""
    return " ".join(title.replace("_", " ").split()).casefold()


def titles(index: Path):
    """Every article title in one index file, with where its text starts. A line reads offset:page number:title."""
    with bz2.open(index, "rt", encoding="utf-8", errors="replace") as lines:
        for line in lines:
            parts = line.rstrip("\n").split(":", 2)
            if len(parts) == 3 and parts[0].isdigit() and parts[2]:
                title = parts[2].replace("&amp;", "&").replace("&quot;", '"')
                key = fold(title)
                if key and not key.startswith(NOT_ARTICLES):
                    yield key, title, int(parts[0])


def main():
    folder = HERE / "wikipedia"
    out, fresh = HERE / "titles.sqlite", HERE / "titles.sqlite.new"
    fresh.unlink(missing_ok=True)
    db = sqlite3.connect(fresh)
    db.execute("PRAGMA journal_mode = OFF")
    db.execute("PRAGMA synchronous = OFF")
    db.execute("CREATE TABLE titles (key TEXT NOT NULL, title TEXT NOT NULL, wiki TEXT NOT NULL, at INTEGER NOT NULL)")
    db.execute("CREATE TABLE wikis (wiki TEXT PRIMARY KEY, file TEXT NOT NULL, pages INTEGER NOT NULL)")
    took = 0
    for wiki, (stem, index_size, dump_size) in WIKIS.items():
        index, dump = folder / f"{stem}-index.txt.bz2", folder / f"{stem}.xml.bz2"
        if not (index.is_file() and index.stat().st_size == index_size and dump.is_file() and dump.stat().st_size == dump_size):
            print(f"{wiki}: left out, its files are not whole yet ({dump.name})", flush=True)
            continue
        started, count, batch = time.time(), 0, []
        for row in titles(index):
            batch.append((row[0], row[1], wiki, row[2]))
            if len(batch) >= 200_000:
                db.executemany("INSERT INTO titles VALUES (?, ?, ?, ?)", batch)
                count, batch = count + len(batch), []
                print(f"{wiki}: {count:,} titles", end="\r", flush=True)
        db.executemany("INSERT INTO titles VALUES (?, ?, ?, ?)", batch)
        count += len(batch)
        db.execute("INSERT INTO wikis VALUES (?, ?, ?)", (wiki, dump.name, count))
        db.commit()
        took += 1
        print(f"{wiki}: {count:,} titles in {time.time() - started:.0f} s          ", flush=True)
    if not took:
        db.close()
        fresh.unlink(missing_ok=True)
        sys.exit("No Wikipedia file is whole yet. Run library\\fetch_wikipedia.bat first.")
    print("sorting the titles ...", flush=True)
    db.execute("CREATE INDEX by_key ON titles (key)")
    db.commit()
    db.close()
    fresh.replace(out)
    print(f"wrote {out} ({out.stat().st_size / 1e6:,.0f} MB)")


if __name__ == "__main__":
    main()
