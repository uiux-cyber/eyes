"""Make clean copies of book files from cut settings, without touching the originals.
Usage: book_cut.py <settings folder> <source folder> <output folder>
Each settings file (<name>.json) gives "keep" and "remove_inside" line ranges (1-based, inclusive) and an optional
"footnote_marker_regex" whose matches are deleted from the kept text."""
import json
import pathlib
import re
import sys

settings, source, output = (pathlib.Path(p) for p in sys.argv[1:4])
output.mkdir(parents=True, exist_ok=True)
for cfg_path in sorted(settings.glob("*.json")):
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    src = source / cfg["file"]
    lines = src.read_text(encoding="utf-8", errors="strict").split("\n")
    keep = set()
    for a, b in cfg["keep"]:
        keep.update(range(a, b + 1))
    for a, b in cfg.get("remove_inside") or []:
        keep.difference_update(range(a, b + 1))
    marker = cfg.get("footnote_marker_regex")
    cuts = {}
    for n, s in cfg.get("delete_strings") or []:
        cuts.setdefault(n, []).append(s)
    out, removed_markers = [], 0
    for n in sorted(keep):
        if not 1 <= n <= len(lines):
            raise SystemExit(f"{cfg['file']}: line {n} is outside the file ({len(lines)} lines)")
        text = lines[n - 1]
        for s in cuts.pop(n, []):
            if text.count(s) != 1:
                raise SystemExit(f"{cfg['file']}: line {n} does not hold {s!r} exactly once")
            text = text.replace(s, "")
        if marker:
            text, k = re.subn(marker, "", text)
            removed_markers += k
        out.append(text.rstrip())
    if cuts:
        raise SystemExit(f"{cfg['file']}: delete_strings on lines that are not kept: {sorted(cuts)}")
    body = re.sub(r"\n{4,}", "\n\n\n", "\n".join(out)).strip("\n") + "\n"
    (output / cfg["file"]).write_text(body, encoding="utf-8", newline="\n")
    print(f"{cfg['file']}: kept {len(keep)} of {len(lines)} lines, {removed_markers} footnote markers removed")
