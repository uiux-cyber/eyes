"""Practice only: one planted change, minute by minute.  trail.py <logs> <seed> <key>"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import os; sys.path.insert(0, os.environ.get("NET", str(Path(__file__).resolve().parent)))
import why, try2, made_up_days as d, experience as ex  # noqa: E402
import pickle  # noqa: E402
class Look(why.Watch):
    def _surprise(self, now, today, seen, there, dim, p, x):
        w = why.Watch; i = self.at.get(w.plant["key"]) if w.plant else None
        got = super()._surprise(now, today, seen, there, dim, p, x)
        if i is not None and w.plant["m"] - 2 <= self.k <= w.plant["m"] + 20:
            c = self.cells[i]; its = self.away.get(c.id); long = its.long if its else 0
            w.lines.append(f"{self.k - w.plant['m']}:{'S' if c.key in seen else 'l' if i in there else 'D' if i in dim else '.'}{self.p_now[i]:.2f}/{long}{'h' if long >= ex.WAIT and self._hidden(i, long, self.p_now, dim) else ''}{'' if long < ex.WAIT or self._stays(c, ex.slot_of(now - long * 60), ex.slot_of(now)) else 'n'} rest{self.rest} said{self.said[1] if self.said[0] == today else 0}{' !' + got.kind + ' ' + got.key if got else ''}")
        return got
folder, seed, key = sys.argv[1], int(sys.argv[2]), sys.argv[3]
try2.Replay.source = pickle.load(open(f"{folder}/{seed}e.pkl", "rb")); ex.Experience = Look; d.loss = lambda *a: (0.0, 1)
real_day, real_noticed = d.Room.day, d.noticed
def day(self, date, change=None, gone=None):
    got = real_day(self, date, change, gone); why.Watch.plant, why.Watch.trail, why.Watch.lines = got[1], [], []; return got
def noticed(plant, said):
    ok = real_noticed(plant, said)
    if plant["key"] == key and not ok: print(seed, plant["kind"], plant["of"], key, "said that day:", [(m - plant["m"], s.kind, s.key) for m, s in said], "\n   " + " | ".join(why.Watch.lines))
    return ok
d.Room.day, d.noticed = day, noticed
d.one_room((seed, "network", False))
