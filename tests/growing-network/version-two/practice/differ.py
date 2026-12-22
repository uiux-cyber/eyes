"""Practice only: false surprises about always-there things that only the network, or only A, has on the first 25 days."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import os; sys.path.insert(0, os.environ.get("NET", str(Path(__file__).resolve().parent)))
import try2, made_up_days as d, experience as ex  # noqa: E402
import pickle, numpy as np  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
def one(job):
    folder, seed = job; try2.quiet(); try2.Replay.source = pickle.load(open(f"{folder}/{seed}e.pkl", "rb")); d.loss = lambda *a: (0.0, 1)
    d.Room.plant_only = None; out = {}
    for way in ("network", "A"):
        lines = []
        base = try2.Replay if way == "network" else d.Often
        class Look(base):
            n = -2
            def awake(self): super().awake(); self.n += 1; self.kk = -1
            def moment(self, *a, **k): self.kk += 1; return super().moment(*a, **k)
            def _surprise(self, now, today, seen, there, dim, p, x):
                got = super()._surprise(now, today, seen, there, dim, p, x)
                if got and got.kind == "missing" and 0 <= self.n < 25:
                    i = self.at[got.key]; c = self.cells[i]; lines.append((self.n, self.kk, got.key, round(got.expected, 2), f"slips {c.slipped / max(c.slipped_days, 1):.2f}", c.days))
                return got
        room, net = d.Room(seed), (Look() if way == "network" else Look(False))
        rng, date = __import__("random").Random(seed * 7 + 1), d.START
        for day in range(25):
            while True:
                date += d.timedelta(days=1)
                if rng.random() < (0.3 if date.weekday() >= 5 else 0.85): break
            m, _ = room.day(date); d.live(net, m)
        out[way] = {(a, b, c): (e, s, k, room.things[c]["kind"], round(room.things[c]["out"], 4)) for a, b, c, e, s, k in lines if c in room.things}
    return seed, out
if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=8, max_tasks_per_child=1) as pool:
        for seed, out in pool.map(one, [(sys.argv[1], n) for n in range(int(sys.argv[2]), int(sys.argv[3]) + 1)]):
            for way, other in (("network", "A"), ("A", "network")):
                theirs = {(a, c) for a, b, c in out[other]}
                for (a, b, c), v in out[way].items():
                    if (a, c) not in theirs and v[3] == "always": print("only", way, seed, "day", a, "minute", b, c, *v)
