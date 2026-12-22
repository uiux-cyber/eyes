"""Housekeeping of his growing network, version two: cells, joining, forgetting, saving, odd days, and the rules for when he
says that he is surprised. Usage: network_test.py <folder with experience.py> <empty scratch folder>"""
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, sys.argv[1])
import experience as ex  # noqa: E402
import numpy as np  # noqa: E402

scratch, checks = Path(sys.argv[2]), []


def check(label, ok):
    checks.append(bool(ok))
    print(("PASS  " if ok else "FAIL  ") + label, flush=True)


def stamp(day, hour, minute=0):
    return (datetime(2027, 1, 4) + timedelta(days=day, hours=hour, minutes=minute)).timestamp()


def live(net, day, seen, minutes=60, hour=9, covered=frozenset(), sleep=True):
    net.awake()
    said = []
    for m in range(minutes):
        got = net.moment(stamp(day, hour, m), dict(seen(m) if callable(seen) else seen), covered)
        if got:
            said.append(got)
    if sleep:
        net.sleep()
    return said


def sound(net):
    n = len(net.cells)
    return (net.W.shape == (n, n) and net.T.shape == (n, ex.TIMES) and net.b.shape == (n,) and not np.diag(net.W).any()
            and all(np.isfinite(v).all() for v in (net.W, net.T, net.b)) and net.at == {c.key: i for i, c in enumerate(net.cells)}
            and len({c.id for c in net.cells}) == n and [v.shape for v in net.morning] == [net.W.shape, net.T.shape, net.b.shape])


def short(said):
    return [(s.kind, s.key) for s in said]


net = ex.Experience()
net.sleep()
check("nothing seen yet: sleeping does no harm", sound(net) and net.moment(stamp(0, 8), {}) is None)
room = {"c1": 0, "c2": 5, "t7": 11, "t8": 6}
said = sum((live(net, d, room) for d in range(7)), [])
check("one cell for each thing, and an ordinary week surprises him with nothing", len(net.cells) == 4 and not said and sound(net))
got = live(net, 7, {k: v for k, v in room.items() if k != "c1"})
check(f"a thing that is always there is gone: he notices it once ({short(got)})", short(got) == [("missing", "c1")])
got = live(net, 8, {**room, "c2": 3})
check(f"a thing stands somewhere else: he notices it once ({[(s.kind, s.key, s.was, s.now) for s in got]})",
      [(s.kind, s.key, s.was, s.now) for s in got] == [("moved", "c2", 5, 3)])
got = live(net, 9, {"n1": 2, "n2": 3, "n3": 7})
check(f"everything is different: he says so once, not for each thing ({[s.kind for s in got]})", [s.kind for s in got] == ["everything"])
got = live(net, 10, {k: v for k, v in room.items() if k != "t8"}, covered={6})
check("someone stands in front of a thing: he cannot tell, and is not surprised", not got)

# a thing gets a name, and another with the same name joins it
before = len(net.cells)
net.join("t7", "c9")
check("a nameless thing gets a name: the same cell, with what he learned of it", "c9" in net.at and "t7" not in net.at and len(net.cells) == before and sound(net))
strength = float(net.expect(net._input([net.at[k] for k in ("c1", "c2", "t8")], []), stamp(11, 9))[net.at["c9"]])
check(f"and he still expects it ({strength:.2f})", strength >= 0.8)
net.join("t8", "c9")
check("a second thing is given the same name: one cell for both", "t8" not in net.at and len(net.cells) == before - 1 and sound(net))
ids = {c.id for c in net.cells}
check("old moments name only cells that are there, each once", all(set(there) <= ids and len(set(there)) == len(there) and not set(there) & set(dim)
                                                                  for _, _, there, dim in net.moments))
net.join("nobody", "c1")
net.join("c1", "c1")
check("joining what is not there, or a thing with itself, changes nothing", len(net.cells) == before - 1 and sound(net))
net.sleep()
net.drop("c2")
check("a thing he must not keep: its cell, its links and its old moments go", "c2" not in net.at and sound(net)
      and all(set(there) <= {c.id for c in net.cells} for _, _, there, _ in net.moments))
net.sleep()
check("he sleeps on it without harm", sound(net))

