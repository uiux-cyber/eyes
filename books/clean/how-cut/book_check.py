"""Search clean book copies for signs of text that is not Nietzsche's.
Usage: book_check.py <file> [<file> ...]
Prints every hit with its line number, grouped by kind, then a count per file."""
import re
import sys

CHECKS = {
    "year after 1888": r"\b(18(89|9\d)|19\d\d|20[0-2]\d)\b",
    "others named": r"\b(Levy|Ludovici|Zimmern|Kennedy|Mencken|Haussmann|Collins|Harvey|Cohn|Petre|M[uü]gge|Samuel|"
                    r"Magnus|Brahn|F[oö]rster|Gutenberg|Elisabeth|Overbeck|Gast|K[oö]selitz)\b",
    "translator or editor": r"(?i)\b(translat\w*|transl\.|editor\w*|edited|edition|transcri\w*|footnote\w*|"
                            r"\[?tr\.\]?|herausgeber\w*|anmerkung\w*|übersetz\w*)\b|—TR\b|\[Note",
    "about him": r"(?i)\b(posthumous\w*|my brother|nietzsche'?s|his (death|insanity|illness|sister|works)|"
                 r"archive|nachla(ss|ß))\b",
    "bracket note": r"\[[^\]]{0,3}\d+[^\]]{0,3}\]|\[[A-Z]\]|\{\d+\}",
}
for path in sys.argv[1:]:
    lines = open(path, encoding="utf-8").read().split("\n")
    total = 0
    print("=" * 8, path, len(lines), "lines")
    for kind, rx in CHECKS.items():
        hits = [(n, s) for n, s in enumerate(lines, 1) if re.search(rx, s)]
        total += len(hits)
        for n, s in hits:
            print(f"  [{kind}] {n}: {s.strip()[:110]}")
        if False:
            print(f"  [{kind}] ... {len(hits) - 12} more")
    print(f"  total hits: {total}")
