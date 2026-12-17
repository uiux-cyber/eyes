"""Measures how the scratch reader tells pages about people apart in the mini file, against the answer the raw English
Wikipedia's own categories give (the rule eyes.py uses today). Random pages, none from the trial lists.
Usage: mini_person_gate.py <folder with eyes.py> <library folder> <enwiki multistream .xml.bz2> [seed] [--texts]
  --texts  (since the fourth trial) also prints every text kept, in both halves, to be read by hand
Results of record (2026-12-10, before the trial run) are in tests\\mini_wikipedia_trial.md. Since 2026-12-11 the names of
the trials (tests\\mini_wikipedia_trial*.md) are kept out, and their count is printed. Since the third trial the sample
is drawn by sample(), which tests\\mini_text_check.py also uses; the pages drawn for a seed are the same as before.
Since the fourth trial the names of all four trials are kept out (checked to leave the spent seeds' samples as they were)."""
import bz2
import html
import importlib.util
import os
import queue
import random
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def open_reader(folder: str, library_folder: str):
    """The given copy of eyes.py, with the mini file alone."""
    os.environ.setdefault("HF_HOME", r"D:\Client\Eyes\models")
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    spec = importlib.util.spec_from_file_location("eyes", str(Path(folder) / "eyes.py"))
    eyes = importlib.util.module_from_spec(spec)
    sys.modules["eyes"] = eyes
    spec.loader.exec_module(eyes)
    eyes.LIBRARY_WIKIS = ("mini",)
    library = eyes.Library(Path(library_folder), queue.Queue())
    until = time.time() + 60
    while library.state == "loading" and time.time() < until:
        time.sleep(0.1)
    return eyes, library


def trial_names() -> set[str]:
    spec = importlib.util.spec_from_file_location("mini_trial4", str(HERE / "mini_wikipedia_trial4.py"))
    fourth = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fourth)
    return fourth.trial_names()


def sample(eyes, dump: Path, seed: int, trial: set[str]) -> tuple[list[str], list[str], int, list[str]]:
    """300 pages about people and 300 others, at random places in the dump, as the raw Wikipedia's categories say."""
    rng = random.Random(seed)
    size = dump.stat().st_size
    people, others, skipped = [], [], []
    magic = b"BZh91AY&SY"
    with open(dump, "rb") as file:
        tries = 0
        while (len(people) < 300 or len(others) < 300) and tries < 400:
            tries += 1
            file.seek(rng.randrange(0, size - 50_000_000))
            chunk = file.read(4_000_000)
            at = chunk.find(magic)
            if at < 0:
                continue
            file.seek(file.tell() - len(chunk) + at)
            unpack, parts = bz2.BZ2Decompressor(), []
            while not unpack.eof:
                block = file.read(1 << 18)
                if not block:
                    break
                parts.append(unpack.decompress(block))
            text = b"".join(parts).decode("utf-8", "replace")
            for page in re.findall(r"<page>(.*?)</page>", text, re.S):
                title = html.unescape(re.search(r"<title>(.*?)</title>", page).group(1))
                if re.search(r"<ns>(\d+)</ns>", page).group(1) != "0" or "<redirect" in page:
                    continue
                if title.lower() in trial:
                    skipped.append(title)
                    continue
                body = re.search(r"<text[^>]*>(.*?)</text>", page, re.S)
                markup = html.unescape(body.group(1)) if body else ""
                if eyes.Library.MANY.search(markup):
                    continue
                (people if eyes.Library.PERSON.search(markup) else others).append(title)
            people, others = people[:300], others[:300]
    return people, others, tries, skipped


def main():
    show = "--texts" in sys.argv
    args = [arg for arg in sys.argv if arg != "--texts"]
    eyes, library = open_reader(args[1], args[2])
    seed = int(args[4]) if len(args) > 4 else 20261210
    people, others, tries, skipped = sample(eyes, Path(args[3]), seed, trial_names())
    print(f"sampled {len(people)} pages about people and {len(others)} other pages ({tries} random places in the dump)")
    print(f"trial names met in the dump and left out: {len(skipped)}")
    for label, titles in (("about people", people), ("other", others)):
        counts, examples, texts = {}, {}, []
        for title in titles:
            page, why = library._zim_page("mini", eyes.fold(title), title)
            outcome = "text kept" if page else why
            counts[outcome] = counts.get(outcome, 0) + 1
            examples.setdefault(outcome, []).append(title)
            if page and show:
                texts.append(f"    {len(texts) + 1}. {title!r} -> {page['title']!r} :: {page['text']}")
        print(f"\n{label}: {counts}")
        for outcome, names in examples.items():
            if (label == "about people" and outcome == "text kept") or (label == "other" and outcome == "person"):
                print(f"  {outcome}: {names}")
        if show:
            print(f"  every text kept ({len(texts)}):")
            print("\n".join(texts))


if __name__ == "__main__":
    main()
