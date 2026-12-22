import json, sys; from pathlib import Path; from collections import Counter; from datetime import timedelta
sys.path.insert(0, str(Path(__file__).resolve().parent)); import made_up_days as d, random
R = json.load(open(sys.argv[1], encoding="utf-8"))["rows"]
for way in ("network", "A", "B"):
    k = Counter(f"{a} {b}" for r in R if r["way"] == way for _, _, a, b in r["false"]); print(way, sum(k.values()), dict(k.most_common(9)))
N = [r for r in R if r["way"] == "network"]
print("everything, on ordinary days:", [(r["room"], x[0], x[1]) for r in N for x in r["false"] if x[2] == "everything"])
print("more than two or late (lost thing | moved thing):", [(r["room"], r["stays"]) for r in N if any(len(s) > 2 or any(x[0] > 4 for x in s) for s in r["stays"])])
for r in N:
    for key in r["without a cell"]:
        room, rng, date, on = d.Room(r["room"]), random.Random(r["room"] * 7 + 1), d.START, []
        for day in range(25):
            while True:
                date += timedelta(days=1)
                if rng.random() < (0.3 if date.weekday() >= 5 else 0.85): break
            m, _ = room.day(date); n = sum(key in x[1] for x in m)
            if n: on.append((day, n))
        print("no cell: room", r["room"], room.things[key]["kind"], {a: round(b, 1) for a, b in room.things[key].items() if a in ("begin", "end")}, "| seen on (day, minutes):", on)
