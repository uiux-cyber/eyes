"""Runs the scratch build on the stock pictures with the network blocked and plays the guide: agrees with a name,
answers and skips his questions, and checks what he asks and what he thinks. Reads only text and numbers from the
viewer's addresses.
Usage: mind_drive.py <build folder> <scratch memory folder> <log file> [seconds]

The line for speed and room was written here on 2026-12-08, before this was first run with his thoughts switched on:
with all three models loaded the middle second has 5 looks or more, fewer than 1 second in 10 has under 4 looks, and
the graphics memory in use never passes 5,000 MiB. (Before his thoughts: middle 6, one or two seconds under 4 in about
165, highest 3,965 MiB.)"""
import http.client
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

build, memory, log_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
seconds = int(sys.argv[4]) if len(sys.argv) > 4 else 380
MIDDLE_LOOKS, SLOW_SHARE, MOST_MIB = 5, 0.10, 5000        # the line for speed and room, see above
here = Path(__file__).resolve().parent
port = 8767
origin = f"http://127.0.0.1:{port}"
env = dict(os.environ, HF_HOME=r"D:\Client\Eyes\models", HF_HUB_OFFLINE="1")
log = open(log_path, "w", encoding="utf-8")
proc = subprocess.Popen([sys.executable, "-I", "-B", "-X", "utf8", str(here / "mind_run.py"), str(build / "eyes.py"), "4",
                         "--pictures", r"D:\Client\Eyes\test-pictures", "--memory", str(memory), "--port", str(port),
                         "--seconds", str(seconds), "--mind-log", "--guide-log", "--library", r"D:\Client\Eyes\library"],
                        stdout=log, stderr=subprocess.STDOUT, env=env)
started = time.time()
checks = []


def check(label, ok):
    checks.append(bool(ok))
    print(f"[{time.time() - started:5.0f}s] " + ("PASS  " if ok else "FAIL  ") + label, flush=True)


