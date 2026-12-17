"""Shared helpers for cutting the 1921 Selected Letters scan text: page furniture and page-bottom blocks."""
import re

def norm(s):
    return " ".join(s.split())

EVEN = re.compile(r"^\S{0,4}\d{0,3}\S{0,2}\s*SELECTED\s?LET\s?TE\S{1,3}(\s+\S\S)?'?$", re.I)
ODD = re.compile(r"^[FP]\s?\S.{0,22}?N\s?I\s?E\s?T\s?Z\s?S\s?C\s?\S\s?\S?\s*\d{1,3}$")
BARE = re.compile(r"^(\d{1,3}|[ivxl]{1,4})$")

def furniture(lines, first, extra):
    """Line numbers (1-based) of running heads and bare page numbers from line `first` on."""
    out = set(extra)
    for i, l in enumerate(lines, 1):
        if i < first:
            continue
        s = norm(l)
        if s and (EVEN.match(s) or (ODD.match(s) and len(s) <= 40) or BARE.match(s)):
            out.add(i)
    return out

def pages(lines, first, furn):
    """Split into pages at running heads; each page is a list of blocks, each block a list of line numbers."""
    heads = sorted(i for i in furn if not BARE.match(norm(lines[i - 1])))
    bounds = [first] + [h for h in heads if h > first] + [len(lines) + 1]
    out = []
    for a, b in zip(bounds, bounds[1:]):
        blocks, cur = [], []
        for i in range(a, b):
            s = norm(lines[i - 1])
            if i in furn or not s:
                if cur:
                    blocks.append(cur)
                    cur = []
                continue
            cur.append(i)
        if cur:
            blocks.append(cur)
        out.append((a, blocks))
    return out

FN_START = re.compile(
    r"^(?:\.\s)?(?:['‘’\"“”\*•\^§†°]+\s?(?=\S)|\d{1,2}(?=[A-Z'\"“‘])|\d\s(?=[A-Z][a-z])|[a-z]{1,2}(?=[A-Z'\"“‘])"
    r"|[A-Z](?=[A-Z][a-z])|-(?=[A-Z]))"
)
