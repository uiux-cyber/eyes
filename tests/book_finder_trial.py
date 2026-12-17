"""Run the book finder trial written in tests/book_finder_trial.md (questions and pass lines fixed before the run).
Usage: book_finder_trial.py <log file>"""
import os
import pathlib
import sys
import time

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["CUDA_VISIBLE_DEVICES"] = ""
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "library"))
from book_finder import BookFinder  # noqa: E402

QUESTIONS = [
    ("God is dead; the madman in the market place with a lantern", {"pg52881", "pg1998"}),
    ("living the same life over and over again, eternally", {"pg52881", "pg1998", "pg52190"}),
    ("what does not kill him makes him stronger", {"pg52263", "pg52190"}),
    ("master morality and slave morality", {"pg4363", "pg52319"}),
    ("Apollo and Dionysus in Greek tragedy", {"pg51356"}),
    ("the use and disadvantage of history for life", {"pg38226"}),
    ("Schopenhauer as a teacher and educator", {"pg38226"}),
    ("bad conscience, guilt and debt, punishment", {"pg52319"}),
    ("man is a rope stretched between the animal and the superman", {"pg1998"}),
    ("why I am so wise, why I write such good books", {"pg52190"}),
    ("Wagner's music as decadence and sickness", {"pg52166"}),
    ("Christianity, priests and the revolt of the weak against the strong", {"pg52263", "pg52319", "pg4363"}),
    ("loving one's fate, amor fati", {"pg52881", "pg52190"}),
    ("my eyes and headaches; I can hardly read or write", {"letters"}),
    ("the arcades and the beautiful autumn in Turin", {"letters"}),
    ("Heraclitus and the philosophers before Socrates", {"pg51548"}),
    ("the future of German schools and universities", {"pg51580"}),
    ("truth as a mobile army of metaphors", {"pg51548"}),
    ("the free spirit who has broken with tradition", {"pg51935", "pg37841", "pg4363"}),
    ("the morality of custom and the prejudices of morality", {"pg39955"}),
    ("I gave up my professorship at Basle because of my health", {"letters", "pg52190"}),
]


def where(hit):
    return "letters" if hit["kind"] == "letter" else hit["file"]


def main():
    log = open(sys.argv[1], "w", encoding="utf-8")

    def out(s=""):
        print(s)
        log.write(s + "\n")

    t0 = time.time()
    finder = BookFinder()
    out(f"{len(finder.rows)} passages; model and index loaded in {time.time() - t0:.1f} s")
    finder.search("warm-up", k=1)
    top3, leaks, unlabelled, times = 0, 0, 0, []
    for n, (q, good) in enumerate(QUESTIONS, 1):
        t = time.time()
        hits = finder.search(q, k=5)
        times.append(time.time() - t)
        found = [where(h) for h in hits]
        ok = any(f in good for f in found[:3])
        top3 += ok
        leaks += sum(1 for h in hits if h["flag"] in ("will_to_power", "sister_edition"))
        unlabelled += sum(1 for h in hits if not h["work"] or (h["kind"] == "letter" and not h["label"]))
        out(f"\n{n}. {q}  -> {'HIT' if ok else 'MISS'} (counts: {', '.join(sorted(good))})")
        for i, h in enumerate(hits, 1):
            lab = h["label"] or h["work"]
            out(f"   {i}. [{where(h)}] {lab} ({h['score']:.3f}): {' '.join(h['text'].split())[:150]}")
    out("\nPASS LINES")
    out(f"1. hit in first 3 for {top3} of {len(QUESTIONS)} (needs 17): {'PASS' if top3 >= 17 else 'FAIL'}")
    out(f"2. Will to Power or sister-edition passages in first 5, default settings: {leaks} (needs 0): "
        f"{'PASS' if leaks == 0 else 'FAIL'}")
    out(f"3. passages without a work name, or letters without addressee and date: {unlabelled}: "
        f"{'PASS' if unlabelled == 0 else 'FAIL'}")
    out(f"4. slowest search {max(times):.2f} s, mean {sum(times) / len(times):.2f} s (needs under 2 s): "
        f"{'PASS' if max(times) < 2 else 'FAIL'}")
    with_wtp = finder.search("the will to power as the essence of life", k=5, include=("will_to_power",))
    out(f"\nwith Will to Power asked for, it can appear: {sum(h['flag'] == 'will_to_power' for h in with_wtp)} of 5")
    log.close()


if __name__ == "__main__":
    main()
