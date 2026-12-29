"""Runs the whole program on the stock pictures with his reflections, plays the guide on the viewer's addresses, and plays
ollama.com with a stand-in on this laptop that takes 3 to 14 seconds over a line, as the real one did. Three starts: one
long one that begins switched off, one that finds the switch on, and one with --no-reflect. Reads only text and numbers.

Usage: reflect_drive.py <build folder> <empty scratch memory folder> <log file> [seconds]

The line for speed and room is the one of mind_drive.py, kept from 2026-12-08: with all three models loaded the middle
second has 5 looks or more, fewer than 1 second in 10 has under 4 looks, and the graphics memory in use never passes
5,000 MiB. It was written down here before this was first run."""
import http.client
import json
import os
import random
import subprocess
import sys
import threading
import time
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import ollama_standin as standin  # noqa: E402

build, memory, log_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
seconds = int(sys.argv[4]) if len(sys.argv) > 4 else 660
MIDDLE_LOOKS, SLOW_SHARE, MOST_MIB = 5, 0.10, 5000        # the line for speed and room, see above
REST, SETTLE = 20, 6                                      # shorter than his own 60 and 60, to see more in one run
port = 8767
origin = f"http://127.0.0.1:{port}"
if memory.exists() and any(memory.iterdir()):
    raise SystemExit("the scratch memory has to be empty")
dice = random.Random(20261229)
ollama = standin.StandIn(slow=lambda: dice.uniform(3, 14))
log = open(log_path, "w", encoding="utf-8")
started, checks, proc = time.time(), [], None


def check(label, ok, found=""):
    checks.append(bool(ok))
    print(f"[{time.time() - started:5.0f}s] " + ("PASS  " if ok else "FAIL  ") + label + ("" if ok or found == "" else f"   [{found}]"), flush=True)


def start(length, *more):
    global proc
    env = dict(os.environ, HF_HOME=str(here.parent / "models"), HF_HUB_OFFLINE="1")
    proc = subprocess.Popen([sys.executable, "-I", "-B", "-X", "utf8", str(here / "reflect_run.py"), str(build / "eyes.py"), str(ollama.port),
                             "4", str(REST), str(SETTLE), "--pictures", str(here.parent / "test-pictures"), "--memory", str(memory),
                             "--port", str(port), "--seconds", str(length), "--mind-log", "--guide-log",
                             "--library", str(here.parent / "library"), *more], stdout=log, stderr=subprocess.STDOUT, env=env)


def call(method, path, body=None, sender=origin):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    data = json.dumps(body).encode() if body is not None else None
    try:
        conn.request(method, path, body=data, headers={"Origin": sender} if sender and method == "POST" else {})
        response = conn.getresponse()
        text = response.read().decode("utf-8", "replace")
    finally:
        conn.close()
    try:
        return response.status, json.loads(text)
    except ValueError:
        return response.status, text


def mem():
    return call("GET", "/memory")[1]


def concept(name):
    return next((c for c in mem()["concepts"] if c["name"].casefold() == name), None)


def view():
    return call("GET", "/mind")[1]["reflect"]


def wish(**what):
    status, said = call("POST", "/reflect", what)
    return status == 200 and said.get("ok") is True


def wait(what, test, timeout):
    until = time.time() + timeout
    while time.time() < until:
        if proc.poll() is not None:
            return None
        try:
            found = test()
        except (OSError, KeyError, TypeError):
            found = None
        if found:
            return found
        time.sleep(0.5)
    print(f"[{time.time() - started:5.0f}s] timed out waiting for {what}", flush=True)
    return None


def listed():
    file = memory / "sent.jsonl"
    return [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines()] if file.exists() else []


def went():
    """The words of every request for a line that arrived at the stand-in."""
    return [json.loads(came["body"])["messages"][-1]["content"] for came in ollama.lines()]


def reflection(name, after=0.0):
    found = (concept(name) or {}).get("reflection") or {}
    return found if found.get("text") and found["t"] > after else None


# -- looks per second and graphics memory, sampled all the way through the long start ---------------
samples, gpu, stop = [], [0], threading.Event()


def watch_gpu():
    while not stop.is_set():
        try:
            out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                                 capture_output=True, text=True, timeout=5).stdout
            gpu[0] = int(out.strip().splitlines()[0])
        except Exception:  # noqa: BLE001
            pass
        time.sleep(1.0)


def watch_looks():
    try:
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=15)
        conn.request("GET", "/stream")
        response = conn.getresponse()
        second, looks = int(time.time()), 0
        while not stop.is_set():
            line = response.readline()
            if not line:
                break
            if not line.startswith(b"data: "):
                continue
            message = json.loads(line[6:])
            message.pop("jpg", None)                     # the picture is dropped unread
            if message.get("state") != "seeing":
                continue
            if int(time.time()) != second:
                samples.append((looks, gpu[0], message.get("guide"), message.get("mind"), bool(ollama.busy)))
                second, looks = int(time.time()), 0
            looks += 1
    except (OSError, ValueError):
        pass


