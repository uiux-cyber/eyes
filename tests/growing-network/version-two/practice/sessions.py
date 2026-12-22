"""Practice only: the same days, but he is closed and opened again twice on each, and sleeps every time.
sessions.py <first> <last> <parts> [ways]"""
import os, sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, os.environ.get("NET", str(Path(__file__).resolve().parent)))
import made_up_days as d, try2, ctypes  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402


def one(job):
    seed, parts, way = job
    try2.quiet()
    whole = d.live

    def live(net, moments, measure=None, only=None):
        said, size = [], len(moments) // parts + 1
        for k in range(0, len(moments), size):
            said += [(m + k, s) for m, s in whole(net, moments[k:k + size], measure, only)]
        return said
    d.live = live if parts > 1 else whole
    return d.one_room((seed, way, False))


if __name__ == "__main__":
    first, last, parts = map(int, sys.argv[1:4])
    ways = sys.argv[4].split(",") if len(sys.argv) > 4 else ["network", "A", "B"]
    jobs = [(n, parts, way) for way in ways for n in range(first, last + 1)]
    with ProcessPoolExecutor(max_workers=8, max_tasks_per_child=1) as pool:
        rows = list(pool.map(one, jobs, chunksize=1))
    for way in ways:
        its = [r for r in rows if r["way"] == way]
        text, n = try2.rates(its)
        print(f"{way}, rooms {first} to {last}, {parts} time(s) a day, error {sum(r['loss'][0] for r in its) / sum(r['loss'][1] for r in its):.3f}\n  {text}\n  {dict(n.most_common(8))}")
