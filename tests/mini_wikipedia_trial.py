"""Reads names in the mini English Wikipedia (the Kiwix file) the way a given copy of eyes.py does, alone, with no
Simple English Wikipedia before it, and prints what he would keep, to be read by a person.
Nothing here uses the camera, his memory or the network. The rules and the result of record are in
tests\\mini_wikipedia_trial.md, which also holds the two fresh lists this script reads.

Usage: mini_wikipedia_trial.py <folder with eyes.py> <library folder> (--trial | --spent | name ...) [--follow]
  --trial   lists Z and P from mini_wikipedia_trial.md: read ONCE, for the result of record (follows words as well)
  --spent   the names of the earlier trials and the probes, which may be read as often as needed while mending
  --follow  also follows the words met, as the program does: in order, until LIBRARY_MET of them give a new page
"""
import importlib.util
import os
import queue
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def fresh_lists() -> list[tuple[str, list[str]]]:
    text = (HERE / "mini_wikipedia_trial.md").read_text(encoding="utf-8")
    lists = []
    for label in ("Z", "P"):
        part = text.split(f"**List {label}:", 1)[1].split("\n\n", 2)[1]
        lists.append((label, [name.strip() for name in part.replace("\n", " ").split(",") if name.strip()]))
    return lists


def spent_lists() -> list[tuple[str, list[str]]]:
    spec = importlib.util.spec_from_file_location("library_pilot", str(HERE / "library_pilot.py"))
    pilot = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pilot)
    probes = ["table", "cup", "fan", "fridge", "sofa", "water dispenser", "swivel chair", "Friedrich Nietzsche",
              "Albert Einstein"]
    return [("probes", probes), ("NAMES", pilot.NAMES), ("A", pilot.LIST_A), ("A2", pilot.LIST_A2),
            ("A3", pilot.LIST_A3), ("B", pilot.LIST_B)]


def main():
    args = sys.argv[1:]
    trial, spent = "--trial" in args, "--spent" in args
    follow = trial or "--follow" in args
    args = [arg for arg in args if arg not in ("--trial", "--spent", "--follow")]
    os.environ.setdefault("HF_HOME", r"D:\Client\Eyes\models")
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    spec = importlib.util.spec_from_file_location("eyes", str(Path(args[0]) / "eyes.py"))
    eyes = importlib.util.module_from_spec(spec)
    sys.modules["eyes"] = eyes
    spec.loader.exec_module(eyes)
    eyes.LIBRARY_WIKIS = ("mini",)               # the mini file alone, whatever the program ships with
    library = eyes.Library(Path(args[1]), queue.Queue())
    until = time.time() + 60
    while library.state == "loading" and time.time() < until:
        time.sleep(0.1)
    print(f"library: {library.state}, {library.pages:,} pages in {sorted(library.files)}")
    if library.state != "ready" or "mini" not in library.zim:
        sys.exit("the mini file did not open")
    lists = fresh_lists() if trial else spent_lists() if spent else [("", args[2:])]
    followed = 0
    for label, names in lists:
        kept = linked = 0
        why_counts: dict[str, int] = {}
        slowest = 0.0
        if label:
            print(f"\n================ list {label} ({len(names)} names) ================")
        for name in names:
            started = time.time()
            page, why = library.look_up(name)
            took = time.time() - started
            slowest = max(slowest, took)
            if page:
                kept += 1
                linked += bool(page["links"])
                print(f"\n{name!r} -> {page['wiki']}: {page['title']!r} ({took * 1000:.0f} ms, {len(page['text'])} letters)\n"
                      f"    {page['text']}\n    words met: {page['links']}")
                have, met = {eyes.fold(page["title"])}, 0
                for word in page["links"] if follow else []:
                    if met >= eyes.LIBRARY_MET:
                        break
                    started = time.time()
                    other, why = library.look_up(word)
                    took = time.time() - started
                    slowest = max(slowest, took)
                    if other and eyes.fold(other["title"]) not in have:
                        have.add(eyes.fold(other["title"]))
                        met += 1
                        followed += 1
                        print(f"      followed {word!r} -> {other['title']!r} ({took * 1000:.0f} ms)\n          {other['text']}")
                    else:
                        print(f"      followed {word!r} -> nothing new: {why or 'read already'} ({took * 1000:.0f} ms)")
            else:
                why_counts[why] = why_counts.get(why, 0) + 1
                print(f"\n{name!r} -> nothing kept: {why} ({took * 1000:.0f} ms)")
        print(f"\nlist {label or '(names)'}: text kept for {kept} of {len(names)}; with words to follow: {linked} of {kept}; "
              f"nothing kept: {why_counts or 'none'}; slowest lookup: {slowest * 1000:.0f} ms")
    if follow:
        print(f"\nwords followed that gave a new page: {followed}")


if __name__ == "__main__":
    main()
