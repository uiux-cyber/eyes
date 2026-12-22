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
if __name__ == "__main__":
    was = {(r["room"], r["harsh"]): r["stays"] for r in json.load(open(Path(__file__).parent / "test-rooms.json", encoding="utf-8"))["rows"] if r["way"] == "network"}
    with ProcessPoolExecutor(max_workers=6) as pool:
        for seed, harsh, stays, log in pool.map(one, [(1009, False), (1001, True), (1005, True), (1013, True), (1015, True), (1018, True)]):
            same = json.loads(json.dumps(stays)) == was[(seed, harsh)]
            print(f"--- {seed} {'harsher' if harsh else 'easier'}, same as in the test: {same}, {stays}")
            for key, line in log: print("  ", key, line)
