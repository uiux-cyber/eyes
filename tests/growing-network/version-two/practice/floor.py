"""Practice only: lasting things that have no cell after 25 days by the letting-go rule, counted without any network."""
import sys, random; from pathlib import Path; from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else "."); import made_up_days as d, experience as ex  # noqa: E402
def one(seed):
    room, rng, date = d.Room(seed), random.Random(seed * 7 + 1), d.START
    lasting = [k for k, t in room.things.items() if t["kind"] not in ("now and then", "fickle")]
    cells, never = {}, set(lasting)                  # key -> [moments, days, last day]
    for day in range(25):
        while True:
            date += d.timedelta(days=1)
            if rng.random() < (0.3 if date.weekday() >= 5 else 0.85): break
        for k in lasting: pass
        moments, _ = room.day(date)
        for k in lasting:
            n = sum(k in s for _, s, _ in moments)
            if n:
                never.discard(k); c = cells.setdefault(k, [0, 0, 0]); c[0] += n; c[1] += 1; c[2] = day
        for k, (n, days, last) in list(cells.items()):
            wait = ex.LET_GO_LATER if n >= ex.PASSING else ex.LET_GO.get(days, ex.LET_GO_LATER) if n > 1 else 0
            if day - last >= wait: del cells[k]
    return len(lasting), sorted(never), [k for k in lasting if k not in cells and k not in never]
if __name__ == "__main__":
    rooms = [*range(1, 101), *range(1001, 1021), *range(3001, 3201)]
    assert not any(2001 <= n <= 2020 for n in rooms)
    with ProcessPoolExecutor(max_workers=3) as pool: got = list(pool.map(one, rooms, chunksize=10))
    bad = [bool(a or b) for _, a, b in got]
    print(f"{len(rooms)} rooms, {sum(n for n, _, _ in got)} lasting things: never in view {sum(len(a) for _, a, _ in got)}, let go {sum(len(b) for _, _, b in got)}; "
          f"rooms with one: {sum(bad)} -> 20 rooms without any: {(1 - sum(bad) / len(bad)) ** 20:.0%}")
