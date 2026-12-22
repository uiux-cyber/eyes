"""Made-up rooms and days for his growing network, and the measuring of it. See network_trial.md for the pass marks,
and network_trial_2.md for version two. Only the room numbers are new, and version one ("one") as a way to compare with.

Usage: made_up_days.py practice|test <results file> [first room] [last room]
Practice rooms are 1 to 100, test rooms 2001 to 2020. No camera, no models, nothing of his real memory.
"""
import os

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from datetime import datetime, timedelta  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import experience as ex  # noqa: E402
import experience_one as one  # noqa: E402  version one as it was frozen

START = datetime(2027, 1, 4)     # a Monday
WITHIN = 15                      # moments in which a change has to be noticed


class Often(ex.Experience):
    """The simple ways to compare with: no links. A: how often each thing is there. B: how often at that part of the day."""

    def __init__(self, by_part: bool):
        super().__init__()
        self.by_part, self.table = by_part, {}

    def expect(self, x, now):
        part = int(np.argmax(ex.time_cells(now)[:ex.PARTS])) if self.by_part else 0
        return np.array([self.table[cell.id][part] if cell.id in self.table else 0.5 for cell in self.cells], np.float32)

    def sleep(self):
        self._settle()
        self.table = {}
        if not self.cells or not self.moments:
            return
        order, row = {d: k for k, d in enumerate(reversed(self.days))}, {c.id: i for i, c in enumerate(self.cells)}
        count = Counter(m[1] for m in self.moments)
        X, known = np.zeros((len(self.moments), len(self.cells))), np.ones((len(self.moments), len(self.cells)))
        weight, parts, born = np.zeros(len(self.moments)), np.zeros((len(self.moments), ex.PARTS)), np.array([c.born for c in self.cells])
        for k, (t, d, ids, dim) in enumerate(self.moments):
            X[k, [row[i] for i in ids if i in row]] = 1
            known[k, [row[i] for i in dim if i in row]] = 0
            known[k, born > t] = 0
            weight[k] = min(1.0, count[d] / 30) * 0.5 ** (order.get(d, 0) / ex.HALF_LIFE) / count[d]
            parts[k, int(np.argmax(ex.time_cells(t)[:ex.PARTS])) if self.by_part else 0] = 1
        n = (known * weight[:, None]).T @ parts
        k = (X * known * weight[:, None]).T @ parts
        all_of_it = ((k.sum(1) + 0.01) / (n.sum(1) + 0.02))[:, None]
        table = (k + 0.05 * all_of_it) / (n + 0.05)
        self.table = {cell.id: table[i].tolist() for i, cell in enumerate(self.cells)}


