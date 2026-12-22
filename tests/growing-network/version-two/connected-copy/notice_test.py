"""His growing network inside his program: who gets a cell, what he says when something surprises him, and that nothing
that goes wrong in it closes his eyes. Made-up days, no models, no camera, an empty scratch folder.

Usage: notice_test.py <folder with eyes.py> <empty scratch folder>
"""
import contextlib
import ctypes
import inspect
import io
import sys
from ctypes import wintypes
from datetime import datetime, timedelta
from pathlib import Path

dev, scratch = sys.argv[1], Path(sys.argv[2])
sys.path.insert(0, dev)
import eyes  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402

cpu = torch.device("cpu")
torch.manual_seed(20261222)
checks = []
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.CreateFileW.restype = wintypes.HANDLE
kernel.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
kernel.CloseHandle.argtypes = [wintypes.HANDLE]


def check(label, ok):
    checks.append(bool(ok))
    print(("PASS  " if ok else "FAIL  ") + label, flush=True)


def stamp(day, minute, hour=10):
    return (datetime(2027, 1, 4) + timedelta(days=day, hours=hour, minutes=minute)).timestamp()


class Room:
    """A memory with made-up things, and a view in which each stands in one of the 12 parts (or in none)."""

    def __init__(self, name):
        self.memory = eyes.Memory(cpu, scratch / name, 32)
        self.noticer, self.mind, self.at = None, eyes.Mind(None, eyes.queue.Queue()), {}
        self.open()

    def open(self):
        self.noticer = eyes.Noticer(self.memory)

    def thing(self, field, guess="", name="", more="", lasting=True):
        prints = eyes.F.normalize(torch.randn(1, 32) + 0.01 * torch.randn(6, 32), dim=1)
        thing_id, _ = self.memory.learn(prints, stamp(0, 0))
        self.memory.things[thing_id]["lasting"] = lasting
        if guess:
            self.memory.guided(thing_id, "", guess, "", 0.5, stamp(0, 0))
        if name:
            self.memory.tell(thing_id, name, more, "guide", stamp(0, 0))
        self.at[thing_id] = field
        return thing_id

    def view(self, places):
        owner, field = np.full((eyes.GRID_H, eyes.GRID_W), -1), eyes.PATCH_FIELD.reshape(eyes.GRID_H, eyes.GRID_W)
        for thing_id, at in places.items():
            fields, big = (at, True) if isinstance(at, set) else ({at}, False)
            for f in fields:
                rows, cols = np.nonzero(field == f)
                few = slice(None) if big else slice(3 * list(places).index(thing_id) % 60, 3 * list(places).index(thing_id) % 60 + 8)
                owner[rows[few], cols[few]] = thing_id
        return owner

    def live(self, day, minutes=60, change=None, hour=10, answer=None):
        """He looks for a while, four looks a minute. `change(minute, places)` alters what is in view."""
        for minute in range(minutes):
            places = dict(self.at)
            if change:
                change(minute, places)
            owner = self.view(places)
            for quarter in range(4):
                now = stamp(day, minute, hour) + 15 * quarter
                self.noticer.look(self.memory, [i for i in places if (owner == i).any()], owner, np.zeros_like(owner, bool), now, self.mind)
            if answer:
                answer(minute, now)

    def said(self):
        return [line for line in self.memory.recent if line["event"] == "noticed"]

    def open_questions(self):
        return [(c["name"], q["q"]) for c in self.memory.concepts.values() for q in c.get("questions", []) if q["state"] == "open"]


@contextlib.contextmanager
def held(path):
    handle = kernel.CreateFileW(str(path), 0x80000000, 0, None, 3, 0x80, None)
    assert handle not in (None, wintypes.HANDLE(-1).value)
    try:
        yield
    finally:
        kernel.CloseHandle(handle)


def quiet(work):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        result = work()
    return result, out.getvalue()


