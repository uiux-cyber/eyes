"""Runs a build on the stock pictures with his library open and the network blocked, plays the guide, and checks
what he reads, what he asks when his library holds nothing, and that nothing typed to him is taken in while talking
is switched off. Reads only text and numbers from the viewer's addresses.
Usage: library_drive.py <build folder> <scratch memory folder> <log file> [library folder]
"""
import http.client
import json
import os
import subprocess
import sys
import time
from pathlib import Path

build, memory, log_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
library = sys.argv[4] if len(sys.argv) > 4 else r"D:\Client\Eyes\library"
here = Path(__file__).resolve().parent
port = 8767
origin = f"http://127.0.0.1:{port}"
env = dict(os.environ, HF_HOME=r"D:\Client\Eyes\models", HF_HUB_OFFLINE="1")
log = open(log_path, "w", encoding="utf-8")
proc = subprocess.Popen([sys.executable, "-I", "-B", "-X", "utf8", str(here / "mind_run.py"), str(build / "eyes.py"), "4",
                         "--pictures", r"D:\Client\Eyes\test-pictures", "--memory", str(memory), "--port", str(port),
                         "--seconds", "400", "--mind-log", "--library", library], stdout=log, stderr=subprocess.STDOUT, env=env)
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
        time.sleep(0.5)
    print(f"[{time.time() - started:5.0f}s] timed out waiting for {what}", flush=True)
    return None


def mem():
    return call("GET", "/memory")[1]


def concept(name):
    return next((c for c in mem()["concepts"] if c["name"].casefold() == name), None)


def mind(after=0):
    return call("GET", f"/mind?after={after}")[1]


def read_of(name):
    return (concept(name) or {}).get("read")


def waiting_question(name):
    return next((q for q in (concept(name) or {}).get("questions", []) if q["state"] == "open"), None)


if wait("the viewer page", lambda: call("GET", "/memory")[0] == 200, 60) is None:
    raise SystemExit("his eyes did not open")
car = wait('the guide model to name a "car"', lambda: concept("car"), 150)
cat = wait('the guide model to name a "cat"', lambda: concept("cat"), 90)
opened = wait("his library to open", lambda: mind().get("library") == "ready", 30)
check("the guide model named a car and a cat, and his library is open", car and cat and opened)
time.sleep(8)
check("he reads nothing about names only the guide model has given", not any(c.get("read") for c in mem()["concepts"]))

call("POST", "/tell", {"thing": car["things"][0], "name": "car", "by": "Tester",
                       "note": "It is my old car. I drive it to the office every day."})
read = wait("him to read about the car", lambda: read_of("car"), 30)
print(f"    what he kept: {read}")
check("a person agrees it is a car, and he reads about the word in his library",
      read and read.get("title") == "Automobile" and read.get("wiki") == "simple" and read["text"].startswith("A car"))
met = wait("him to look up a word he met there", lambda: (read_of("car") or {}).get("met"), 40)
check(f"then he looks up a word he met on that page: {met and met[0]['name']!r} -> {met and met[0]['text']!r}",
      met and met[0]["text"] and met[0]["name"] in read["links"])
thought = wait("his thought about the car", lambda: (concept("car") or {}).get("thought"), 60)
check(f"he still writes his thought from what he was told: {thought and thought['text']!r}", thought)
time.sleep(14)
now = mem()
events = [json.loads(line) for line in (memory / "diary.jsonl").read_text(encoding="utf-8").splitlines()]
check("reading changed nothing his thought rests on: one thought, and it is not marked as older",
      sum(1 for e in events if e["event"] == "thought") == 1 and now["stale"] == [])
check("his diary has what he read", any(e["event"] == "read" and e["name"] == "car" for e in events))
read_now = read_of("car")
check(f"he stops at {len(read_now.get('met', []))} words met (at most 2)", 1 <= len(read_now.get("met", [])) <= 2)

LIVING = {"person", "human", "people", "animal", "pet", "cat", "dog", "bird", "kitten", "puppy"}


def plain(thing):
    """Not something the guide model takes for a person or an animal: a name given to it is looked up as a word."""
    return not LIVING & set(((thing.get("guess") or {}).get("name") or "").lower().split())


# things the guide model has had its look at come first: a name for one of the others waits for that look
spare = sorted((t for t in now["things"] if t.get("concept") is None and t.get("lasting") and plain(t)),
               key=lambda t: (not t.get("guess"), -t["times_seen"]))
