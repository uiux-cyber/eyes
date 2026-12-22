"""Practice only: for false surprises about a thing that somebody stood in front of, what its neighbours looked like."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import os; sys.path.insert(0, os.environ.get("NET", str(Path(__file__).resolve().parent)))
import try2, made_up_days as d, experience as ex  # noqa: E402
import pickle  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
class Look(try2.Replay):
    lines, room = [], None
    def _surprise(self, now, today, seen, there, dim, p, x):
        got = super()._surprise(now, today, seen, there, dim, p, x)
        if got and got.kind == "missing" and self.days_in < 25 and Look.room.truth[self.k].get(got.key) == "covered":
            i = self.at[got.key]; c = self.cells[i]; long = self.away[c.id].long; P = self.p_now; out = []
            for j, o in enumerate(self.cells):
                if j == i or o.home < 0 or ex.apart(o.home, c.home) > 1 or P[j] < 0.5: continue
                v = self.views.get(o.id, 0); since = (v & ((1 << long) - 1)).bit_count(); before = (v >> (long + 2) & 31).bit_count()
                why = Look.room.truth[self.k].get(o.key)
                if o.home == c.home or why == "covered" or since < long / 2:
                    out.append((o.key, "same" if o.home == c.home else "near", f"p{P[j]:.2f}", f"before {before}/5 since {since}/{long}", "dim" if j in dim else "", why))
            Look.lines.append((self.days_in, self.k, c.key, "field", c.home, "true", Look.room.things[c.key]["field"], "away", long, out))
        return got
def one(job):
    folder, seed = job; try2.quiet(); try2.Replay.source = pickle.load(open(f"{folder}/{seed}e.pkl", "rb")); ex.Experience = Look; d.loss = lambda *a: (0.0, 1)
    real = d.Room
    class Room(real):
        def __init__(self, s, *a, **k):
            super().__init__(s, *a, **k)
            if s < 500_000: Look.room = self
    d.Room = Room; d.one_room((seed, "network", False)); return [(seed, *l) for l in Look.lines]
if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=8, max_tasks_per_child=1) as pool:
        for lines in pool.map(one, [(sys.argv[1], n) for n in range(int(sys.argv[2]), int(sys.argv[3]) + 1)]):
            for l in lines: print(*l)