# -- who gets a cell -----------------------------------------------------------------
r = Room("who")
chair, lamp, cup = r.thing(0, "chair", "chair"), r.thing(5, "lamp"), r.thing(10, "cup", "my cup")
r.thing(1, "person"), r.thing(2, "human hand"), r.thing(3, "tie"), r.thing(4, "man", "Omar"), r.thing(6, "", "Sara", "She is my sister.")
r.thing(7), r.thing(8, "book", lasting=False)
r.thing(6, "", "Bilal"), r.thing(8, "skier", "Hamza"), r.thing(9, "snowboard rider")
r.memory.guided(r.thing(11), "", "chair", "A man sitting on a chair.", 0.5, stamp(0, 0))
r.memory.guided(lamp, "lamp", "lamp", "", 0.99, stamp(0, 0))
r.live(0, 5)
keys = lambda: set(r.noticer.net.at)
concept = lambda thing_id: f"c{r.memory.things[thing_id]['concept']}"
check(f"cells for the chair, the lamp and the cup, and for nothing else: {sorted(keys())}", keys() == {concept(chair), concept(lamp), concept(cup)})
check("no cell for a person, a hand, a tie, Omar, Sara, a thing without a word, one that only passed by, "
      "Bilal of whom nothing else is known, a skier, a rider, or a chair with a man on it", len(r.noticer.net.cells) == 3)

plant = r.thing(9, "plant")
r.live(0, 5, hour=11)
check("a thing with only a guess gets a cell of its own", f"t{plant}" in keys())
seen = r.noticer.net.cells[r.noticer.net.at[f"t{plant}"]].seen
r.memory.tell(plant, "fern", "", "guide", stamp(0, 0))
r.live(0, 2, hour=12)
check("it is given a name: the same cell goes on under the name", f"t{plant}" not in keys() and r.noticer.net.cells[r.noticer.net.at[concept(plant)]].seen > seen)
r.memory.tell(chair, "my chair", "", "guide", stamp(0, 0))
r.live(0, 2, hour=13)
check("the chair is renamed: still one cell", concept(chair) in keys() and len(keys()) == 4)
other = r.thing(11, "fern")
r.live(0, 5, hour=14)
r.memory.tell(other, "fern", "", "guide", stamp(0, 0))
r.live(0, 2, hour=15)
check("a second part is given the same name: one cell for both", f"t{other}" not in keys() and len(keys()) == 4)
r.memory.things[cup]["guess"] = {"name": "human face", "line": "", "sure": 0.9}
r.live(0, 2, hour=16)
check("the cup turns out to be part of a person: its cell is gone", concept(cup) not in keys() and not any("cup" in str(m) for m in r.noticer.net.moments))
stray = {c.id for c in r.noticer.net.cells}
check("and no old moment still speaks of it", all(set(m[2]) | set(m[3]) <= stray for m in r.noticer.net.moments))

# -- a week, and then something is different ----------------------------------------------
r = Room("week")
chair, lamp, cup, book = r.thing(0, "chair", "chair"), r.thing(5, "lamp"), r.thing(10, "cup", "cup"), r.thing(3, "book", "book")
person = r.thing(None, "person")
r.memory.guided(lamp, "lamp", "lamp", "", 0.99, stamp(0, 0))
del r.at[person]
for day in range(6):
    r.live(day)
    r.noticer.close(r.memory)
    r.open()
check("six ordinary days: nothing to say", not r.said() and not r.open_questions())
check("closing and opening every day, he still has his four cells", len(r.noticer.net.cells) == 4 and (scratch / "week" / "network.npz").exists())

r.live(6, 60, lambda m, p: p.pop(chair) if m >= 20 else None)
check(f"the chair is gone: one line in his diary: {[s['text'] for s in r.said()]}", [s["what"] for s in r.said()] == ["missing"] and r.said()[0]["name"] == "chair")
check(f"and one question: {r.open_questions()}", r.open_questions() == [("chair", 'I expected "chair" to be here now, but it is not. Where is it?')])
number = r.memory.things[chair]["concept"]
r.memory.answer(number, "I took it to the kitchen.", "guide", stamp(6, 90))
check("the answer goes on the chair's page with his question", any(e.get("text") == "I took it to the kitchen." and "expected" in e.get("q", "") for e in r.memory.concepts[number]["told"]))
r.noticer.close(r.memory), r.open()

r.live(7, 60, lambda m, p: p.pop(lamp) if m >= 20 else None)
check("the lamp, named only by the guide model, is gone: a line in his diary, no question", r.said()[-1]["name"] == "lamp" and not r.open_questions())
r.noticer.close(r.memory), r.open()

lines = len(r.said())
r.live(8, 60, lambda m, p: (p.pop(cup), p.update({person: {10, 11}})) if m >= 20 else None)
check("a person stands in front of the cup: he cannot tell, and says nothing", len(r.said()) == lines and not r.open_questions())
r.noticer.close(r.memory), r.open()

r.live(9, 60, lambda m, p: p.update({book: 8}) if m >= 20 else None)
check(f"the book stands somewhere else: {r.open_questions()}", r.open_questions() == [("book", '"book" is not in its usual place. Why was it moved?')])
number = r.memory.things[book]["concept"]
r.memory.answer(number, "", "guide", stamp(9, 90))
r.noticer.close(r.memory), r.open()

