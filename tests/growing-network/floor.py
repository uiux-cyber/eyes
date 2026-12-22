"""No network at all: on ordinary made-up days, how often is a settled thing there but not seen for at least N moments?"""
import sys; from pathlib import Path; from collections import Counter; from datetime import timedelta; from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, str(Path(__file__).resolve().parent))
import made_up_days as d
N = (5, 8, 10, 12, 15)
def one(seed):
    room, date, hours, got, noshow = d.Room(seed), d.START, 0.0, Counter(), 0
    for _ in range(40):
        date += timedelta(days=1); moments, _ = room.day(date); hours += len(moments) / 60
        for key, t in room.things.items():
            if t["kind"] in ("now and then", "fickle"): continue
            away, why = 0, Counter()
            for m, (_, seen, covered) in enumerate(moments):
                state = room.truth[m].get(key, "not there")
                hidden = key not in seen and key + "x" not in seen and state in ("flicker", "covered") and t["field"] not in covered
                double = key + "x" in seen and key not in seen
                if hidden or (double and away):
                    away += 1; why[state] += 1
                    if away in N: got[(away, why.most_common(1)[0][0])] += 1
                else: away, why = 0, Counter()
    return hours, got
if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=6) as pool: rows = list(pool.map(one, range(1, 21)))
    hours = sum(r[0] for r in rows); got = sum((r[1] for r in rows), Counter())
    print("20 practice rooms, hours", round(hours))
    for n in N: print(f"at least {n:2d} moments, per 8 hours: flicker {8*got[(n,'flicker')]/hours:.2f}  someone in front, not taken for a person {8*got[(n,'covered')]/hours:.2f}")