print("First start: he comes switched off")
start(seconds)
if wait("the viewer page", lambda: call("GET", "/memory")[0] == 200, 60) is None:
    raise SystemExit("his eyes did not open")
threading.Thread(target=watch_gpu, daemon=True).start()
threading.Thread(target=watch_looks, daemon=True).start()
car = wait('the guide model to name a "car"', lambda: concept("car"), 150)
cat = wait('the guide model to name a "cat"', lambda: concept("cat"), 90)
check('the guide model named a "car" and a "cat" on its own', car and cat)
call("POST", "/tell", {"thing": car["things"][0], "name": "car", "by": "Tester", "note": "It is my old car. I drive it to the office every day."})
call("POST", "/tell", {"thing": cat["things"][0], "name": "cat", "by": "Tester", "note": "She is called Mimi. She sleeps most of the day.", "home": True})
read = wait("him to read about both", lambda: all((concept(name).get("read") or {}).get("text") for name in ("car", "cat")), 60)
time.sleep(SETTLE + 6)
page = call("GET", "/reflect")[1]
shown = {row["name"]: row for row in page["names"]}
check("switched off: he read about both, the page shows what would go, and nothing went anywhere", read and view() == {"on": False}
      and shown["car"]["state"] == "waits" and shown["cat"]["state"] == "home" and not ollama.asked and not (memory / "sent.jsonl").exists()
      and not (memory / "reflect.json").exists(), (view(), {name: row["state"] for name, row in shown.items()}, len(ollama.asked)))
status, _ = call("POST", "/reflect", {"on": True}, sender="http://example.com")
check("another site cannot switch it on", status == 403 and view() == {"on": False})

ollama.on_arrival = lambda came: arrived.append(bool(listed()) and listed()[-1]["text"] == json.loads(came["body"])["messages"][-1]["content"])
arrived = []
check("switched on from the page", wish(on=True) and view()["on"] is True and json.loads((memory / "reflect.json").read_text()) == {"on": True})
first = wait("his first reflection", lambda: reflection("car"), 60)
check(f"he keeps the line about the car: {first and first['text']!r}", first and first["text"].endswith("I think the stand-in wrote this about the car."))
check("what went is what the page showed before, letter for letter", went() == [shown["car"]["text"]], went())
check("he asked for the models without the key first, and then for the line with it", [(came["how"], came["key"] is not None) for came in ollama.asked]
      == [("GET", False), ("POST", True)])
time.sleep(REST + 15)
check("the marked cat does not go", went() == [shown["car"]["text"]] and view()["waiting"] == 0)

check("the mark taken off on the page", wish(concept=cat["id"], home=False))
second = wait("his reflection on the cat", lambda: reflection("cat"), 60)
check("then the cat goes too", second and len(went()) == 2 and went()[1] == shown["cat"]["text"])

question = wait("a question about the car", lambda: next((q for q in concept("car")["questions"] if q["state"] == "open"), None), 90)
call("POST", "/answer", {"concept": car["id"], "text": "It is blue. My father bought it in 1998.", "by": "Tester"})
older = wait("the first line to count as older", lambda: car["id"] in mem()["stale_reflections"], 10)
newer = wait("a newer reflection on the car", lambda: reflection("car", after=first["t"] if first else 0), 90)
check("an answer makes the line older, and a newer one takes its place", question and older and newer and mem()["stale_reflections"] == [])
check("the newer one was written from the answer too", len(went()) == 3 and "My father bought" not in went()[2] and "in 1998" in went()[2], went()[-1][:400])

ollama.plan.append(("status", 503))
call("POST", "/tell", {"thing": cat["things"][0], "name": "", "note": "She is three years old.", "by": "Tester"})
trouble = wait("him to say that Ollama is not working", lambda: view()["trouble"] and view(), 60)
check(f"out of order: he says so and waits: {trouble and trouble['trouble']!r}", trouble and trouble["passes"] and 600 < trouble["again"] - time.time() <= 900)
count = len(ollama.asked)
time.sleep(REST + 8)
check("and asks nothing meanwhile", len(ollama.asked) == count)
check("switched off, then on: he tries again at once", wish(on=False) and wish(on=True)
      and wait("the cat's newer line", lambda: reflection("cat", after=second["t"] if second else 0), 60))

check("removed on the page: the line is gone", wish(concept=cat["id"], remove=True) and not reflection("cat"))
count = len(ollama.asked)
time.sleep(REST + 8)
check("and no other one is asked for", len(ollama.asked) == count)