# -- his turn to speak ----------------------------------------------------------------------
r.live(10, 60), r.noticer.close(r.memory), r.open()
others = [r.thing(None, "box", f"box {n}") for n in range(3)]
for each in others:
    del r.at[each]
    r.memory.ask(r.memory.things[each]["concept"], "What is in it?", None, stamp(11, 0))
r.live(11, 32, lambda m, p: p.pop(cup) if m >= 15 else None)
check("three questions are waiting already: he writes down what he noticed and keeps the question back",
      r.said()[-1]["name"] == "cup" and len(r.open_questions()) == 3 and r.noticer.pending)
r.memory.answer(r.memory.things[others[0]]["concept"], "", "guide", stamp(11, 33))
r.live(11, 3, lambda m, p: p.pop(cup), hour=10.55)
check("one is answered: now it is his turn", ("cup", 'I expected "cup" to be here now, but it is not. Where is it?') in r.open_questions() and not r.noticer.pending)
cup_concept = r.memory.concepts[r.memory.things[cup]["concept"]]
r.memory.answer(cup_concept["id"], "", "guide", stamp(11, 50))
r.noticer.pending = (cup_concept["id"], "too late", stamp(11, 0))
r.live(11, 2, hour=12)
check("a question that waited longer than 15 minutes is let go", not r.noticer.pending and not any("too late" in q for _, q in r.open_questions()))
cup_concept["questions"].append({"t": 0, "q": "again", "state": "skipped", "noticed": True})
r.noticer._noticed(r.memory, eyes.Experience.moment.__globals__["Surprise"]("odd", f"c{cup_concept['id']}", 0.0, 0.0, []), stamp(12, 0))
check("set aside twice: he notes it and asks no more", r.said()[-1]["what"] == "odd" and not r.noticer.pending)
for each in others[1:]:
    r.memory.answer(r.memory.things[each]["concept"], "", "guide", stamp(12, 0))
r.mind.reset()
r.mind.wonder(r.memory, [cup], stamp(12, 5), 0)
check("what he noticed does not use up his own questions: he still asks his first one about the cup", ("cup", 'What should I know about "cup"?') in r.open_questions())

mind, r.mind = r.mind, None
number = r.memory.things[book]["concept"]
r.live(12, 2, hour=11)
r.noticer._noticed(r.memory, eyes.Experience.moment.__globals__["Surprise"]("odd", f"c{number}", 0.0, 0.0, []), stamp(12, 2, 11))
had, waiting = r.noticer.pending, r.open_questions()
r.live(12, 1, hour=11 + 2 / 60)
check("he is started without his inner voice: he writes down what he noticed and asks nothing",
      had and r.said()[-1]["name"] == "book" and not r.noticer.pending and r.open_questions() == waiting)
r.mind = mind

# -- the camera is turned, and he is cut off in the middle of a day ---------------------------------
week = r
r = Room("turned")
for f, word in ((0, "chair"), (1, "cup"), (4, "book"), (5, "clock"), (8, "box")):
    r.thing(f, word, word)
for day in range(7):
    r.live(day), r.noticer.close(r.memory), r.open()
r.live(7, 60, lambda m, p: p.update({i: f + 2 for i, f in p.items()}))
check(f"the camera is turned: one line in his diary for all of it, and no question: {[s['text'] for s in r.said()]}",
      [s["what"] for s in r.said()] == ["everything"] and not r.open_questions())
r.noticer.save()
left = eyes.Experience.load(r.noticer.folder).unslept
r.open()
check(f"he is cut off before he could sleep on it ({left} moments): he does so when he is opened again", left > 0 and r.noticer.net.unslept == 0)
r = Room("left open")
chair = r.thing(0, "chair", "chair")
r.thing(5, "lamp"), r.thing(10, "cup", "cup"), r.thing(3, "book", "book")
for day in range(7):
    r.live(day)
r.live(7, 60, lambda m, p: p.pop(chair) if m >= 20 else None)
check(f"nobody closes him for a week: he goes through each day when the next one begins, and misses the chair all the same: {[s['text'] for s in r.said()]}",
      [s["what"] for s in r.said()] == ["missing"] and 0 < r.noticer.net.unslept <= 60)
r = week