# disk
folder = scratch / "disk"
folder.mkdir(parents=True)
check("no file yet: he starts with an empty network", len(ex.Experience.load(folder).cells) == 0)
live(net, 12, {"c1": 0, "c9": 11}, 20, sleep=False)
net.save(folder)
again = ex.Experience.load(folder)
check("saved and opened: the same network", np.array_equal(net.W, again.W) and np.array_equal(net.T, again.T) and np.array_equal(net.b, again.b)
      and [vars(c) for c in net.cells] == [vars(c) for c in again.cells] and list(net.moments) == list(again.moments) and again.days == net.days
      and again.next_id == net.next_id and again.said == net.said and sound(again))
check(f"closed before he slept on it: he knows that when he is opened ({again.unslept} moments)", again.unslept == net.unslept == 20)
net.sleep(), again.sleep()
check("and has slept on it then", net.unslept == again.unslept == 0 and np.allclose(net.W, again.W))
a, b = live(net, 13, {"c1": 0, "c9": 11}), live(again, 13, {"c1": 0, "c9": 11})
check("and both go on alike", np.allclose(net.W, again.W) and short(a) == short(b))
check("no half-written file is left", [p.name for p in folder.iterdir()] == ["network.npz"])

# when he says that he is surprised
many = {f"c{i}": f for i, f in enumerate((0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11))}


def week(days=8, seen=many, **more):
    net = ex.Experience()
    said = sum((live(net, d, seen, 120, **more) for d in range(days)), [])
    return net, said


turned = {k: f + 2 if f % ex.FIELDS_X < 2 else f - 2 for k, f in many.items()}
net, said = week()
got, after = live(net, 8, turned, 120), sum((live(net, d, turned, 120) for d in range(9, 14)), [])
check(f"the camera is turned: one surprise, not twelve, and none on the next days ({[s.kind for s in got]}, {short(after)})", not said and [s.kind for s in got] == ["everything"] and not after)

net, _ = week()
got = live(net, 8, lambda m: {k: f for i, (k, f) in enumerate(many.items()) if m < 10 or i % 2 or m < 10 + 6 * i}, 120)
again_today = live(net, 8, {k: f for i, (k, f) in enumerate(many.items()) if i % 2}, 120, hour=13)
check(f"six things go one after the other: he says so {ex.MOST_A_DAY} times that day, also when he is closed and opened between ({len(got)} and {len(again_today)})",
      len(got) + len(again_today) == ex.MOST_A_DAY)

once, _ = week(6)
often = ex.Experience()
for d in range(6):
    for part in range(4):
        live(often, d, many, 30, hour=9 + part)
sums = [[round(sum(c.place), 3) for c in n.cells] + [c.days for c in n.cells] + [round(c.slipped_days, 3) for c in n.cells] for n in (once, often)]
check("a day counts once, however often he is opened and closed on it", sums[0] == sums[1])

net, _ = week()
moved = {**many, "c5": 7}
got = short(live(net, 8, moved, 120))
drop = [short(live(net, 9 + d, lambda m: {k: f for k, f in moved.items() if k != key or not 40 <= m < 62}, 120)) for d, key in enumerate(("c5", "c0"))]
check(f"out of sight for 22 minutes: where it has just been put he waits, where it always stood he misses it ({got}, {drop})",
      got == [("moved", "c5")] and drop == [[], [("missing", "c0")]])

net, _ = week()
got = [short(live(net, 8, lambda m: {k: f for k, f in many.items() if k != "c0" or m < 40}, 120))] + [short(live(net, d, {k: f for k, f in many.items() if k != "c0"}, 120)) for d in (9, 10, 11)]
check(f"a thing is taken away for good: he says so once and then knows it ({got})", got == [[("missing", "c0")], [], [], []])

pair = {**many, "c20": 0}
net, _ = week(8, pair)
got = live(net, 8, lambda m: {k: f for k, f in pair.items() if f not in (0, 1) or not 30 <= m < 75}, 120)
check(f"all things in one corner are gone for 45 minutes: somebody stands in front, he says nothing ({short(got)})", not got)
net, _ = week(8, pair)
got = live(net, 8, lambda m: {k: f for k, f in pair.items() if k != "c0" or m < 30}, 120)
check(f"only one of them is gone: he misses it ({short(got)})", short(got) == [("missing", "c0")])


