"""Measures room and speed when a guide talks with him: his eyes, the guide model and the language model together.
Runs a build on the stock pictures with the network blocked, names two things so that his thoughts and questions
flow as in real use, types to him, and times each answer. Reads only text and numbers from the viewer's addresses.
Usage: talk_room.py <build folder> <scratch memory folder> <log file>

The line it is held to is written in talk_trial.py, before this was first run."""
import http.client
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

build, memory, log_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
MIDDLE_LOOKS, SLOW_SHARE, MOST_MIB, MIDDLE_WAIT, LONGEST_WAIT = 5, 0.10, 5000, 10.0, 30.0
SAY = ["what do you see", "what do you know about the car", "who am i", "what is a giraffe", "hello",
       "what are you thinking about", "whose car is it", "how many things do you know", "tell me about the cat",
       "is the car fast"]
here = Path(__file__).resolve().parent
port = 8767
origin = f"http://127.0.0.1:{port}"
env = dict(os.environ, HF_HOME=r"D:\Client\Eyes\models", HF_HUB_OFFLINE="1")
log = open(log_path, "w", encoding="utf-8")
proc = subprocess.Popen([sys.executable, "-I", "-B", "-X", "utf8", str(here / "mind_run.py"), str(build / "eyes.py"), "4",
                         "--pictures", r"D:\Client\Eyes\test-pictures", "--memory", str(memory), "--port", str(port),
                         "--seconds", "420", "--mind-log"], stdout=log, stderr=subprocess.STDOUT, env=env)
started = time.time()
checks = []


def check(label, ok):
    checks.append(bool(ok))
    print(f"[{time.time() - started:5.0f}s] " + ("PASS  " if ok else "FAIL  ") + label, flush=True)


def call(method, path, body=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    headers = {"Content-Type": "application/json", "Origin": origin} if method == "POST" else {}
    conn.request(method, path, body=json.dumps(body).encode() if body is not None else None, headers=headers)
    response = conn.getresponse()
    text = response.read().decode("utf-8", "replace")
    conn.close()
    try:
        return response.status, json.loads(text)
    except ValueError:
        return response.status, text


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
        time.sleep(0.25)
    print(f"[{time.time() - started:5.0f}s] timed out waiting for {what}", flush=True)
    return None


def concept(name):
    return next((c for c in call("GET", "/memory")[1]["concepts"] if c["name"].casefold() == name), None)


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
                samples.append((looks, gpu[0], message.get("guide"), message.get("mind")))
                second, looks = int(time.time()), 0
            looks += 1
    except (OSError, ValueError):
        pass


if wait("the viewer page", lambda: call("GET", "/memory")[0] == 200, 60) is None:
    raise SystemExit("his eyes did not open")
threading.Thread(target=watch_gpu, daemon=True).start()
threading.Thread(target=watch_looks, daemon=True).start()

car = wait('the guide model to name a "car"', lambda: concept("car"), 150)
cat = wait('the guide model to name a "cat"', lambda: concept("cat"), 90)
voice = wait("his inner voice", lambda: call("GET", "/mind")[1].get("state") == "ready", 120)
check("the guide model named a car and a cat, and his inner voice is ready", car and cat and voice)
call("POST", "/tell", {"thing": car["things"][0], "name": "car", "by": "Tester",
                       "note": "It is my old car. I drive it to the office every day."})
call("POST", "/tell", {"thing": cat["things"][0], "name": "cat", "by": "Tester",
                       "note": "She is called Mimi. She sleeps most of the day."})
time.sleep(6)

waits = []
for text in SAY:
    last = call("GET", "/mind")[1]["last"]
    sent = time.time()
    status, taken = call("POST", "/say", {"text": text, "by": "Tester"})
    if status != 200 or not taken.get("ok"):
        print(f"[{time.time() - started:5.0f}s] {text!r} was not taken ({status} {taken})", flush=True)
        continue

    def answered():
        lines = call("GET", f"/mind?after={last}")[1]["lines"]
        return next((line for line in lines if line["kind"] == "said" or
                     (line["kind"] == "lost" and line.get("what") == "reply")), None)

    line = wait(f"his answer to {text!r}", answered, 70)
    took = time.time() - sent
    if line and line["kind"] == "said":
        waits.append(took)
        print(f"[{time.time() - started:5.0f}s] {took:5.1f} s  {text!r} -> {line['text']!r}", flush=True)
    else:
        print(f"[{time.time() - started:5.0f}s] {took:5.1f} s  {text!r} -> no answer kept ({line and line.get('why')})", flush=True)
    time.sleep(4)

stop.set()
call("POST", "/forget")
try:
    proc.wait(timeout=5)
except subprocess.TimeoutExpired:
    proc.terminate()
    proc.wait(timeout=20)
log.close()
lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
check("no outgoing connection was tried", not any(line.startswith("BLOCKED") for line in lines))
check("nothing went wrong in his own output", not any(word in line for line in lines for word in ("Traceback", "could not")))
check(f"he answered {len(waits)} of the {len(SAY)} things said to him", len(waits) == len(SAY))
if waits:
    ordered = sorted(waits)
    middle = ordered[len(ordered) // 2]
    check(f"talking: the middle wait was {middle:.1f} s (line: {MIDDLE_WAIT:.0f} or less)", middle <= MIDDLE_WAIT)
    check(f"talking: the longest wait was {ordered[-1]:.1f} s (line: {LONGEST_WAIT:.0f} or less)", ordered[-1] <= LONGEST_WAIT)
ready = [row for row in samples if row[2] == "ready" and row[3] == "ready"]
if ready:
    looks = sorted(row[0] for row in ready)
    slow = sum(1 for value in looks if value < 4)
    middle, most = looks[len(looks) // 2], max(row[1] for row in ready)
    print(f"looks per second with all three models loaded, over {len(ready)} s: lowest {looks[0]}, middle {middle}, "
          f"highest {looks[-1]}; seconds under 4: {slow}; graphics memory highest {most} MiB")
    check(f"speed: the middle second has {middle} looks (line: {MIDDLE_LOOKS} or more)", middle >= MIDDLE_LOOKS)
    check(f"speed: {slow} of {len(ready)} seconds had under 4 looks (line: fewer than 1 in {round(1 / SLOW_SHARE)})", slow < SLOW_SHARE * len(ready))
    check(f"room: the graphics memory in use peaked at {most} MiB (line: {MOST_MIB} or less)", most <= MOST_MIB)
else:
    check("the three models were loaded together long enough to measure", False)
print(f"{sum(checks)} of {len(checks)} passed")