call("POST", "/tell", {"thing": car["things"][0], "name": "", "note": "It is slow uphill.", "by": "Tester"})
going = wait("a request to be on its way", lambda: view().get("doing"), 60)
check("switched off while an answer is on its way", going and wish(on=False) and view() == {"on": False})
time.sleep(16)
check("the late answer is dropped", newer and concept("car")["reflection"]["t"] == newer["t"])
call("POST", "/tell", {"thing": cat["things"][0], "name": "", "note": "She likes the sun.", "by": "Tester"})
count = len(ollama.asked)
time.sleep(REST + 10)
check("and off is off: nothing goes any more", len(ollama.asked) == count)
check("every request was on his list before it arrived", len(arrived) == len(went()) >= 5 and all(arrived), arrived)
check("the list holds exactly what went out", [line["text"] for line in listed()] == went() and [line["text"] for line in call("GET", "/reflect")[1]["sent"]][::-1] == went())
kinds = {(line["kind"], line.get("why") or "") for line in call("GET", "/mind")[1]["lines"] if line.get("what") == "reflection" or line["kind"] in ("sent", "switched", "trouble")}
check("the view into his mind has all of it", {("sent", ""), ("wrote", ""), ("kept", ""), ("lost", "off"), ("switched", ""), ("trouble", "")} <= kinds, kinds)
handed = [line["notes"] for line in call("GET", "/mind")[1]["lines"] if line["kind"] == "handed"]
check("nothing of it is in what the language model on this laptop was handed", handed and not any("stand-in" in notes for notes in handed))
check("switched on again before he is closed", wish(on=True))
stop.set()
left = max(0, seconds - (time.time() - started)) + 90
proc.wait(timeout=left)
text = (memory / "pages" / "car.md").read_text(encoding="utf-8")
check("the car's page has the line, marked as written online", newer and f"## What he reflects\n\n{newer['text']}\n\n*Written online by Kimi K3.1 Pro, " in text
      or "## What he reflects" in text and "Written online by Kimi K3.1 Pro, " in text)

print("Second start: the switch is found on")
came_before = len(ollama.asked)
start(75)
found = wait("the viewer page", lambda: call("GET", "/memory")[0] == 200 and view()["on"] is True, 60)
check("he is on again, and his lines are still there", found and reflection("car") and call("GET", "/reflect")[1]["on"] is True)
call("POST", "/tell", {"thing": car["things"][0], "name": "", "note": "It needs new tyres.", "by": "Tester"})
check("told something new, he asks again", wait("the next request", lambda: len(ollama.asked) > came_before + 1, 60))
time.sleep(16)
call("POST", "/forget")
gone = wait("him to forget", lambda: not mem()["concepts"] and view() == {"on": False}, 15)
check("forget everything: switched off, and the list set aside", gone and not (memory / "sent.jsonl").exists() and not (memory / "reflect.json").exists()
      and len(list((memory / "forgotten").glob("*/sent.jsonl"))) == 1)
proc.wait(timeout=150)

print("Third start: with --no-reflect, though the switch says on")
(memory / "reflect.json").write_text('{"on": true}', encoding="utf-8")
came_before = len(ollama.asked)
start(45, "--no-reflect")
found = wait("the viewer page", lambda: call("GET", "/memory")[0] == 200 and "lines" in call("GET", "/mind")[1], 60)
check("no reflections at all", found and "reflect" not in call("GET", "/mind")[1] and call("GET", "/reflect")[0] == 404 and wish(on=True) is False)
proc.wait(timeout=150)
check("and nothing was asked", len(ollama.asked) == came_before)

log.close()
lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
check("three runs, and no other connection was tried", not any(line.startswith("BLOCKED") for line in lines) and sum(line.startswith("END OF RUN") for line in lines) == 3)
check("nothing went wrong in his own output", not any(word in line for line in lines for word in ("Traceback", "could not", "Error", "went wrong")))
check("he says at the start that it is on, and only then", sum(line.startswith("His reflections are switched on: ") for line in lines) == 1)
files = [file for file in memory.rglob("*") if file.is_file()] + [log_path]
check(f"no part of the key is in any of {len(files)} files", not any(standin.MADE_UP[:12].encode() in file.read_bytes() for file in files))
ready = [row for row in samples if row[2] == "ready" and row[3] == "ready"]
if ready:
    looks = sorted(row[0] for row in ready)
    slow = sum(1 for value in looks if value < 4)
    middle, most = looks[len(looks) // 2], max(row[1] for row in ready)
    away = sorted(row[0] for row in ready if row[4])
    print(f"looks per second with all three models loaded, over {len(ready)} s: lowest {looks[0]}, middle {middle}, highest {looks[-1]}; seconds "
          f"under 4: {slow}; graphics memory highest {most} MiB; while a request was away ({len(away)} s): middle {away[len(away) // 2] if away else '-'}")
    check(f"speed: the middle second has {middle} looks (line: {MIDDLE_LOOKS} or more)", middle >= MIDDLE_LOOKS)
    check(f"speed: {slow} of {len(ready)} seconds had under 4 looks (line: fewer than 1 in {round(1 / SLOW_SHARE)})", slow < SLOW_SHARE * len(ready))
    check(f"room: the graphics memory in use peaked at {most} MiB (line: {MOST_MIB} or less)", most <= MOST_MIB)
else:
    check("speed and room: all three models were loaded at some point", False)
print("---- his own output, without the guide and mind lines ----")
for line in lines:
    if not line.startswith(("mind:", "guide:")):
        print(line)
print(f"\n{sum(checks)} of {len(checks)} checks passed")
sys.exit(0 if all(checks) else 1)
