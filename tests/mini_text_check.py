"""Checks by machine the texts a copy of eyes.py keeps from the mini English Wikipedia, on the pages of the person
measurement's random samples that are not about people. Nothing is graded: it prints what looks wrong, to be read.

For each text kept it asks:
  - from: does it come from the page's first bold paragraph (or, with none in bold, the first that qualifies)?
  - stop: where it stops, does the paragraph go on with a new sentence, rather than a figure, a word in small letters
          or the middle of a word? (Texts cut at the length limit, ending in "…", are not asked.)
  - marks: is anything in it that should not be: a gap, empty brackets, markup, a pronunciation, a space before a stop?
  - colon: (since the fourth trial) does it stop before the paragraph's last sentence, which ends in a colon because a
           list follows? Such a text may not say what the thing is. A text with the list joined on is not flagged.

Usage: mini_text_check.py <folder with eyes.py> <library folder> <enwiki multistream .xml.bz2> seed [seed ...]
"""
import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("mini_person_gate", str(HERE / "mini_person_gate.py"))
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)

INVISIBLE = "[­​‎‏‪-‮⁦-⁩]"
MARKS = re.compile(r"\(\s*[;,]?\s*\)|\[|\]|\{|\}|\||&\w+;|&#|\s[,.;:!?](?!\.\.)|\(\s|\s\)|ˈ|ˌ|/[a-zəɪʊɛæɒʌ]+/|"
                   r"\bpronounced\b|\blisten\b|\s{2}|,,|;;|\.\.(?!\.)")


def paragraphs(eyes, library, title: str) -> list[tuple[bool, str]]:
    """(bold, text as the reader tidies it) for each paragraph of the page's opening."""
    L = eyes.Library
    zim = library.zim["mini"]
    entry = zim.get_entry_by_path(title.replace(" ", "_"))
    while entry.is_redirect:
        entry = entry.get_redirect_entry()
    opening = L._Opening(L.HOLE)
    opening.feed(bytes(entry.get_item().content).decode("utf-8", "replace"))
    found = []
    for block in opening.blocks:
        if block[0] != "p":
            continue
        para = re.sub(INVISIBLE, "", block[1])
        if hasattr(L, "SOUNDS"):
            para = L.SOUNDS.sub(L.HOLE, para)
        if hasattr(L, "POINTERS"):           # since the fourth trial
            para = L.POINTERS.sub("", para)
        para = L._loose_gaps(para)
        if hasattr(L._Opening, "MISSING"):
            para = para.replace(L._Opening.MISSING, L.HOLE)
        para = " ".join(para.split()).lstrip(L.HOLE + " ")
        if para:
            found.append((bool(block[3]), L._tidy(para)))
    return found


def check(eyes, library, title: str, text: str) -> list[str]:
    flags = []
    paras = paragraphs(eyes, library, title)
    capped = text.endswith(" …")
    core = text[:-2] if capped else text
    source = next((plain for bold, plain in paras if plain.startswith(core)), None)
    if source is None:                       # a few short items of a list joined on after a colon
        source = next((plain for bold, plain in paras if plain.endswith(":") and core.startswith(plain)), None)
        core = source if source is not None else core
    qualifying = [(bold, plain) for bold, plain in paras if len(plain) >= 40 and plain.lstrip("\"“‘'")[:1].isalnum()]
    first = next((plain for bold, plain in qualifying if bold), qualifying[0][1] if qualifying else None)
    if source is None:
        flags.append("from: not found as the start of any paragraph")
    elif source != first:
        flags.append("from: not the first bold paragraph; that one is: " + (first or "")[:160])
    else:                                    # the same question, without the reader's own test of what may be read
        earliest = next((plain for bold, plain in paras if bold), paras[0][1] if paras else None)
        if source != earliest:
            flags.append("from-any: an earlier paragraph was passed over: " + (earliest or "")[:160])
    if source is not None and not capped:
        rest = source[len(core):]
        if rest and not re.match(r"\s+[A-Z\"“‘(\[]", rest):
            flags.append("stop: the paragraph goes on: " + repr(rest[:60]))
        if rest.strip() and source.rstrip().endswith(":"):
            flags.append("colon: stops before a sentence that ends in a colon: " + repr(rest.strip()[-90:]))
    if MARKS.search(text) or eyes.Library.HOLE in text:
        flags.append("marks: " + repr(MARKS.search(text).group(0) if MARKS.search(text) else "gap"))
    if not re.search(r"[.!?…\"”')]$", text):
        flags.append("stop: does not end with a full stop")
    return flags


def main():
    eyes, library = gate.open_reader(sys.argv[1], sys.argv[2])
    trial = gate.trial_names()
    kept = flagged = 0
    kinds: dict[str, int] = {}
    for seed in [int(each) for each in sys.argv[4:]]:
        people, others, tries, skipped = gate.sample(eyes, Path(sys.argv[3]), seed, trial)
        print(f"\n======== seed {seed}: {len(others)} pages not about people (trial names left out: {len(skipped)})")
        for title in others:
            page, why = library._zim_page("mini", eyes.fold(title), title)
            if not page:
                continue
            kept += 1
            flags = check(eyes, library, page["title"], page["text"])
            if flags:
                flagged += 1
                for flag in flags:
                    kinds[flag.split(":")[0]] = kinds.get(flag.split(":")[0], 0) + 1
                print(f"\n{title!r} -> {page['title']!r}\n    {page['text']}")
                for flag in flags:
                    print(f"    !! {flag}")
    print(f"\ntexts kept: {kept}; flagged: {flagged}; flags by kind: {kinds}")


if __name__ == "__main__":
    main()