# -- what can go wrong -------------------------------------------------------------------------
_, words = quiet(lambda: r.live(13, 3))
real, r.noticer.net.moment = r.noticer.net.moment, lambda *a, **k: 1 / 0
_, words = quiet(lambda: r.live(13, 3, hour=11))
check("something goes wrong inside the network: he says so once, and goes on looking", words.count("His network") == 1)
r.noticer.net.moment = real
with held(scratch / "week" / "network.npz"):
    ok, words = quiet(r.noticer.save)
check("another program has the network's file open: he goes on, and keeps it in mind", ok is False and len(r.noticer.net.cells) >= 4)
check("and writes it down the next time", r.noticer.save() is True)
r.live(13, 5, hour=12)
file, aside = scratch / "week" / "network.npz", scratch / "week" / "network.damaged.npz"
on_disk = lambda: eyes.Experience.load(r.noticer.folder)
check("he writes it down every minute: if the window is closed on him, no more than the last one is lost", list(on_disk().moments) == list(r.noticer.net.moments))


def stop(*_, **__):
    raise KeyboardInterrupt


for sleep, label in ((stop, "Ctrl+C is pressed again while he goes through the day: he closes at once"),
                     (lambda *a, **k: 1 / 0, "something goes wrong while he goes through the day: he closes all the same")):
    r.noticer.net.sleep = sleep
    try:
        quiet(lambda: r.noticer.close(r.memory))
        out = False
    except (KeyboardInterrupt, ZeroDivisionError):
        out = True
    check(f"{label}, and the day is kept to be gone through later", not out and on_disk().unslept >= 5)
    del r.noticer.net.sleep
order = inspect.getsource(eyes.main)
check("when he closes his eyes, his memory is written down before he goes through the day",
      order.index("memory.save_at_last()") < order.index("noticer.close(memory)"))
r.noticer.close(r.memory)
good, cells = file.read_bytes(), len(r.noticer.net.cells)
with held(file):
    _, words = quiet(r.open)
    _, more = quiet(lambda: (r.live(13, 3, hour=14), r.noticer.close(r.memory)))
check("another program has the file open when he opens his eyes: he says so once, and leaves the file as it is",
      words.count("cannot be opened just now") == 1 and not more and file.read_bytes() == good)
_, words = quiet(lambda: r.live(13, 2, hour=15))
check(f"it is free again: he has all of it back, and says so: {words.strip()}", "is open now" in words and cells >= 4 and len(r.noticer.net.cells) == cells)
r.live(13, 4, hour=16)
mine, days, left = eyes.Experience.sleep, len(r.noticer.net.days), r.noticer.net.unslept
eyes.Experience.sleep = lambda *a, **k: 1 / 0
_, words = quiet(r.open)
check("something goes wrong while he goes through the day at opening: he keeps what he had, and the file stays where it is",
      "could not go through the day" in words and len(r.noticer.net.cells) == cells and r.noticer.net.unslept == left > 0 and file.exists() and not aside.exists())
_, words = quiet(lambda: r.live(14, 4, hour=9))
check("the same when a day is over: he goes on with the next one", len(r.noticer.net.cells) == cells and r.noticer.net.days[-1] == eyes.day_of(stamp(14, 0, 9))
      and len(r.noticer.net.days) == days + 1 and not r.noticer.shut)
eyes.Experience.sleep = mine
for what, damaged in (("nonsense", b"not a network"), ("cut short", good[:len(good) // 2]), ("empty", b"")):
    file.write_bytes(damaged)
    _, words = quiet(r.open)
    check(f"the file is damaged ({what}): he puts it aside, starts afresh and says so",
          "starts afresh" in words and not r.noticer.net.cells and not file.exists() and aside.exists() and aside.read_bytes() == damaged)
r.live(14, 5), r.noticer.close(r.memory)
r.memory.save(), r.memory.forget(), r.noticer.reset()
check("he forgets everything: the network too, and the damaged one", not file.exists() and not aside.exists() and not r.noticer.net.cells)
r.live(15, 5)
check("and goes on from nothing", len(r.noticer.net.cells) == 0)

# -- started twice ---------------------------------------------------------------------------------
first = eyes.PageServer((eyes.HOST, 0), eyes.make_handler(eyes.Hub(), 0))
try:
    eyes.PageServer((eyes.HOST, first.server_address[1]), eyes.make_handler(eyes.Hub(), 0)).server_close()
    refused = False
except OSError:
    refused = True
first.server_close()
check("he is started a second time while he is open: refused", refused)
print(f"\n{sum(checks)} of {len(checks)} passed")
sys.exit(0 if all(checks) else 1)