class Room:
    def __init__(self, seed: int, name: str = "r", harsh: bool = False):
        rng = self.rng = random.Random(seed)
        self.things: dict[str, dict] = {}

        def add(kind, count, **more):
            for _ in range(count):
                key = f"{name}{len(self.things) + 1}"
                self.things[key] = {"kind": kind, "field": rng.randrange(ex.FIELDS), "out": rng.uniform(0.0, 0.01 if harsh else 0.0025), "long": 1.2,
                                    **{k: v() if callable(v) else v for k, v in more.items()}}
        add("always", rng.randint(9, 15))
        for _ in range(rng.randint(3, 5)):                          # things with hours of their own
            begin = rng.uniform(8.5, 12.5)
            add("hours", 1, begin=begin, end=begin + rng.uniform(3, 6))
        for _ in range(rng.randint(1, 2)):
            add("hours", 1, begin=rng.uniform(16.5, 18), end=23.9)  # an evening lamp
        for g in range(rng.randint(2, 3)):                          # things that come and go together
            add("together", rng.randint(2, 4), group=g)
        add("now and then", rng.randint(3, 6), rate=lambda: rng.uniform(0.05, 0.2))
        for key in rng.sample(list(self.things), 2):                # two things he sees badly
            self.things[key]["out"] = rng.uniform(0.02, 0.08)
        add("fickle", rng.randint(5, 9), rate=lambda: rng.uniform(0.05, 0.4), stay=lambda: rng.uniform(0.3, 1.5))
        self.double = rng.sample([k for k, t in self.things.items() if t["kind"] == "always"], 1)   # one sometimes taken for two
        self.name, self.false = name, 0

    def day(self, date: datetime, change: dict | None = None, gone: dict | None = None):
        """One day: (moments, truth). A moment is (time, what he sees with its field, fields someone stands in front of)."""
        rng = self.rng
        begin = rng.uniform(8.5, 11.0) if rng.random() < 0.8 else rng.uniform(12, 16)
        length = rng.uniform(2, 8) if not change else rng.uniform(4, 8)
        minutes = int(min(length, 23.7 - begin) * 60)
        first = date + timedelta(hours=begin)
        hours = {k: (t["begin"] + rng.gauss(0, 0.25), t["end"] + rng.gauss(0, 0.25), rng.random() > 0.03)
                 for k, t in self.things.items() if t["kind"] == "hours"}
        blocks = {}
        for g in {t["group"] for t in self.things.values() if t["kind"] == "together"}:
            a = rng.randrange(0, max(1, minutes - 60)) if rng.random() < 0.65 else None
            blocks[g] = (a, a + rng.randint(60, 300)) if a is not None else (0, 0)
        visits = {k: rng.random() < 0.5 for k, t in self.things.items() if t["kind"] == "now and then"}
        spells = {}
        for k, on in visits.items():
            a = rng.randrange(0, minutes)
            spells[k] = (a, a + rng.randint(10, 90)) if on else (0, 0)

        flashes = {}                                               # patches that flash up for a moment and are gone again
        for k, t in self.things.items():
            if t["kind"] == "fickle":
                flashes[k], until = [], 0
                for m in range(minutes):
                    if m >= until and rng.random() < t["rate"]:
                        until = m + max(1, round(rng.expovariate(1 / t["stay"])))
                    flashes[k].append(m < until)

        def really(key, m):
            t, clock = self.things[key], begin + m / 60
            if t["kind"] == "fickle":
                return flashes[key][m]
            if t["kind"] == "always":
                return True
            if t["kind"] == "hours":
                a, b, comes = hours[key]
                return comes and a <= clock < b
            a, b = blocks[t["group"]] if t["kind"] == "together" else spells[key]
            return a <= m < b

        planted = None
        if change:
            planted = self._plant(change["kind"], minutes, really, change.get("of"))
        away: dict[str, int] = {}
        stands: list = []
        self.truth = []                                            # for every moment, why a thing was not seen
        out = []
        for m in range(minutes):
            stands = [(until, fields, taken) for until, fields, taken in stands if until > m]
            if rng.random() < 1 / 30:                              # someone comes and stands in front
                f = rng.randrange(ex.FIELDS)
                fields = {f} | {g for g in range(ex.FIELDS) if ex.apart(f, g) == 1 and rng.random() < 0.3}
                stands.append((m + max(1, min(30, int(rng.lognormvariate(math.log(4), 0.8)))), fields, rng.random() < 0.8))
            blocked = set().union(*(fields for _, fields, _ in stands)) if stands else set()
            seen, why = {}, {}
            self.truth.append(why)
            for key, t in self.things.items():
                there, spot = really(key, m), t["field"]
                if gone and key in gone:
                    if gone[key] is None:
                        continue
                    spot = gone[key]
                if planted and key == planted["key"] and m >= planted["m"]:
                    if planted["kind"] == "missing":
                        there = False
                    elif planted["kind"] == "moved":
                        spot = planted["to"]
                    else:
                        there = True
                why[key] = "there" if there else "not there"
                if t["kind"] == "hours" and not hours[key][2] and t["begin"] <= begin + m / 60 < t["end"]:
                    why[key] = "did not come today"
                if away.get(key, 0) > m:
                    why[key] = "flicker" if there else why[key]
                    continue
                if there and rng.random() < t["out"]:              # it flickers out for a moment or more
                    away[key] = m + min(45, max(1, round(rng.lognormvariate(math.log(1.2), t["long"]))))
                    continue
                if not there or (spot in blocked and rng.random() < 0.95):
                    why[key] = "covered" if there else why[key]
                    continue
                if rng.random() < 0.08:                            # its middle falls just into the next field
                    spot = rng.choice([g for g in range(ex.FIELDS) if ex.apart(spot, g) == 1])
                seen[key + "x" if key in self.double and rng.random() < 0.2 else key] = spot
            if rng.random() < 0.01:                                # a false sighting that lasted
                self.false += 1
                seen[f"{self.name}f{self.false}"] = rng.randrange(ex.FIELDS)
            covered = set().union(*(fields for _, fields, taken in stands if taken)) if stands else set()
            out.append(((first + timedelta(minutes=m)).timestamp(), seen, covered))
        return out, planted

    def _plant(self, kind, minutes, really, of):
        """Something changes, at a moment when it matters: at least 30 minutes in, and with 45 minutes left to notice."""
        rng = self.rng
        for _ in range(3000):
            m = rng.randrange(30, minutes - 45)
            key = rng.choice([k for k, t in self.things.items() if (of is None or t["kind"] == of) and k not in self.double])
            t = self.things[key]
            if kind == "odd":
                if t["kind"] == "hours" and not any(really(key, k) for k in range(max(0, m - 60), min(minutes, m + 60))):
                    clock = rng.random()
                    return {"kind": kind, "key": key, "m": m, "of": t["kind"], "x": clock}
                continue
            if t["kind"] in ("now and then", "fickle") or not all(really(key, k) for k in range(m - 30, min(minutes, m + 45), 5)):
                continue
            if t["kind"] == "together" and sum(u["kind"] == "together" and u["group"] == t["group"] for u in self.things.values()) < 2:
                continue
            place = {"kind": kind, "key": key, "m": m, "of": t["kind"]}
            if kind == "moved":
                far = [f for f in range(ex.FIELDS) if ex.apart(f, t["field"]) >= 2]
                if not far:
                    continue
                place["to"] = rng.choice(far)
            return place
        return None


