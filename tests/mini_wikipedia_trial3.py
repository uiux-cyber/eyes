"""The third reading trial of the mini English Wikipedia: the first trial's script, unchanged, pointed at the lists in
tests\\mini_wikipedia_trial3.md. The lists of the first two trials count as spent here.

Usage: mini_wikipedia_trial3.py <folder with eyes.py> <library folder> (--trial | --spent | --names | name ...) [--follow]
  --trial   lists X and Q from mini_wikipedia_trial3.md: read ONCE, for the result of record (follows words as well)
  --spent   every earlier list and the probes, which may be read as often as needed while mending
  --names   prints the names --trial would read, and reads nothing
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("mini_trial2", str(HERE / "mini_wikipedia_trial2.py"))
second = importlib.util.module_from_spec(spec)
spec.loader.exec_module(second)
first = second.first
second_lists, second_spent = second.fresh_lists, second.spent_lists


def fresh_lists() -> list[tuple[str, list[str]]]:
    text = (HERE / "mini_wikipedia_trial3.md").read_text(encoding="utf-8")
    lists = []
    for label in ("X", "Q"):
        part = text.split(f"**List {label}:", 1)[1].split("\n\n", 2)[1]
        lists.append((label, [name.strip() for name in part.replace("\n", " ").split(",") if name.strip()]))
    return lists


def spent_lists() -> list[tuple[str, list[str]]]:
    return second_spent() + second_lists()


def trial_names() -> set[str]:
    """The names of all three trials, kept out of the random samples."""
    return {name.lower() for label, names in second.first_lists() + second_lists() + fresh_lists() for name in names}


first.fresh_lists, first.spent_lists = fresh_lists, spent_lists

if __name__ == "__main__":
    if "--names" in sys.argv:
        for label, names in fresh_lists():
            print(label, len(names), "|", ", ".join(names))
    else:
        first.main()
