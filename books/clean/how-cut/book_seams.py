"""Show every place a cut touches the inside of a book, so wrongly removed text can be spotted.
Usage: book_seams.py <settings folder> <source folder> <mode> [name ...]
mode "gaps": for each interior cut, the kept line before, the first and last removed line, the kept line after.
mode "marks": every footnote-marker match in kept lines, with 25 characters either side."""
import json
import pathlib
import re
import sys

settings, source, mode = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
names = set(sys.argv[4:])
for cfg_path in sorted(settings.glob("*.json")):
    if names and cfg_path.stem not in names:
        continue
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    lines = (source / cfg["file"]).read_text(encoding="utf-8").split("\n")
    keep = set()
    for a, b in cfg["keep"]:
        keep.update(range(a, b + 1))
    for a, b in cfg.get("remove_inside") or []:
        keep.difference_update(range(a, b + 1))
    first, last = min(keep), max(keep)
    print("=" * 6, cfg["file"])
    if mode == "gaps":
        n = first
        while n <= last:
            if n in keep:
                n += 1
                continue
            a = n
            while n not in keep:
                n += 1
            b = n - 1
            def show(tag, k):
                print(f"  {tag} {k}: {lines[k - 1].strip()[:95]}")
            show("keep", a - 1)
            show(" cut", a)
            if b > a:
                if b - a > 1:
                    print(f"       ... {b - a - 1} more cut lines")
                show(" cut", b)
            show("keep", b + 1)
            print()
    else:
        rx = cfg.get("footnote_marker_regex")
        if not rx:
            continue
        for k in sorted(keep):
            for m in re.finditer(rx, lines[k - 1]):
                s = lines[k - 1]
                print(f"  {k}: ...{s[max(0, m.start() - 25):m.start()]}<<{m.group()}>>{s[m.end():m.end() + 25]}")
