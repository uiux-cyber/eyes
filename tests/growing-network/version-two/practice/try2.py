"""Practice only. Runs rooms and keeps what the network expected at every moment, so that other numbers for the rules can be
tried on the same rooms in seconds instead of minutes (the learning itself is then taken from the first run).

  try2.py log <folder> <first> <last> <easier|harsher>         the network itself, and its log
  try2.py replay <folder> <first> <last> <easier|harsher> <ways> [NAME=value ...] ...    one line for each set of numbers
"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import os; sys.path.insert(0, os.environ.get("NET", str(Path(__file__).resolve().parent)))  # the variant to try
import made_up_days as d, experience as ex  # noqa: E402  (sets the number of threads first)
import ctypes, json, pickle, time  # noqa: E402
import numpy as np  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

Real = ex.Experience


class Short(d.Room):
    """The same rooms, but he has his eyes open for one short while a day, at any time of it: 45 to 90 minutes."""

    def day(self, date, change=None, gone=None):
        out, planted = super().day(date, change, gone)
        rng = __import__("random").Random(f"{self.name} {date} {len(out)}")
        length = rng.randint(45, 90)
        a = max(0, planted["m"] - rng.randint(15, length - 25)) if planted else rng.randrange(max(1, len(out) - length))
        self.truth = self.truth[a:a + length]
        if planted:
            planted = {**planted, "m": planted["m"] - a}
        return out[a:a + length], planted


if os.environ.get("SHORT"):
    d.Room = Short


class Logged(Real):
    def __init__(self):
        self.log, self.on = [], False
        super().__init__()

    def awake(self):
        super().awake()
        self.log.append([[], [], []])            # keys, and for every moment what he expected now and in the morning

    def moment(self, now, seen, covered=frozenset()):
        self.log[-1][1].append(None), self.log[-1][2].append(None)
        return super().moment(now, seen, covered)

    def _surprise(self, now, today, seen, there, dim, p, x):
        self.log[-1][1][-1], self.log[-1][2][-1] = np.float16(self.expect(x, now)), np.float16(p)
        return super()._surprise(now, today, seen, there, dim, p, x)

    def sleep(self, *a, **k):
        self.log[-1][0] = [c.key for c in self.cells]
        super().sleep(*a, **k)


class Replay(Real):
    source, morning_links = None, True

    def __init__(self):
        self.days_in, self.k = -2, 0
        super().__init__()

    def awake(self):
        super().awake()
        self.days_in, self.k, self.where = self.days_in + 1, -1, None

    def moment(self, now, seen, covered=frozenset()):
        self.k += 1
        return super().moment(now, seen, covered)

    def expect(self, x, now):
        return np.full(len(self.cells), 0.5, np.float32)

    def _learn(self, *a):
        pass

    def _surprise(self, now, today, seen, there, dim, p, x):
        keys, *rows = self.source[self.days_in + 1]
        row = rows[1 if self.morning_links else 0][self.k]
        if self.where is None or len(self.where) != len(self.cells):
            at = {key: i for i, key in enumerate(keys)}
            self.where = np.array([at.get(c.key, -1) for c in self.cells])
        p = np.full(len(self.cells), 0.5, np.float32)
        ok = (self.where >= 0) & (self.where < len(row))
        p[ok] = row[self.where[ok]]
        self.p_now = p
        return super()._surprise(now, today, seen, there, dim, p, x)

    def sleep(self, *a, **k):
        self._settle()
        self.unslept = 0


def quiet():
    ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)


def log(job):
    folder, seed, harsh = job
    quiet()
    kept = []
    ex.Experience = lambda: kept.append(Logged()) or kept[-1]
    row = d.one_room((seed, "network", harsh))
    pickle.dump(kept[0].log, open(f"{folder}/{seed}{'h' if harsh else 'e'}.pkl", "wb"), protocol=5)
    return row


def replay(job):
    folder, seed, harsh, way, numbers = job
    quiet()
    for name, value in numbers:
        if name == "LINKS":
            Replay.morning_links = bool(value)
        else:
            assert hasattr(ex, name), name
            setattr(ex, name, value)
    if way == "network":
        Replay.source = pickle.load(open(f"{folder}/{seed}{'h' if harsh else 'e'}.pkl", "rb"))
        ex.Experience = Replay
        loss, d.loss = d.loss, lambda *a: (0.0, 1)
    return d.one_room((seed, way, harsh))


def rates(rows):
    hours, n = sum(r["hours"] for r in rows), Counter()
    for r in rows:
        for _, _, k, of in r["false"]:
            n[f"{k} {of}"] += 1
    P = [p for r in rows for p in r["plants"]]
    share = lambda kind, of=None: (lambda got: f"{100 * sum(got) / max(1, len(got)):.0f}")([g for k, o, g in P if k == kind and (of is None or o == of)])
    always = sum(v for k, v in n.items() if "always" in k)
    text = (f"false {8 * sum(n.values()) / hours:.2f} (always {8 * always / hours:.2f}, rest {8 * (sum(n.values()) - always) / hours:.2f}; later {8 * sum(r['more_false'] for r in rows) / sum(r['more_hours'] for r in rows):.2f})"
            f" | noticed {100 * sum(p[2] for p in P) / len(P):.0f}: missing {share('missing')} (always {share('missing', 'always')} hours {share('missing', 'hours')} together {share('missing', 'together')}), moved {share('moved')}, odd {share('odd')}")
    S = [s for r in rows for s in r.get("stays", [])]
    if S:
        late = sum(any(x[0] > 4 for x in s) or len(s) > 2 for s in S)
        back = [r["back_noticed"] for r in rows if r.get("back_noticed") is not None]
        without = [r["without a cell"] for r in rows if r["without a cell"]]
        grown = [r["sizes"][-1] / r["sizes"][-6] - 1 for r in rows]
        text += (f" | changes with a late or third surprise {late} of {len(S)}, never noticed {sum(not s for s in S)} | back {sum(back)} of {len(back)}"
                 f" | no cell {sum(map(len, without))}, growth {100 * sum(grown) / len(grown):.1f}%")
    return text, n


if __name__ == "__main__":
    what, folder, first, last, form, *more = sys.argv[1:]
    harsh, began = form == "harsher", time.time()
    Path(folder).mkdir(exist_ok=True)
    if what == "log":
        with ProcessPoolExecutor(max_workers=8, max_tasks_per_child=1) as pool:
            rows = list(pool.map(log, [(folder, n, harsh) for n in range(int(first), int(last) + 1)], chunksize=1))
        json.dump(rows, open(f"{folder}/rows-{form}-{first}-{last}.json", "w"))
        text, n = rates(rows)
        L = sum(r["loss"][0] for r in rows) / sum(r["loss"][1] for r in rows)
        print(f"network, rooms {first} to {last}, {form}, {time.time() - began:.0f} s, error {L:.4f}\n  {text}\n  {dict(n.most_common(12))}")
    else:
        ways, *sets = more
        sets = [[(a.split("=")[0], json.loads(a.split("=")[1])) for a in s.split(",") if a] for s in sets] or [[]]
        jobs = [(folder, n, harsh, way, tuple((k, tuple(v) if isinstance(v, list) else v) for k, v in s)) for s in sets for way in ways.split(",") for n in range(int(first), int(last) + 1)]
        with ProcessPoolExecutor(max_workers=8, max_tasks_per_child=1) as pool:
            got = list(pool.map(replay, jobs, chunksize=1))
        size = int(last) - int(first) + 1
        for k, (s, way) in enumerate((s, way) for s in sets for way in ways.split(",")):
            text, n = rates(got[k * size:(k + 1) * size])
            print(f"{way:8} {s}\n  {text}\n  {dict(n.most_common(9))}")
        print(f"{time.time() - began:.0f} s")
