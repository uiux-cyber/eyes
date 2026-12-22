"""Practice rooms only: the same days, but he is closed and opened again twice on each, and sleeps every time."""
import sys; from pathlib import Path; from collections import Counter; from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, str(Path(__file__).resolve().parent)); import made_up_days as d
def one(job):
    seed, parts = job
    whole = d.live
    if parts > 1:
        def live(net, moments, measure=None, only=None):
            said, size = [], len(moments) // parts + 1
            for k in range(0, len(moments), size):
                said += [(m + k, s) for m, s in whole(net, moments[k:k + size], measure, only)]
            return said
        d.live = live
    return d.one_room((seed, "network", False))
if __name__ == "__main__":
    for parts in (1, 3):
        with ProcessPoolExecutor(max_workers=8, max_tasks_per_child=1) as pool: rows = list(pool.map(one, [(n, parts) for n in range(1, 9)], chunksize=1))
        hours = sum(r["hours"] for r in rows); P = [p for r in rows for p in r["plants"]]
        stays = Counter(len(x) for r in rows for x in r["stays"])
        print(f"{parts} time(s) a day: false in 8 hours {8*sum(len(r['false']) for r in rows)/hours:.2f} (later days {8*sum(r['more_false'] for r in rows)/sum(r['more_hours'] for r in rows):.2f}), noticed {sum(p[2] for p in P)} of {len(P)}, "
              f"times about a lasting change {dict(stays)}, error {sum(r['loss'][0] for r in rows)/sum(r['loss'][1] for r in rows):.3f}, first day back {sum(r['back'][0] for r in rows)/sum(r['back'][1] for r in rows):.3f}")
