"""Tries settings on practice rooms only: ordinary days and planted changes. Usage: tune.py <first> <last> '{"name": {"SETTING": value}}'"""
import json, sys, time; from pathlib import Path; from collections import Counter; from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, str(Path(__file__).resolve().parent)); import made_up_days as d
if __name__ == "__main__":
    first, last, ways = int(sys.argv[1]), int(sys.argv[2]), json.loads(sys.argv[3])
    assert 1 <= first <= last <= 20, "practice rooms only"
    jobs = [(n, v.get("way", "network"), False, {a: b for a, b in v.items() if a != "way"}) for v in ways.values() for n in range(first, last + 1)]; s = time.time()
    with ProcessPoolExecutor(max_workers=8, max_tasks_per_child=1) as pool: rows = list(pool.map(d.one_room, jobs, chunksize=1))
    k = last - first + 1
    for i, name in enumerate(ways):
        R = rows[i * k:(i + 1) * k]; got = {}
        for r in R:
            for kind, of, ok in r["plants"]:
                for g in ("all", kind, f"{kind}/{of}"): got.setdefault(g, []).append(ok)
        F = Counter(f"{a} {b}" for r in R for _, _, a, b in r["false"]); hours = sum(r["hours"] for r in R)
        print(f"{name}: false {8*sum(F.values())/hours:.2f}, later {8*sum(r['more_false'] for r in R)/sum(r['more_hours'] for r in R):.2f} | " + ", ".join(f"{g} {sum(v)/len(v):.0%}" for g, v in sorted(got.items())))
        print("    ", dict(F.most_common(7)))
    print(round(time.time() - s), "s")
