"""Helps grade a trial log of tests\\mini_wikipedia_trial*.py: runs the machine check of tests\\mini_text_check.py on
every text the log shows, kept and followed, against that page in the mini file. It looks no name up again: each text
and page title is taken from the log as it stands. What it flags is still read by a person.

Usage: mini_trial_grade.py <folder with eyes.py> <library folder> <trial log>
"""
import ast
import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("mini_text_check", str(HERE / "mini_text_check.py"))
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)


def texts(log: str):
    """(list, kind, name, page title, text) for each text the log shows."""
    lines, label, out = log.splitlines(), None, []
    for at, line in enumerate(lines):
        head = re.match(r"=+ list (\S+) ", line)
        if head:
            label = head.group(1)
        kept = re.match(r"^('.*'|\".*\") -> mini: ('.*'|\".*\") \(\d+ ms, \d+ letters\)$", line)
        if kept:
            out.append((label, "kept", ast.literal_eval(kept.group(1)), ast.literal_eval(kept.group(2)),
                        lines[at + 1].strip()))
        followed = re.match(r"^\s+followed ('.*'|\".*\") -> ('.*'|\".*\") \(\d+ ms\)$", line)
        if followed:
            out.append((label, "followed", ast.literal_eval(followed.group(1)), ast.literal_eval(followed.group(2)),
                        lines[at + 1].strip()))
    return out


def main():
    eyes, library = check.gate.open_reader(sys.argv[1], sys.argv[2])
    found = texts(Path(sys.argv[3]).read_text(encoding="utf-8"))
    counts: dict[tuple[str, str], int] = {}
    flagged = 0
    for label, kind, name, title, text in found:
        counts[(label, kind)] = counts.get((label, kind), 0) + 1
        flags = check.check(eyes, library, title, text)
        if flags:
            flagged += 1
            print(f"\n[{label}, {kind}] {name!r} -> {title!r}\n    {text}")
            for flag in flags:
                print(f"    !! {flag}")
    print(f"\ntexts read from the log: {dict(sorted(counts.items()))}; flagged: {flagged}")


if __name__ == "__main__":
    main()
