"""Housekeeping of his growing network: cells, joining, forgetting, saving, odd days. Usage: network_test.py <folder with experience.py> <empty scratch folder>"""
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


def live(net, day, seen, minutes=60, hour=9, covered=frozenset()):
    net.awake()
    said = []
    for m in range(minutes):
        got = net.moment(stamp(day, hour, m), dict(seen(m) if callable(seen) else seen), covered)
        if got:
            said.append(got)
    net.sleep()
    return said


def sound(net):
    n = len(net.cells)
    return (net.W.shape == (n, n) and net.T.shape == (n, ex.TIMES) and net.b.shape == (n,) and not np.diag(net.W).any()
            and all(np.isfinite(v).all() for v in (net.W, net.T, net.b)) and net.at == {c.key: i for i, c in enumerate(net.cells)}
            and len({c.id for c in net.cells}) == n)


net = ex.Experience()
net.sleep()
check("nothing seen yet: sleeping does no harm", sound(net) and net.moment(stamp(0, 8), {}) is None)
room = {"c1": 0, "c2": 5, "t7": 11, "t8": 6}
said = sum((live(net, d, room) for d in range(5)), [])
check("one cell for each thing, and an ordinary week surprises him with nothing", len(net.cells) == 4 and not said and sound(net))
got = live(net, 5, {k: v for k, v in room.items() if k != "c1"})
check(f"a thing that is always there is gone: he notices it once ({[(s.kind, s.key) for s in got]})", [(s.kind, s.key) for s in got] == [("missing", "c1")])
got = live(net, 6, {**room, "c2": 3})
check(f"a thing stands somewhere else: he notices it once ({[(s.kind, s.key, s.was, s.now) for s in got]})",
      [(s.kind, s.key, s.was, s.now) for s in got] == [("moved", "c2", 5, 3)])
got = live(net, 7, {"n1": 2, "n2": 3, "n3": 7})
check(f"everything is different: he says so once, not for each thing ({[s.kind for s in got]})", [s.kind for s in got] == ["everything"])
got = live(net, 8, {k: v for k, v in room.items() if k != "t8"}, covered={6})
check("someone stands in front of a thing: he cannot tell, and is not surprised", not got)

# a thing gets a name, and another with the same name joins it
before = len(net.cells)
net.join("t7", "c9")
check("a nameless thing gets a name: the same cell, with what he learned of it", "c9" in net.at and "t7" not in net.at and len(net.cells) == before and sound(net))
strength = float(net.expect(net._input([net.at[k] for k in ("c1", "c2", "t8")], []), stamp(9, 9))[net.at["c9"]])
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
net.save(folder)
again = ex.Experience.load(folder)
check("saved and opened: the same network", np.array_equal(net.W, again.W) and np.array_equal(net.T, again.T) and np.array_equal(net.b, again.b)
      and [vars(c) for c in net.cells] == [vars(c) for c in again.cells] and list(net.moments) == list(again.moments) and again.days == net.days
      and again.next_id == net.next_id and sound(again))
a, b = live(net, 12, {"c1": 0, "c9": 11}), live(again, 12, {"c1": 0, "c9": 11})
check("and both go on alike", np.allclose(net.W, again.W) and [(s.kind, s.key) for s in a] == [(s.kind, s.key) for s in b])
check("no half-written file is left", [p.name for p in folder.iterdir()] == ["network.npz"])

# odd days
rng = random.Random(5)
wild = ex.Experience()
for d in range(30):
    live(wild, d, lambda m: {f"t{d * 100 + rng.randrange(60)}": rng.randrange(ex.FIELDS) for _ in range(rng.randrange(0, 12))}, 40,
         covered={rng.randrange(ex.FIELDS)})
check(f"a month of nothing but passing things, 60 a day: they are let go again ({len(wild.cells)} kept of {wild.next_id - 1})",
      sound(wild) and len(wild.cells) <= 180)
for d in range(30, 33):
    live(wild, d, lambda m: {f"t{d * 1000 + rng.randrange(300)}": rng.randrange(ex.FIELDS) for _ in range(25)}, 40)
check(f"300 new things a day: never more than {ex.MOST_CELLS} cells ({len(wild.cells)})", sound(wild) and len(wild.cells) <= ex.MOST_CELLS)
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