def loss(p, x, use):
    p = np.clip(p, 0.005, 0.995)
    each = -(x * np.log(p) + (1 - x) * np.log(1 - p))
    return float(each[use].sum()), int(use.sum())


def live(net, moments, measure=None, only=None):
    """He lives through a day. Gives back what surprised him: (moment number, surprise)."""
    net.awake()
    said = []
    for m, (t, seen, covered) in enumerate(moments):
        if measure is not None and len(net.recent) == ex.LATELY:
            today = ex.day_of(t)
            lately = set(seen).union(*list(net.recent)[1:])
            there = [net.at[k] for k in lately if k in net.at]
            dim = [i for i, c in enumerate(net.cells) if c.key not in lately and net._home(c) in covered]
            x = net._input(there, dim)
            use = np.array([c.days >= ex.DAYS_KNOWN + (c.last_day == today) and (only is None or c.key in only) for c in net.cells])
            use[dim] = False
            a, n = loss(net.expect(x, t), x, use)
            measure[0] += a
            measure[1] += n
        got = net.moment(t, seen, covered)
        if got:
            said.append((m, got))
    net.sleep()
    return said


def noticed(plant, said):
    return any(s.key == plant["key"] and s.kind == plant["kind"] and plant["m"] <= m <= plant["m"] + WITHIN for m, s in said)


def one_room(job):
    if job == "cost":
        return cost()
    seed, way, harsh, *more = job
    for name, value in (more[0] if more else {}).items():           # only for trying settings on practice rooms
        setattr(ex, name, value)
    room, other = Room(seed, harsh=harsh), Room(seed + 500_000, "o", harsh)
    net = ex.Experience() if way == "network" else one.Experience() if way == "one" else Often(way == "B")
    rng = random.Random(seed * 7 + 1)
    date, out = START, {"room": seed, "way": way, "harsh": harsh}

    def next_day():
        nonlocal date
        while True:
            date += timedelta(days=1)
            if rng.random() < (0.3 if date.weekday() >= 5 else 0.85):
                return date

    # 1. twenty-five ordinary days
    false, hours, sizes, before = [], 0.0, [], [0.0, 0]
    for d in range(25):
        moments, _ = room.day(next_day())
        said = live(net, moments, before if d >= 20 else None)
        false += [(d, m, s.kind, (room.things[s.key]["kind"] + ", " + room.truth[m][s.key]) if s.key in room.things else "false or double")
                  for m, s in said]
        hours += len(moments) / 60
        sizes.append(len(net.cells))
    out.update(false=false, hours=hours, sizes=sizes, loss=before)
    lasting = [k for k, t in room.things.items() if t["kind"] not in ("now and then", "fickle")]
    out["without a cell"] = [k for k in lasting if k not in net.at]

    # 2. planted changes, each on a day of its own, with an ordinary day between
    plants, more_false, more_hours = [], 0, 0.0
    for kind, of in [("missing", "always"), ("moved", "always"), ("odd", None), ("missing", "together"), ("moved", "hours"),
                     ("odd", None), ("missing", "hours"), ("moved", "together"), ("odd", None), ("missing", "together")]:
        moments, plant = room.day(next_day(), {"kind": kind, "of": of})
        said = live(net, moments)
        if plant:
            plants.append((kind, plant["of"], noticed(plant, said)))
        moments, _ = room.day(next_day())
        more_false += len(live(net, moments))
        more_hours += len(moments) / 60
    out.update(plants=plants, more_false=more_false, more_hours=more_hours)

    if way not in ("network", "one") or more:                                            # the marks need no more of the simple ways
        return out

    # 3. a change that stays: one thing is gone for good, another stands somewhere else for good
    always = [k for k, t in room.things.items() if t["kind"] == "always" and k not in room.double]
    lost = rng.choice(always)
    movable = [k for k in always if k != lost and any(ex.apart(f, room.things[k]["field"]) >= 2 for f in range(ex.FIELDS))]
    moved = rng.choice(movable)
    to = rng.choice([f for f in range(ex.FIELDS) if ex.apart(f, room.things[moved]["field"]) >= 2])
    about = {lost: [], moved: []}
    for d in range(1, 9):
        moments, _ = room.day(next_day(), gone={lost: None, moved: to})
        for _, s in live(net, moments):
            if s.key in about:
                about[s.key].append((d, s.kind))
    out["stays"] = [about[lost], about[moved]]
    del room.things[lost]
    room.things[moved]["field"] = to

    # 4. ten days in another room, then back
    for _ in range(3):
        moments, _ = room.day(next_day())
        live(net, moments)
    last, back = [0.0, 0], [0.0, 0]
    moments, _ = room.day(next_day())
    same = {c.key for c in net.cells if c.key.startswith("r")}      # the first room's things, the same before and after
    live(net, moments, last, same)
    for _ in range(10):
        moments, _ = other.day(next_day())
        live(net, moments)
    moments, plant = room.day(next_day(), {"kind": "missing", "of": "always"})
    said = live(net, moments, back, same - ({plant["key"]} if plant else set()))
    out.update(last=last, back=back, back_noticed=noticed(plant, said) if plant else None)
    return out


