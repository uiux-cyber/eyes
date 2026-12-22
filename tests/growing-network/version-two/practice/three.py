"""Practice only: opened three times a day. Why a planted missing thing was not noticed.  three.py <first> <last> <parts>"""
import os, sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, os.environ.get("NET", str(Path(__file__).resolve().parent)))
import made_up_days as d, try2, experience as ex  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
Real = ex.Experience
class Watch(Real):
    plant, base, notes = None, 0, {}
    def awake(self): super().awake(); self.k = -1
    def moment(self, *a, **q): self.k += 1; return super().moment(*a, **q)
    def _surprise(self, now, today, seen, there, dim, p, x):
        got = super()._surprise(now, today, seen, there, dim, p, x)
        w = Watch.plant
        if w and w["kind"] == "missing" and w["key"] in self.at and w["m"] + 13 <= Watch.base + self.k <= w["m"] + 15:
            i = self.at[w["key"]]; c = self.cells[i]; its = self.away.get(c.id)
            Watch.notes[Watch.base + self.k - w["m"]] = dict(session_minute=self.k, away=its and (its.long, its.view), expected=round(float(p[i]), 2), dim=i in dim, there=i in there, told=c.told_day == today,
                said=self.said[1] if self.said[0] == today else 0, whenever=self.whenever.get(c.id), came=c.last_day == today, slips=round(c.slipped / max(c.slipped_days, 1), 2), usual=self._usual(c),
                hidden=bool(its and self._hidden(i, its.long, p, dim)), stayed=self._stayed(c, ex.slot_of(now - (its.long if its else 0) * 60), ex.slot_of(now)), rest=self.rest, changed=self.changed)
        return got
def one(job):
    seed, parts = job; try2.quiet(); ex.Experience = Watch; whole, out = d.live, []
    def live(net, moments, measure=None, only=None):
        said, size = [], len(moments) // parts + 1
        for k in range(0, len(moments), size):
            Watch.base = k; said += [(m + k, s) for m, s in whole(net, moments[k:k + size], None, only)]
        return said
    d.live = live; real_day, real_noticed = d.Room.day, d.noticed
    def day(self, date, change=None, gone=None): got = real_day(self, date, change, gone); Watch.plant, Watch.notes = got[1], {}; return got
    def noticed(plant, said):
        ok = real_noticed(plant, said)
        if plant["kind"] == "missing": out.append((seed, plant["of"], plant["key"], ok, plant["m"], Watch.notes.get(15) or Watch.notes, [(m, s.kind, s.key) for m, s in said]))
        return ok
    d.Room.day, d.noticed = day, noticed; d.loss = lambda *a: (0.0, 1); d.one_room((seed, "network", False)); return out
if __name__ == "__main__":
    first, last, parts = map(int, sys.argv[1:4])
    with ProcessPoolExecutor(max_workers=7, max_tasks_per_child=1) as pool: got = sum(pool.map(one, [(n, parts) for n in range(first, last + 1)]), [])
    for of in ("always", "hours", "together"): print(of, sum(g[3] for g in got if g[1] == of), "of", sum(g[1] == of for g in got))
    for g in got:
        if not g[3] and g[1] != "x": print(*g)
