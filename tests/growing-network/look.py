"""Practice rooms only: for every planted change that was missed, and every false surprise, what did the network hold then?"""
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import made_up_days as d  # noqa: E402
import experience as ex  # noqa: E402

PLAN = [("missing", "always"), ("moved", "always"), ("odd", None), ("missing", "together"), ("moved", "hours"),
        ("odd", None), ("missing", "hours"), ("moved", "together"), ("odd", None), ("missing", "together")]


def one(seed):
    room, net, rng, date = d.Room(seed), ex.Experience(), random.Random(seed * 7 + 1), d.START
    false, plants = [], []

    def nxt():
        nonlocal date
        while True:
            date += timedelta(days=1)
            if rng.random() < (0.3 if date.weekday() >= 5 else 0.85):
                return date

    def run(moments, plant, day):
        net.awake()
        track, said = [], []
        for m, (t, seen, covered) in enumerate(moments):
            i = net.at.get(plant["key"]) if plant else None
            if i is not None and plant["m"] <= m <= plant["m"] + 15 and len(net.recent) == ex.LATELY:
                c, lately = net.cells[i], set(seen).union(*list(net.recent)[1:])
                x = net._input([net.at[k] for k in lately if k in net.at], [])
                track.append((float(net.expect(x, t)[i]), net._home(c) in covered, c.told_day == ex.day_of(t),
                              bool(net.company.get(c.id, set()) & {net.cells[net.at[k]].id for k in lately if k in net.at}),
                              ex.slot_of(t) in (net.always if plant["kind"] == "missing" else net.never).get(c.id, ()), net.habit.get(c.id, 0), c.days, c.slipped / max(c.slipped_days, 1), net.away.get(c.id, 0) + 2, sum(abs(net.away.get(o.id, -9) - net.away.get(c.id, 0)) <= 2 and ex.apart(net._home(o), net._home(c)) <= 1 for o in net.cells if o.id != c.id)))
            got = net.moment(t, seen, covered)
            if got:
                said.append((m, got))
                if not plant and got.key in room.things:
                    k, at = room.things[got.key], d.datetime.fromtimestamp(t)
                    clock, c = at.hour + at.minute / 60, net.cells[net.at[got.key]]
                    c.habit = round(net.habit.get(c.id, 0), 2)
                    false.append((got.kind, k["kind"], room.truth[m][got.key], day, round(got.expected, 2), c.days, c.habit,
                                  round(clock - k["begin"], 1) if "begin" in k else None, round(clock - k["end"], 1) if "end" in k else None))
        net.sleep()
        return said, track

    for day in range(25):
        run(room.day(nxt())[0], None, day)
    for kind, of in PLAN:
        moments, plant = room.day(nxt(), {"kind": kind, "of": of})
        said, track = run(moments, plant, 0)
        if plant:
            plants.append((kind, plant["of"], d.noticed(plant, said), track))
        run(room.day(nxt())[0], None, 30)
    return false, plants


if __name__ == "__main__":
    first, last = int(sys.argv[1]), int(sys.argv[2])
    with ProcessPoolExecutor(max_workers=8) as pool:
        rows = list(pool.map(one, range(first, last + 1)))
    P, F = [p for r in rows for p in r[1]], [f for r in rows for f in r[0]]
    print("missed changes:", sum(not p[2] for p in P), "of", len(P))
    for kind, of, ok, tr in P:
        if ok or not tr:
            continue
        ps = [round(x[0], 2) for x in tr]
        print(f"  {kind:8s}{of:9s} expects {min(ps):.2f}..{max(ps):.2f} (at the end {ps[-1]:.2f}) | someone in front {sum(x[1] for x in tr)} of {len(tr)}"
              f" | told already {tr[-1][2]} | company {sum(x[3] for x in tr)} | clock {sum(x[4] for x in tr)} | habit {tr[-1][5]:.2f} | days {tr[-1][6]} | slips {tr[-1][7]:.1f} | away {tr[-1][8]} | with it {tr[-1][9]}")
    print("false surprises:", sorted(Counter((f[1] + ", " + f[2], "day under 10" if f[3] < 10 else "later") for f in F).items(), key=lambda x: -x[1])[:14])
    print("things with hours, not there: (days known, hours after it usually comes, after it usually goes, expected)")
    print("  ", [(f[5], f[7], f[8], f[4]) for f in F if f[2] == "not there" and f[1] == "hours"][:40])
    print("now and then or fickle, not there: (days known, expected, habit)")
    print("  ", [(f[5], f[4], f[6]) for f in F if f[2] == "not there" and f[1] in ("now and then", "fickle")][:30])
