"""Another program has a file of his open at the very moment he writes it. He must stay awake, lose nothing, and never
leave two files behind that disagree. No models and no graphics card: made-up fingerprints in an empty scratch folder.

Usage: save_test.py <folder with eyes.py> <empty scratch folder>
"""
import contextlib
import ctypes
import io
import json
import sys
import threading
import time
from ctypes import wintypes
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
kernel.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD,
                               wintypes.DWORD, wintypes.HANDLE]
kernel.CloseHandle.argtypes = [wintypes.HANDLE]


def check(label, ok):
    checks.append(bool(ok))
    print(("PASS  " if ok else "FAIL  ") + label, flush=True)


@contextlib.contextmanager
def held(path, share=0):
    """Another program has the file open. share 0: nobody else may touch it. share 3: others may read and write it, but
    not replace or remove it (this is how most programs open a file)."""
    handle = kernel.CreateFileW(str(path), 0x80000000, share, None, 3, 0x80, None)
    if handle in (None, wintypes.HANDLE(-1).value):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        yield
    finally:
        kernel.CloseHandle(handle)


def attempt(work):
    """What the work gave back, or the name of the error it stumbled over, and what it printed."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        try:
            result = work()
        except Exception as error:  # noqa: BLE001
            result = type(error).__name__
    return result, out.getvalue()


def patch():
    return torch.nn.functional.normalize(torch.randn(6, 384), dim=1)


def on_disk(folder):
    with np.load(folder / "fingerprints.npz") as data:
        owner = data["owner"].tolist()
    things = json.loads((folder / "things.json").read_text(encoding="utf-8"))["things"]
    return owner, {t["id"]: t for t in things}


def agree(folder):
    owner, things = on_disk(folder)
    return set(owner) <= set(things)


def same(m, folder):
    """Is what stands on disk what he has in mind?"""
    owner, things = on_disk(folder)
    return owner == m.owner.tolist() and list(things.values()) == json.loads(json.dumps(list(m.things.values())))


def diary(folder):
    return [json.loads(line)["event"] for line in (folder / "diary.jsonl").read_text(encoding="utf-8").splitlines()]


def begin(name):
    folder = scratch / name
    folder.mkdir(parents=True)
    m = eyes.Memory(cpu, folder, 384)
    for _ in range(3):
        m.learn(patch(), time.time())
    m.note("opened_eyes")
    m.tell(1, "Mug", "It holds coffee.", "Tester", time.time())
    m.tell(2, "Lamp", "", "Tester", time.time())
    m.said("guide", "Hello.", time.time(), "Tester")
    m.save()
    return folder, m


# -- his two memory files -------------------------------------------------------
for file in ("things.json", "fingerprints.npz"):
    for share, how in ((3, "open"), (0, "locked")):
        folder, m = begin(f"{file}-{share}")
        new = patch()
        thing, _ = m.learn(new, time.time())
        with held(folder / file, share):
            first, said = attempt(m.save)
            check(f"{file} {how} elsewhere: the save does not go through, and he does not stumble ({first})", first is False)
            check(f"{file} {how} elsewhere: a single miss is not announced", said == "")
            check(f"{file} {how} elsewhere: it stays marked as still to be written", m.dirty)
            told, _ = attempt(lambda: m.tell(3, "Book", "", "Tester", time.time()))
            check(f"{file} {how} elsewhere: what a person tells him is taken in ({told})", told is True)
        check(f"{file} {how} elsewhere: the files left behind agree with each other", agree(folder))
        again, _ = attempt(lambda: eyes.Memory(cpu, folder, 384))
        _, who = again.match(new)
        check(f"{file} {how} elsewhere: he could open again from them and look at the new thing",
              all(i in again.things for i in set(who.tolist())))
        done, _ = attempt(m.save)
        check(f"{file} {how} elsewhere: once it is free, everything is written ({done})",
              done is True and not m.dirty and same(m, folder) and thing in on_disk(folder)[1]
              and (folder / "pages" / "Book.md").exists())
        check(f"{file} {how} elsewhere: no half-written file is left", not list(folder.glob("*.tmp.*")))

# -- his diary and the talk with him ----------------------------------------------
folder, m = begin("diary")
before = diary(folder)
with held(folder / "diary.jsonl"), held(folder / "talk.jsonl"):
    ok, _ = attempt(lambda: (m.note("first_saw", thing=1), m.note("saw_again", thing=1, away=60), m.said("him", "Good day.", time.time())))
    check(f"diary locked elsewhere: he goes on ({'no error' if isinstance(ok, tuple) else ok})", isinstance(ok, tuple))
    check("diary locked elsewhere: the page still shows the new lines", [e["event"] for e in m.recent][-2:] == ["first_saw", "saw_again"])
    m.learn(patch(), time.time())
    result, _ = attempt(m.save)
    check("diary locked elsewhere: what he has seen is written all the same", result is False and same(m, folder))
attempt(lambda: m.note("closed_eyes"))
attempt(m.save)
check("once it is free, the lines that waited go in, in order and once each",
      diary(folder) == before + ["first_saw", "saw_again", "closed_eyes"])
check("so does the talk", [json.loads(x)["text"] for x in (folder / "talk.jsonl").read_text(encoding="utf-8").splitlines()] == ["Hello.", "Good day."])

# -- the pages ----------------------------------------------------------------------
folder, m = begin("pages")
pages = folder / "pages"
with held(pages / "Mug.md"):
    result, _ = attempt(lambda: (m.tell(1, "", "It is blue.", "Tester", time.time()), m.tell(2, "", "It is bright.", "Tester", time.time())))
    check("a page locked elsewhere: he goes on, and the other page and his memory are written",
          result == (True, True) and "It is bright." in (pages / "Lamp.md").read_text(encoding="utf-8") and same(m, folder))
attempt(m.save)
check("once it is free, the page gets its new line", "It is blue." in (pages / "Mug.md").read_text(encoding="utf-8"))
with held(pages / "Lamp.md", 3):
    result, _ = attempt(lambda: m.tell(2, "Desk lamp", "", "Tester", time.time()))
    check("a page whose name goes out of use is open elsewhere: he goes on", result is True and (pages / "Desk lamp.md").exists())
attempt(m.save)
check("once it is free, the old page goes", sorted(p.name for p in pages.glob("*")) == ["Desk lamp.md", "Mug.md"])

# -- how often he tries, and what he says -----------------------------------------------
folder, m = begin("pace")
eyes.SAVE_EVERY, tries, plain = 0.5, [], m.save
m.save = lambda: (tries.append(time.time()), plain())[1]
m.learn(patch(), time.time())
with held(folder / "things.json"):
    def looks():
        until = time.time() + 2.6
        while time.time() < until:
            m.save_if_due()
            time.sleep(0.02)
    result, said = attempt(looks)
check(f"while a file stays locked he tries again at his usual pace, not at every look ({len(tries)} times in 2.6 s at one per 0.5 s)",
      result is None and 3 <= len(tries) <= 6)
check("he says it once, and names the file", said.count("\n") == 1 and "things.json" in said)
time.sleep(0.6)
_, said = attempt(m.save_if_due)
check("and says once that it is written again", said.count("\n") == 1 and "again" in said and same(m, folder))
eyes.SAVE_EVERY = 5.0

# -- closing his eyes ---------------------------------------------------------------------
folder, m = begin("closing")
m.learn(patch(), time.time())
lock = held(folder / "things.json")
lock.__enter__()
threading.Timer(1.2, lambda: lock.__exit__(None, None, None)).start()
result, _ = attempt(lambda: m.save_at_last())
check("closing his eyes, he waits for a file that comes free", result is True and same(m, folder))
eyes.SAVE_LAST = 1.0
m.learn(patch(), time.time())
with held(folder / "things.json"):
    began = time.time()
    result, _ = attempt(lambda: m.save_at_last())
    check("but not for ever, and then he says it did not go through", result is False and time.time() - began < 4 and "things.json" in getattr(m, "trouble", ""))
check("and the files left behind agree", agree(folder))


def stopped():
    raise KeyboardInterrupt


folder, m = begin("stopped")
m.save = stopped                                      # Ctrl+C a second time, in the middle of the last save
result, _ = attempt(lambda: m.save_at_last())
check("stopped in the middle of the last save, he closes and has a reason to give", result is False and getattr(m, "trouble", "") != "" and agree(folder))

# -- two files that disagree already --------------------------------------------------------
folder, m = begin("torn")
old = (folder / "things.json").read_bytes()
new = patch()
m.learn(new, time.time())
m.save()
(folder / "things.json").write_bytes(old)             # what the program before 2026-12-22 could leave behind
check("(the two files now disagree)", not agree(folder))
torn = eyes.Memory(cpu, folder, 384)
_, who = torn.match(new)
check("fingerprints of a thing that is not on the list are let go when he opens", all(i in torn.things for i in set(who.tolist())))
attempt(torn.save)
check("and the files agree again after the next save", agree(folder) and same(torn, folder))
sound, m = begin("sound")
fresh = eyes.Memory(cpu, sound, 384)
check("a sound memory is opened as it is", torch.equal(fresh.bank, m.bank.to(torch.float16).to(fresh.dtype))
      and torch.equal(fresh.owner, m.owner) and fresh.things == m.things and not fresh.dirty)
empty = scratch / "empty"
nothing = eyes.Memory(cpu, empty, 384)
nothing.save()
check("an empty memory can be written and opened", len(eyes.Memory(cpu, empty, 384).things) == 0)

print(f"\n{sum(checks)} of {len(checks)} passed")
sys.exit(0 if all(checks) else 1)