def cost(seed=77):
    """Time and room on disk after 60 open days, and whether saving and opening gives back the same network."""
    room, net = Room(seed), ex.Experience()
    date, spent, count, longest = START, 0.0, 0, 0.0
    for _ in range(60):
        date += timedelta(days=1)
        moments, _ = room.day(date)
        net.awake()
        for t, seen, covered in moments:
            a = time.perf_counter()
            net.moment(t, seen, covered)
            spent, count = spent + time.perf_counter() - a, count + 1
        a = time.perf_counter()
        net.sleep()
        longest = max(longest, time.perf_counter() - a)
    folder = Path(tempfile.mkdtemp(dir=Path(__file__).resolve().parent))
    net.save(folder)
    size = (folder / "network.npz").stat().st_size
    again = ex.Experience.load(folder)
    x = np.random.default_rng(1).integers(0, 2, len(net.cells)).astype(np.float32)
    same = (np.array_equal(net.W, again.W) and np.array_equal(net.T, again.T) and np.array_equal(net.b, again.b)
            and [vars(c) for c in net.cells] == [vars(c) for c in again.cells] and list(net.moments) == list(again.moments)
            and np.array_equal(net.expect(x, 0.0), again.expect(x, 0.0)) and net.days == again.days)
    (folder / "network.npz").unlink()
    folder.rmdir()
    return {"ms a moment": round(1000 * spent / count, 3), "longest sleep s": round(longest, 2), "MB": round(size / 1e6, 3),
            "same after opening": same, "cells": len(net.cells), "moments": len(net.moments)}


