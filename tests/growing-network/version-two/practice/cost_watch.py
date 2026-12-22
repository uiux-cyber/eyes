"""Practice only: the 60 days of cost(), with the wall clock, the processor time and the steps of every sleep."""
import os, sys, time; from pathlib import Path
sys.path.insert(0, sys.argv[1]); import made_up_days as d, experience as ex  # noqa: E402
import ctypes; ctypes.windll.kernel32.SetPriorityClass(ctypes.c_void_p(-1), 0x4000)
room, net, date, rows = d.Room(77), ex.Experience(), d.START, []
for day in range(60):
    date += d.timedelta(days=1); moments, _ = room.day(date); net.awake(); worst = 0.0
    for t, seen, covered in moments:
        a = time.perf_counter(); net.moment(t, seen, covered); worst = max(worst, time.perf_counter() - a)
    a, c = time.perf_counter(), time.process_time(); net._settle(); b, e = time.perf_counter(), time.process_time()
    settle, net._settle = net._settle, lambda: None
    net.sleep(); del net._settle
    rows.append((time.perf_counter() - a, b - a, time.process_time() - c, day, len(net.moments), len(net.cells), time.strftime("%H:%M:%S"), round(1000 * worst, 1)))
rows.sort(reverse=True); print("longest sleeps: wall s, of it settling, processor s, day, moments, cells, at, longest moment that day in ms")
for r in rows[:int(sys.argv[2])]: print("  ", *(round(v, 2) if isinstance(v, float) else v for v in r))
print("median sleep", round(sorted(r[0] for r in rows)[30], 2))
