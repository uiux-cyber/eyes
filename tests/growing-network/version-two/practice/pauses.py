"""Practice only: the same pool as in the test, its first jobs, with the clock of every sleep of cost(), and two watches beside it that
tick ten times a second, one at normal priority and one at the priority of the test, and write down every pause over 1.5 s."""
import os, sys, time, subprocess; from pathlib import Path
sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else os.environ["V2"]); import made_up_days as d, experience as ex  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
def timed(job):
    if job != "cost": d.one_room(job); return None
    out, real = [], ex.Experience.sleep
    def sleep(self, *a, **k):
        w, c = time.perf_counter(), time.process_time(); real(self, *a, **k); w = time.perf_counter() - w
        out.append((round(w, 2), round(time.process_time() - c, 2), time.strftime("%H:%M:%S")))
    ex.Experience.sleep = sleep; began = time.strftime("%H:%M:%S"); got = d.cost(); return began, time.strftime("%H:%M:%S"), got["longest sleep s"], sorted(out, reverse=True)[:3]
if __name__ == "__main__":
    import ctypes
    if len(sys.argv) > 2 and sys.argv[2] == "watch":
        if sys.argv[3] == "low": ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)
        last, end = time.perf_counter(), time.time() + float(sys.argv[4])
        while time.time() < end:
            time.sleep(0.1); now = time.perf_counter()
            if now - last > 1.5: print(f"   watch ({sys.argv[3]}): a pause of {now - last:.1f} s until {time.strftime('%H:%M:%S')}", flush=True)
            last = now
        sys.exit()
    ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000); rounds = int(sys.argv[2])
    watches = [subprocess.Popen([sys.executable, "-I", "-B", "-X", "utf8", __file__, sys.argv[1], "watch", how, str(75 * rounds)]) for how in ("low",)]
    watches.append(subprocess.Popen([sys.executable, "-I", "-B", "-X", "utf8", __file__, sys.argv[1], "watch", "normal", str(75 * rounds)], creationflags=0x20))
    for n in range(rounds):
        with ProcessPoolExecutor(max_workers=8) as pool: got = [g for g in pool.map(timed, ["cost"] + [(1000 + k, "network", False) for k in range(1, 8)], chunksize=1) if g]
        print("round", n + 1, *got[0], flush=True)
    for w in watches: w.wait()
