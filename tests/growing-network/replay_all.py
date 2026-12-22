"""Looks up why a thing that was moved for good surprised him late. Replays rooms of the test that has been run; changes nothing."""
import json, sys; from pathlib import Path; from collections import Counter; from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, str(Path(__file__).resolve().parent)); import made_up_days as d
def one(job):
    seed, harsh = job; rooms, log, calls = [], [], [0]
    real_live, Real = d.live, d.Room
    class Kept(Real):
        def __init__(self, *a, **k): super().__init__(*a, **k); rooms.append(self)
    d.Room = Kept
    def live(net, moments, measure=None, only=None):
        said = real_live(net, moments, measure, only); calls[0] += 1; day = calls[0] - 45
        if 1 <= day <= 8:
            room = rooms[0]
            for m, s in said:
                if s.kind == "missing" and room.things.get(s.key, {}).get("kind") == "always":
                    c = net.cells[net.at[s.key]] if s.key in net.at else None
                    log.append((s.key, f"day {day} minute {m} of {len(moments)}: truth now and the 14 minutes before {dict(Counter(str(room.truth[k].get(s.key)) if hasattr(room.truth[k], 'get') else '?' for k in range(max(0, m-14), m+1)))}, "
                        f"seen in {sum(s.key in x[1] for x in moments)} minutes that day, home {c.home if c else None}, first spot {room.things[s.key]['field']}, stood at {dict(Counter(x[1][s.key] for x in moments if s.key in x[1]))}"))
        return said
    d.live = live
    out = d.one_room((seed, "network", harsh)); return seed, harsh, out["stays"], log
if False:
    was = {(r["room"], r["harsh"]): r["stays"] for r in json.load(open(Path(__file__).parent / "test-rooms.json", encoding="utf-8"))["rows"] if r["way"] == "network"}
    with ProcessPoolExecutor(max_workers=6) as pool:
        for seed, harsh, stays, log in pool.map(one, [(1009, False), (1001, True), (1005, True), (1013, True), (1015, True), (1018, True)]):
            same = json.loads(json.dumps(stays)) == was[(seed, harsh)]
            print(f"--- {seed} {'harsher' if harsh else 'easier'}, same as in the test: {same}, {stays}")
            for key, line in log: print("  ", key, line)

def every(job):
    """How often a thing that stands there is taken for missing on days 2 to 8: the one that was moved, and those that were not."""
    seed, harsh = job; rooms, calls, real_live, Real = [], [0], d.live, d.Room
    n = {"moved": [0, 0], "not moved": [0, 0]}
    class Kept(Real):
        def __init__(self, *a, **k): super().__init__(*a, **k); rooms.append(self)
        def day(self, date, change=None, gone=None): self.gone = gone; return super().day(date, change, gone)
    d.Room = Kept
    def live(net, moments, measure=None, only=None):
        said = real_live(net, moments, measure, only); calls[0] += 1
        if 2 <= calls[0] - 45 <= 8:
            room = rooms[0]; lost = next(k for k, f in room.gone.items() if f is None); moved = next(k for k, f in room.gone.items() if f is not None)
            for k, t in room.things.items():
                if t["kind"] == "always" and k != lost and k not in room.double:
                    w = n["moved" if k == moved else "not moved"]; w[1] += 1; w[0] += sum(s.key == k and s.kind == "missing" for _, s in said)
        return said
    d.live = live; d.one_room((seed, "network", harsh)); return harsh, n
if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=8) as pool: got = list(pool.map(every, [(s, h) for h in (False, True) for s in range(1001, 1021)]))
    for h in (False, True):
        for w in ("moved", "not moved"):
            a, b = (sum(n[w][i] for hh, n in got if hh == h) for i in (0, 1)); print("harsher" if h else "easier", "|", w, f"| taken for missing {a} times in {b} thing-days = {100*a/b:.1f} in 100")
