"""The simple ways A and B on practice rooms, next to a finished run of the network. Usage: simple.py <network results> <all results>"""
import json, sys; from pathlib import Path; from collections import Counter; from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, str(Path(__file__).resolve().parent)); import made_up_days as d
def split(rows):
    for way in ("network", "B", "A"):
        R = [r for r in rows if r["way"] == way]; h = sum(r["hours"] for r in R)
        k = Counter("always there" if " always," in f" {what}" or what.startswith("always") else "came never that day" if "did not come" in what else "the rest" for r in R for _, _, _, what in r["false"])
        print(f"   {way:8s} false in 8 hours: " + ", ".join(f"{a} {8*n/h:.2f}" for a, n in k.most_common()))
if __name__ == "__main__":
    old = json.load(open(sys.argv[1], encoding="utf-8")); N = [r for r in old["rows"] if r["way"] == "network"]
    with ProcessPoolExecutor(max_workers=8) as pool: rows = json.loads(json.dumps(N + list(pool.map(d.one_room, [(n, w, False) for w in ("B", "A") for n in range(1, 21)]))))
    json.dump({"rows": rows, "costs": old["costs"]}, open(sys.argv[2], "w", encoding="utf-8")); print(d.report(rows, old["costs"])); split(rows)
