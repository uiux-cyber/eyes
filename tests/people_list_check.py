"""Checks library\\build_people.py against the program's own rule for pages about people.

Usage: people_list_check.py <folder with eyes.py> <library folder> simple
       people_list_check.py <folder with eyes.py> <library folder> seeds <seed> ...

"simple": reads the whole Simple English file a second way (one pass with xml.etree, nothing in parallel) and checks,
for every page, that the working file marks it with the program's rule exactly when Library.PERSON says so, and as a
page of many meanings exactly when Library.MANY says so; and that it holds the same titles that send on elsewhere.
"seeds": for the random samples of tests\\mini_person_gate.py (spent seeds only), checks that each title is marked with
the program's rule exactly when the gate's key says the page is about a person, and prints the titles of the "other"
pages that each wider kind of mark would add, with that page's categories, for reading.
Both first check that the builder's copies of the two rules are the program's.
"""
import bz2
import html
import importlib.util
import re
import sqlite3
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, str(path))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def check_simple(eyes, build, library: Path):
    work = sqlite3.connect((library / "wikipedia" / "people-simple.work.sqlite").resolve().as_uri() + "?mode=ro", uri=True)
    kinds = dict(work.execute("SELECT title, kinds FROM pages"))
    onward = set(work.execute("SELECT title, target FROM onward"))
    dump = library / "wikipedia" / f"{build.WIKIS['simple']}.xml.bz2"
    pages = wrong = 0
    seen = set()
    with bz2.open(dump, "rb") as stream:
        tag = lambda element: element.tag.rsplit("}", 1)[-1]
        for _, element in ET.iterparse(stream, events=("end",)):
            if tag(element) != "page":
                continue
            fields = {tag(child): child for child in element}
            if fields["ns"].text != "0":
                element.clear()
                continue
            title = fields["title"].text
            if "redirect" in fields:
                target = fields["redirect"].get("title", "").split("#", 1)[0].strip()
                if target:
                    seen.add((title, target))
            else:
                revision = {tag(child): child for child in fields["revision"]}
                text = revision["text"].text or ""
                pages += 1
                person, many = bool(eyes.Library.PERSON.search(text)), bool(eyes.Library.MANY.search(text))
                got = kinds.get(title, 0)
                if bool(got & 1) != person or bool(got & build.MANY_KIND) != many:
                    wrong += 1
                    if wrong <= 10:
                        print(f"  differs: {title!r} program person={person} many={many}, list kinds={got}")
            element.clear()
    print(f"simple: {pages:,} pages read a second way, {wrong} differ")
    print(f"simple: titles that send on: {len(seen):,} read a second way, {len(onward):,} in the working file, "
          f"{len(seen ^ onward)} differ {sorted(seen ^ onward)[:5]}")
    return wrong == 0 and seen == onward


def check_seeds(eyes, build, library: Path, seeds: list[int]):
    gate = load(HERE / "mini_person_gate.py", "mini_person_gate")
    third = load(HERE / "mini_wikipedia_trial3.py", "mini_trial3_names")
    names = third.trial_names()          # the names that were kept out when these seeds were drawn
    work = sqlite3.connect((library / "wikipedia" / "people-en.work.sqlite").resolve().as_uri() + "?mode=ro", uri=True)
    dump = library / "wikipedia" / f"{build.WIKIS['en']}.xml.bz2"
    ok = True
    added = {number: [] for number, _, _ in build.KINDS[1:]}
    for seed in seeds:
        people, others, tries, skipped = gate.sample(eyes, dump, seed, names)
        wrong = []
        for half, titles in (("people", people), ("other", others)):
            for title in titles:
                row = work.execute("SELECT kinds FROM pages WHERE title = ?", (title,)).fetchone()
                got = row[0] if row else 0
                if bool(got & 1) != (half == "people") or got & build.MANY_KIND:
                    wrong.append((half, title, got))
                if half == "other":
                    for number in added:
                        if got & number:
                            added[number].append((seed, title))
        print(f"seed {seed}: {len(people)} people, {len(others)} others; the list's mark differs from the key for "
              f"{len(wrong)} {wrong[:5]}")
        ok = ok and not wrong
    for number, label, _ in build.KINDS[1:]:
        print(f"\nkind {number} ({label}) would add {len(added[number])} of the 'other' pages:")
        for seed, title in added[number]:
            print(f"  {seed} {title}")
    return ok, added


def categories(markup: str) -> list[str]:
    return re.findall(r"\[\[\s*Category\s*:\s*([^\]|]+)", markup, re.I)


def main():
    eyes = load(Path(sys.argv[1]) / "eyes.py", "eyes")
    build = load(Path(sys.argv[2]) / "build_people.py", "build_people")
    library = Path(sys.argv[2])
    same = (build.PERSON.pattern == eyes.Library.PERSON.pattern and build.PERSON.flags == eyes.Library.PERSON.flags
            and build.MANY.pattern == eyes.Library.MANY.pattern and build.MANY.flags == eyes.Library.MANY.flags)
    print(f"the builder's copies of PERSON and MANY are the program's: {same}")
    if sys.argv[3] == "simple":
        ok = check_simple(eyes, build, library)
    else:
        ok, _ = check_seeds(eyes, build, library, [int(seed) for seed in sys.argv[4:]])
    print("PASS" if same and ok else "FAIL")


if __name__ == "__main__":
    main()