def report(rows, costs):
    by = {way: [r for r in rows if r["way"] == way] for way in ("network", "A", "B")}
    L = {way: sum(r["loss"][0] for r in rs) / max(1, sum(r["loss"][1] for r in rs)) for way, rs in by.items()}
    F = {way: 8 * sum(len(r["false"]) for r in rs) / max(1e-9, sum(r["hours"] for r in rs)) for way, rs in by.items()}
    G = {way: 8 * sum(r["more_false"] for r in rs) / max(1e-9, sum(r["more_hours"] for r in rs)) for way, rs in by.items()}
    lines, ok = [], []

    def mark(n, good, text):
        ok.append(good)
        lines.append(f"{'PASS' if good else 'MISS'}  {n}. {text}")
    mark(1, L["network"] <= 0.80 * L["A"] and L["network"] <= L["B"],
         f"expecting: error {L['network']:.4f}, A {L['A']:.4f} (ratio {L['network'] / L['A']:.2f}, at most 0.80), B {L['B']:.4f}")
    share = {}
    for way, rs in by.items():
        kinds = {}
        for r in rs:
            for kind, of, got in r["plants"]:
                for name in (kind, "all", f"{kind}/{of}"):
                    kinds.setdefault(name, []).append(got)
        share[way] = {k: sum(v) / len(v) for k, v in kinds.items()}
    s = share["network"]
    mark(2, s["all"] >= 0.8 and min(s["missing"], s["moved"], s["odd"]) >= 0.7,
         "noticing: " + ", ".join(f"{k} {v:.0%}" for k, v in sorted(s.items())) + f" | A {share['A']['all']:.0%}, B {share['B']['all']:.0%}")
    mark(3, F["network"] <= 1 and F["network"] <= F["A"] and F["network"] <= F["B"],
         f"false surprises in 8 hours: {F['network']:.2f} (A {F['A']:.2f}, B {F['B']:.2f}); on the later ordinary days {G['network']:.2f} (A {G['A']:.2f}, B {G['B']:.2f})")
    stays = [days for r in by["network"] for days in r["stays"]]
    late = [x for d in stays for x in d if x[0] > 4]
    mark(4, all(len(d) <= 2 for d in stays) and not late,
         f"getting used to it: {dict(sorted(Counter(len(d) for d in stays).items()))} (times about one lasting change: how many of them), after day 4: {late}")
    last = sum(r["last"][0] for r in by["network"]) / max(1, sum(r["last"][1] for r in by["network"]))
    back = sum(r["back"][0] for r in by["network"]) / max(1, sum(r["back"][1] for r in by["network"]))
    seen = [r["back_noticed"] for r in by["network"] if r["back_noticed"] is not None]
    mark(5, back <= 1.25 * last and sum(seen) >= 0.7 * len(seen),
         f"not forgetting: error {last:.4f} before, {back:.4f} on the first day back (ratio {back / last:.2f}, at most 1.25); noticed {sum(seen)} of {len(seen)}")
    grown = [r["sizes"][-1] / r["sizes"][-6] - 1 for r in by["network"]]
    without = sum(len(r["without a cell"]) for r in by["network"])
    mark(6, without == 0 and sum(grown) / len(grown) <= 0.05,
         f"growing and settling: {without} lasting things without a cell; the last 5 days add {sum(grown) / len(grown):.1%} (most {max(grown):.1%}); cells at the end {min(r['sizes'][-1] for r in by['network'])} to {max(r['sizes'][-1] for r in by['network'])}")
    mark(7, costs["ms a moment"] <= 5 and costs["longest sleep s"] <= 10 and costs["MB"] <= 5, f"cost: {costs}")
    mark(8, costs["same after opening"], "housekeeping, first half: the same network after saving and opening (the rest is in network_test.py)")
    kinds = Counter(f"{k} {of}" for r in by["network"] for _, _, k, of in r["false"])
    came = sum(n for k, n in kinds.items() if "did not come" in k)
    lines.append(f"      without things that did not come that day: {8 * (sum(kinds.values()) - came) / sum(r['hours'] for r in by['network']):.2f} false surprises in 8 hours")
    lines.append(f"      false surprises by kind: {dict(kinds.most_common())}")
    return "\n".join(lines + [f"{sum(ok)} of {len(ok)} pass marks met"])


if __name__ == "__main__":
    import ctypes
    ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)    # this process, behind whatever else runs
    base = {"practice": 0, "test": 2000}[sys.argv[1]]
    first, last = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1, 20)
    ways = sys.argv[5].split(",") if len(sys.argv) > 5 else ("network", "B", "A")
    forms = {"easier": (False,), "harsher": (True,), "both": (False, True)}[sys.argv[6] if len(sys.argv) > 6 else "easier"]
    jobs = ["cost"] + [(base + n, way, harsh) for way in ways for harsh in forms for n in range(first, last + 1)]
    began = time.time()
    with ProcessPoolExecutor(max_workers=8) as pool:
        costs, *rows = pool.map(one_room, jobs, chunksize=1)
    Path(sys.argv[2]).write_text(json.dumps({"rows": rows, "costs": costs}), encoding="utf-8")
    print(f"{sys.argv[1]} rooms {base + first} to {base + last}, {time.time() - began:.0f} s")
    if len(ways) < 3:                                               # a quick look at the network alone
        rows += [{**row, "way": way} for row in rows if row["way"] == "network" for way in ("A", "B")]
        print("(network alone: A and B below are only copies of it)")
    for harsh in forms:
        print("---- the harsher rooms ----" if harsh else "---- the rooms the pass marks are held against ----")
        print(report([row for row in rows if row["harsh"] == harsh], costs))
        first = [{**row, "way": "network"} for row in rows if row["harsh"] == harsh and row["way"] == "one"]
        if first:
            print("  version one on the same rooms, for comparison only (A, B and the cost are version two's):")
            print(report(first + [row for row in rows if row["harsh"] == harsh and row["way"] in "AB"], costs))