def call(method, path, body=None, with_origin=True, raw=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    headers = {}
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    if data is not None:
        headers["Content-Type"] = "application/json"
    if with_origin and method == "POST":
        headers["Origin"] = origin
    conn.request(method, path, body=data, headers=headers)
    response = conn.getresponse()
    text = response.read().decode("utf-8", "replace")
    conn.close()
    try:
        return response.status, json.loads(text)
    except ValueError:
        return response.status, text


def mem():
    return call("GET", "/memory")[1]


def other_site(path):
    """The status a page on another site gets when it asks for one of his addresses."""
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    conn.request("GET", path, headers={"Origin": "http://example.com"})
    response = conn.getresponse()
    response.read()
    conn.close()
    return response.status


def concept(name):
    return next((c for c in mem()["concepts"] if c["name"].casefold() == name), None)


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


def waiting_question(name):
    c = concept(name)
    return next((q for q in (c or {}).get("questions", []) if q["state"] == "open"), None)


def thought(name, after=0.0):
    """His thought about a name, once it is written from all he has been told (and after the given time)."""
    now = mem()
    c = next((c for c in now["concepts"] if c["name"].casefold() == name), None)
    found = (c or {}).get("thought")
    return found if found and found["t"] > after and c["id"] not in now["stale"] else None


# -- looks per second and graphics memory, sampled all the way through ---------------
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

FIRST = 'What should I know about "car"?'
car = wait('the guide model to name a "car"', lambda: concept("car"), 150)
cat = wait('the guide model to name a "cat"', lambda: concept("cat"), 90)
check('the guide model named a "car" and a "cat" on its own', car and cat and car.get("guide_only") and cat.get("guide_only"))
time.sleep(8)
check("he asks nothing about names only the guide model has given", not any(c.get("questions") for c in mem()["concepts"]))

status, said = call("POST", "/tell", {"thing": car["things"][0], "name": "car", "note": "", "by": "Tester"})
check("a person agrees it is a car", status == 200 and said.get("ok") and not concept("car").get("guide_only"))
status, said = call("POST", "/tell", {"thing": cat["things"][0], "name": "cat", "by": "Tester",
                                      "note": "She is called Mimi. She sleeps most of the day."})
check("a person agrees it is a cat, and tells him more", status == 200 and said.get("ok"))
t_cat = wait("his thought about the cat", lambda: thought("cat"), 60)
check(f"told about the cat, he writes a thought: {t_cat and t_cat['text']!r}", t_cat and t_cat["text"])
check("with only a name, he has no thought about the car", not concept("car").get("thought"))

q1 = wait("his first question about the car", lambda: waiting_question("car"), 70)
check(f"with only a name he asks his set first question: {q1 and q1['q']!r}", q1 and q1["q"] == FIRST)
status, said = call("POST", "/answer", {"concept": car["id"], "text": "It is my old car. I drive it to the office every day.", "by": "Tester"})
check("the answer is taken", status == 200 and said.get("ok"))
t_car = wait("his thought about the car", lambda: thought("car"), 60)
check(f"the answer gives him a thought about the car: {t_car and t_car['text']!r}", t_car and t_car["text"])
q2 = wait("a question written by the language model", lambda: waiting_question("car"), 70)
check(f"then the language model writes the next one: {q2 and q2['q']!r}", q2 and q2["q"] != FIRST and q2["q"].endswith("?"))
status, said = call("POST", "/answer", {"concept": car["id"], "text": "", "by": "Tester"})
check("skipping it is taken", status == 200 and said.get("ok"))
q3 = wait("a third question", lambda: waiting_question("car"), 70)
check(f"after a skip he asks something else: {q3 and q3['q']!r}", q3 and q2 and q3["q"] not in (FIRST, q2["q"]))
call("POST", "/answer", {"concept": car["id"], "text": "It is blue. My father bought it in 1998.", "by": "Tester"})
t_car2 = wait("a newer thought about the car", lambda: thought("car", after=t_car["t"] if t_car else 0.0), 60)
check(f"a second answer gives him a newer thought: {t_car2 and t_car2['text']!r}", t_car2 and t_car and t_car2["t"] > t_car["t"])
q4 = wait("a fourth question", lambda: waiting_question("car"), 70)
check(f"a fourth question, using the new answer or not: {q4 and q4['q']!r}", q4 and q3 and q4["q"] not in (FIRST, q2["q"], q3["q"]))
call("POST", "/answer", {"concept": car["id"], "text": "", "by": "Tester"})

qc = wait("a question about the cat", lambda: waiting_question("cat"), 70)
check(f"told more at once, the cat gets a written question straight away: {qc and qc['q']!r}",
      qc and qc["q"] != 'What should I know about "cat"?' and len(concept("cat")["questions"]) == 1)

status, said = call("POST", "/answer", {"concept": car["id"], "text": "nothing is waiting", "by": "Tester"})
check("an answer with no question waiting is refused", status == 200 and said.get("ok") is False)
status, _ = call("POST", "/answer", {"concept": cat["id"], "text": "x", "by": "Tester"}, with_origin=False)
check("an answer from another site is refused", status == 403)
status, _ = call("POST", "/answer", raw=b"not json")
check("an unreadable answer is refused", status == 400)

time.sleep(55)                                           # a whole round of the pictures with the car's questions used up
now = mem()
car_now = next(c for c in now["concepts"] if c["id"] == car["id"])
check(f"he stops at {len(car_now['questions'])} questions about the car", [q["state"] for q in car_now["questions"]] == ["answered", "skipped", "answered", "skipped"])
others = [c["name"] for c in now["concepts"] if c.get("guide_only") and c.get("questions")]
check("still nothing asked about the guide model's own names", not others)
waiting_now = sum(1 for c in now["concepts"] if any(q["state"] == "open" for q in c.get("questions", [])))
check(f"questions waiting at the end: {waiting_now} (the cat's)", waiting_now == 1)
events = [json.loads(line)["event"] for line in (memory / "diary.jsonl").read_text(encoding="utf-8").splitlines()]
check("his diary has the asking and the answering", {"asked", "answered", "skipped_question"} <= set(events))
thinkers = sorted(c["name"] for c in now["concepts"] if c.get("thought"))
check(f"he has thoughts about the two names a person told him about, and no others: {thinkers}",
      thinkers == ["car", "cat"] and not any(c.get("thought") for c in now["concepts"] if c.get("guide_only")))
check(f"his diary has {events.count('thought')} thoughts: one for the cat and two for the car", events.count("thought") == 3)
check("no thought is waiting to be rewritten", now["stale"] == [])

page = memory / "pages" / "car.md"
time.sleep(6)
text = page.read_text(encoding="utf-8") if page.exists() else ""
print("---- pages\\car.md, without the picture lines ----")
print("\n".join(line for line in text.splitlines() if "![" not in line and line.strip()))
print("----")
check("the car's page holds both answers with their questions",
      f"he asked: {FIRST} Tester answered: It is my old car." in text and "It is blue. My father bought it in 1998." in text)
check("and his newest thought, with when it was written",
      t_car2 and f"## What he thinks\n\n{t_car2['text']}\n\n*Written " in text and "before the last thing" not in text)

# -- his library, the view into his mind, and the switch on talking --------------------
car_read, cat_read = car_now.get("read") or {}, (concept("cat") or {}).get("read") or {}
check(f"he read about both names in his library: {car_read.get('title')!r}, {cat_read.get('title')!r}",
      car_read.get("title") == "Automobile" and cat_read.get("title") == "Cat" and car_read.get("text") and cat_read.get("text"))
check("and nothing about the names only the guide model gave", not any(c.get("read") for c in now["concepts"] if c.get("guide_only")))
view = call("GET", "/mind")[1]
kinds = {(line["kind"], line.get("what") or line.get("why") or "") for line in view["lines"]}
check("the view into his mind has what he was handed, what the model wrote, what he kept and what he read",
      {("handed", "thought"), ("wrote", "thought"), ("kept", "thought"), ("handed", "question"), ("wrote", "question"),
       ("kept", "question"), ("read", "")} <= kinds)
handed = [line["notes"] for line in view["lines"] if line["kind"] == "handed"]
check("nothing he read is in anything the language model was handed",
      handed and car_read.get("text") and not any(car_read["text"][:30] in notes or cat_read["text"][:30] in notes for notes in handed))
status, _ = call("POST", "/say", {"text": "hello", "by": "Tester"})
check("talking is switched off: what is typed to him is refused and kept nowhere",
      status == 403 and view.get("talk") is False and not (memory / "talk.jsonl").exists())
check("the view cannot be read from another site", call("GET", "/mind")[0] == 200 and other_site("/mind") == 403)

call("POST", "/forget")
gone = wait("him to forget", lambda: not mem()["concepts"] and not call("GET", "/mind")[1]["lines"], 15)
check("forget everything clears names, questions and the view into his mind", gone)

stop.set()
proc.wait(timeout=seconds + 60)
log.close()
lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
check("no outgoing connection was tried", not any(line.startswith("BLOCKED") for line in lines) and any(line.startswith("END OF RUN") for line in lines))
check("nothing went wrong in his own output", not any(word in line for line in lines for word in ("Traceback", "could not", "Error")))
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
    check("speed and room: all three models were loaded at some point", False)
print("---- what the language model wrote ----")
for line in lines:
    if line.startswith("mind:"):
        print(line)
print("---- his own output, without the guide and mind lines ----")
for line in lines:
    if not line.startswith(("mind:", "guide:")):
        print(line)
print(f"\n{sum(checks)} of {len(checks)} checks passed")
