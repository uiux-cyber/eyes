"""Practice only. For every planted change he does not notice: what stood in the way at the end of the 15 minutes. And for every
false surprise about something missing: what made him sure.   why.py <logs> <first> <last> <easier|harsher>"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import os; sys.path.insert(0, os.environ.get("NET", str(Path(__file__).resolve().parent)))  # the variant to try
import try2, made_up_days as d, experience as ex  # noqa: E402
import pickle; import numpy as np  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402


class Watch(try2.Replay):
    plant, trail, sure, slip = None, [], [], 0

    def evidence(self, cell, its, slot, today, there):
        if cell.id not in self.stays: return "no evidence yet", 0, 0
        got = self.stays[cell.id]; seen_, until, looks = got[:3]; later = min(slot + ex.INSIDE, ex.SLOTS - 1)
        if cell.last_day == today:
            last = ex.slot_of(self.now - its.long * ex.MOMENT); days = seen_[:, last] & looks[:, later:].any(1); still = until >= later
        else:
            days = looks[:, slot]; still = seen_[:, slot]
        return {True: "every day", False: "never goes", None: "hours"}[self.whenever.get(cell.id)], int(days.sum()), int((days & still).sum())

    def _surprise(self, now, today, seen, there, dim, p, x):
        self.now = now; 
        got = super()._surprise(now, today, seen, there, dim, p, x); slot = ex.slot_of(now)
        if got and got.kind == "missing":
            cell = self.cells[self.at[got.key]]; its = self.away[cell.id]
            friends = [self.cells[j].key for j in there if self.cells[j].id in self.company.get(cell.id, ())]
            Watch.sure.append((self.days_in, got.key, *self.evidence(cell, its, slot, today, there), len(friends), cell.days, its.long, round(got.expected, 2), f"slips {cell.slipped / max(cell.slipped_days, 1.0):.2f}", "k", self.k))
        if Watch.plant and Watch.plant["m"] + d.WITHIN - 1 <= self.k <= Watch.plant["m"] + d.WITHIN:
            key, kind = Watch.plant["key"], Watch.plant["kind"]
            why = "no cell"
            if key in self.at:
                i = self.at[key]; cell = self.cells[i]; strong = float(self.p_now[i]); its = self.away.get(cell.id)
                if cell.days < ex.DAYS_KNOWN + (cell.last_day == today): why = "not known 3 days"
                elif i in dim: why = "someone in front"
                elif cell.told_day == today: why = "said something about it today already"
                elif self.said[0] == today and self.said[1] >= ex.MOST_A_DAY: why = "three surprises already"
                elif kind == "missing":
                    if i in there or its is None: why = "not away" if i in there else "expected under .5 for a while"
                    else:
                        word, n, k = self.evidence(cell, its, slot, today, there)
                        company = bool(self.company.get(cell.id, set()) & {self.cells[j].id for j in there})
                        enough = n >= (ex.SELDOM if word != "hours" else ex.WITNESS) and k >= ex.STAYED * n
                        why = (f"expected {strong:.1f}" if strong < ex.STRONG else "not borne out" + f": {word}, {k} of {n}" if not (enough or company)
                               else "slips" if cell.slipped >= ex.SLIPS * max(cell.slipped_days, 1.0) else "new place" if not self._usual(cell)
                               else "seems hidden" if self._hidden(i, its.long, self.p_now, dim) else "view not clear long enough" if its.view < ex.CLEAR else f"away {'under' if its.long < ex.WAIT else 'long enough'}")
                elif kind == "odd":
                    why = (f"expected {strong:.1f}" if strong > ex.HARDLY else "no habit" if self.habit.get(cell.id, 0) < ex.HABIT else "not 'never'" if slot not in self.never.get(cell.id, ()) else "not seen" if key not in seen else "counting")
                else:
                    why = "not far" if self.shifted.get(cell.id, 0) == 0 else "counting"
                if self.rest and why.startswith(("away long", "counting")): why += ", resting"
            if key in self.at and kind == "missing": Watch.slip = round(cell.slipped / max(cell.slipped_days, 1.0), 2)
            Watch.trail.append(why)
        return got


def one(job):
    folder, seed, harsh = job
    try2.quiet()
    try2.Replay.source = pickle.load(open(f"{folder}/{seed}{'h' if harsh else 'e'}.pkl", "rb"))
    ex.Experience = Watch
    d.loss = lambda *a: (0.0, 1)
    out, real_day, real_noticed = [], d.Room.day, d.noticed
    def day(self, date, change=None, gone=None):
        got = real_day(self, date, change, gone); Watch.plant, Watch.trail = got[1], []; return got
    def noticed(plant, said):
        ok = real_noticed(plant, said)
        out.append((plant["kind"], plant["of"], ok, Watch.trail[-1] if Watch.trail else "?", plant.get("key"), seed, Watch.slip if plant["kind"] == "missing" else 0)); return ok
    d.Room.day, d.noticed = day, noticed
    row = d.one_room((seed, "network", harsh))
    wrong = {(a, b): c for a, _, b, c in [(f[0], f[1], None, f[3]) for f in row["false"]]}
    return out, [(seed, *s, next((f[3] for f in row["false"] if f[0] == s[0] and f[2] == "missing"), "")) for s in Watch.sure if s[0] < 25]


if __name__ == "__main__":
    folder, first, last, form = sys.argv[1:5]
    with ProcessPoolExecutor(max_workers=8, max_tasks_per_child=1) as pool:
        both = list(pool.map(one, [(folder, n, form == "harsher") for n in range(int(first), int(last) + 1)]))
    got, sure = sum((b[0] for b in both), []), sum((b[1] for b in both), [])
    for kind in ("missing", "moved", "odd"):
        if os.environ.get("SHOW"): print([g for g in got if not g[2] and g[3].startswith(os.environ["SHOW"])])
        its = [g for g in got if g[0] == kind]; bad = Counter((g[1], g[3]) for g in its if not g[2])
        print(f"{kind}: {sum(g[2] for g in its)} of {len(its)} noticed; the others:")
        for (of, why), n in bad.most_common(): print(f"   {n:3}  {of}: {why}")
    import json; json.dump([[g[6], g[2], g[1]] for g in got if g[0] == "missing"], open(os.environ.get("NET", ".") + "/plants.json", "w")); json.dump([[s[-4], s[-1]] for s in sure], open(os.environ.get("NET", ".") + "/false.json", "w"))
    print("false or not, what made him sure that something is missing on the first 25 days (day, thing, evidence, days, stayed, friends there, days known, away, expected):")
    for s in sure:
        if any(w in s[-1] for w in sys.argv[5:]) or not sys.argv[5:]: print("  ", *s)
