"""Practice only: every time he says that everything is different on an ordinary day, what he saw."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import os; sys.path.insert(0, os.environ.get("NET", str(Path(__file__).resolve().parent)))
import try2, made_up_days as d, experience as ex  # noqa: E402
import pickle  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
class Look(try2.Replay):
    lines = []
    def _surprise(self, now, today, seen, there, dim, p, x):
        got = super()._surprise(now, today, seen, there, dim, p, x)
        if got and got.kind == "everything" and self.days_in < 25:
            P = self.p_now; exp = [i for i, c in enumerate(self.cells) if P[i] >= ex.STRONG and c.days >= ex.DAYS_KNOWN + (c.last_day == today)]
            Look.lines.append((self.days_in, self.k, "expected", len(exp), "away", len([i for i in exp if self.cells[i].id in self.away]), "covered", len([i for i in exp if i in dim]), "in view", len(seen),
                               [(self.cells[i].key, round(float(P[i]), 2), self.away[self.cells[i].id].long if self.cells[i].id in self.away else 0) for i in exp][:12]))
        return got
def one(job):
    folder, seed = job; try2.quiet(); try2.Replay.source = pickle.load(open(f"{folder}/{seed}e.pkl", "rb")); ex.Experience = Look; d.loss = lambda *a: (0.0, 1)
    d.one_room((seed, "network", False)); return [(seed, *l) for l in Look.lines]
if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=8, max_tasks_per_child=1) as pool:
        for lines in pool.map(one, [(sys.argv[1], n) for n in range(int(sys.argv[2]), int(sys.argv[3]) + 1)]):
            for l in lines: print(*l)