check("there are two more things to name", len(spare) >= 2)
call("POST", "/tell", {"thing": spare[0]["id"], "name": "zorblat", "note": "", "by": "Tester"})
gone = wait("him to find nothing about zorblat", lambda: read_of("zorblat"), 120)
check("a made-up name: his library holds nothing, and he keeps that", gone and gone.get("none") == "none")
asked = wait("his question about zorblat", lambda: waiting_question("zorblat"), 120)
check(f"so his first question says so: {asked and asked['q']!r}", asked and asked["q"] == 'My library has nothing about "zorblat". What is it?')
call("POST", "/answer", {"concept": concept("zorblat")["id"], "text": "", "by": "Tester"})

call("POST", "/tell", {"thing": spare[1]["id"], "name": "keyboard", "note": "", "by": "Tester"})
many = wait("him to look up keyboard", lambda: read_of("keyboard"), 120)
check("a word with many meanings: he reads none of them", many and many.get("none") == "many")
asked = wait("his question about keyboard", lambda: waiting_question("keyboard"), 120)
check(f"and asks his usual first question: {asked and asked['q']!r}", asked and asked["q"] == 'What should I know about "keyboard"?')

view = mind()
kinds = [(line["kind"], line.get("what") or line.get("why") or "") for line in view["lines"]]
check("the view into his mind shows what he was handed, what the model wrote and what he kept",
      {("handed", "thought"), ("wrote", "thought"), ("kept", "thought"), ("kept", "question")} <= set(kinds))
check("and what he read, and where his library had nothing or too much",
      any(k == "read" for k, _ in kinds) and ("sought", "none") in kinds and ("sought", "many") in kinds)
handed = next(line for line in view["lines"] if line["kind"] == "handed" and line["what"] == "thought")
check("nothing he read is in what the language model was handed for his thought",
      read["text"][:30] not in handed["notes"] and "library" not in handed["notes"].lower())

check("the page says talking is switched off", view.get("talk") is False)
status, _ = call("POST", "/say", {"text": "hello", "by": "Tester"})
time.sleep(3)
after = mind()
check("something typed to him is refused", status == 403)
check("and leaves no trace: no line in his mind, no talk kept, nothing for the language model",
      not any(line["kind"] in ("heard", "said") or line.get("what") == "reply" for line in after["lines"])
      and not (memory / "talk.jsonl").exists() and after["unanswered"] == 0)

time.sleep(6)
page = memory / "pages" / "car.md"
text = page.read_text(encoding="utf-8") if page.exists() else ""
check("the car's page has what he read, apart from what he was told",
      "## What he read about the word\n\nA car" in text and 'Simple English Wikipedia, page "Automobile"' in text)

status, said = call("POST", "/unread", {"concept": concept("car")["id"]})
time.sleep(2)
after = mind()
text = page.read_text(encoding="utf-8") if page.exists() else ""
check('"This is not about it": he lets the page he read go, shows that he was told so, and it is off the car\'s page',
      status == 200 and said == {"ok": True} and (read_of("car") or {}).get("none") == "wrong"
      and any((line["kind"], line.get("why")) == ("sought", "wrong") for line in after["lines"])
      and "What he read" not in text and "It is my old car." in text)
time.sleep(10)
check("and he does not look the car up again", (read_of("car") or {}).get("none") == "wrong")

cat_thing = (concept("cat") or {"things": [None]})["things"][0]
call("POST", "/tell", {"thing": cat_thing, "name": "Mimi", "note": "", "by": "Tester"})
own = wait("him to decide about the name Mimi", lambda: read_of("mimi"), 30)
check("the cat's own name is not looked up: the guide model sees an animal there", own and own.get("none") == "pet"
      and any((line["kind"], line.get("why")) == ("sought", "pet") for line in mind()["lines"]))

born = mind().get("born")
call("POST", "/forget")
cleared = wait("him to forget", lambda: not mem()["concepts"] and not mind()["lines"], 15)
check("forget everything clears the view into his mind as well", cleared)
check("and tells an open page to clear what it still shows", born is not None and mind().get("born") != born)
try:
    proc.wait(timeout=2)
except subprocess.TimeoutExpired:
    proc.terminate()
    proc.wait(timeout=20)
log.close()
lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
check("no outgoing connection was tried", not any(line.startswith("BLOCKED") for line in lines))
check("nothing went wrong in his own output", not any(word in line for line in lines for word in ("Traceback", "could not", "Error")))
print(f"{sum(checks)} of {len(checks)} passed")