def hours(net, day, begin, end):                 # a thing that is there from `begin` to `end`, minutes after nine
    return short(live(net, day, lambda m: {**many, **({"c30": 4} if begin <= m < end else {})}, 300))


net = ex.Experience()
usual = sum((hours(net, d, 60 + d % 3 * 5, 200 + d % 4 * 5) for d in range(8)), [])
late, absent, early, gone = hours(net, 8, 100, 205), hours(net, 9, 0, 0), hours(net, 10, 60, 185), hours(net, 11, 60, 120)
check(f"a thing with hours of its own comes late, does not come, or goes a little early: nothing to say ({usual + late + absent + early})", not usual + late + absent + early)
check(f"but gone in the middle of its hours he misses it ({gone})", gone == [("missing", "c30")])
odd = hours(net, 12, 240, 300)
check(f"and he finds it odd when it is there at another time ({odd})", odd == [("odd", "c30")])

# open for one hour a day only, every day at another time
net, times = ex.Experience(), (9, 15, 11, 20, 13, 10, 17, 14)
lamp = lambda hour: {**many, **({"c40": 6} if hour >= 17 else {})}
said = short(sum((live(net, d, lamp(hour), 60, hour=hour) for d, hour in enumerate(times)), []))
got = short(live(net, 8, lambda m: {k: f for k, f in many.items() if k != "c0" or m < 25}, 60, hour=12))
check(f"open for one hour a day, each day at another time: nothing to say about the lamp of the evenings ({said}), but he misses what is taken away ({got})",
      not said and got == [("missing", "c0")])

# letting go
net, _ = week(4)
live(net, 4, lambda m: {**many, **({"t1": 3} if m == 5 else {}), **({"t2": 3} if 5 <= m < 8 else {}), **({"t3": 3} if 5 <= m < 30 else {})}, 60)
kept = [[k in net.at for k in ("t1", "t2", "t3")]]
for d in range(5, 46):
    live(net, d, many, 20)
    kept.append([k in net.at for k in ("t1", "t2", "t3")])
check("seen for one minute: gone after the night. Three minutes: after three days. Half an hour: after forty",
      kept[0] == [False, True, True] and kept[2] == [False, True, True] and kept[3] == [False, False, True] and kept[39] == [False, False, True] and kept[41] == [False] * 3)

# odd days
rng = random.Random(5)
wild = ex.Experience()
for d in range(30):
    live(wild, d, lambda m: {f"t{d * 100 + rng.randrange(60)}": rng.randrange(ex.FIELDS) for _ in range(rng.randrange(0, 12))}, 40,
         covered={rng.randrange(ex.FIELDS)})
most = len(wild.cells)
check(f"a month of nothing but passing things, 60 a day: never more than {ex.MOST_CELLS} cells ({most} kept of {wild.next_id - 1})", sound(wild) and most <= ex.MOST_CELLS)
calm = ex.Experience()
for d in range(5):
    live(calm, d, lambda m: {f"t{d * 100 + rng.randrange(60)}": rng.randrange(ex.FIELDS) for _ in range(rng.randrange(0, 12))}, 40)
most = len(calm.cells)
for d in range(5, 46):
    live(calm, d, {"c1": 0}, 10)
check(f"and after forty ordinary days they are all let go again (from {most} to {len(calm.cells)})", most > 50 and len(calm.cells) == 1)
for d in range(30, 33):
    live(wild, d, lambda m: {f"t{d * 1000 + rng.randrange(300)}": rng.randrange(ex.FIELDS) for _ in range(25)}, 40)
check(f"300 new things a day: never more than {ex.MOST_CELLS} cells ({len(wild.cells)})", sound(wild) and len(wild.cells) <= ex.MOST_CELLS)
net, _ = week(5)
net.awake()
for m in range(30):
    net.moment(stamp(13, 23, 45 + m), {"c1": 0, "c9": 11})
net.sleep()
check("past midnight without closing his eyes: two days, no harm", sound(net) and net.days[-2:] == [ex.day_of(stamp(13, 23)), ex.day_of(stamp(14, 0, 30))])
net.moment(stamp(10, 9), {"c1": 0})
net.sleep()
check("the clock is set back: no harm", sound(net))
print(f"\n{sum(checks)} of {len(checks)} passed")
sys.exit(0 if all(checks) else 1)
