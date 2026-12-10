"""Runs the scratch build on the one picture with a person in it, network blocked, and reads only text:
what the guide model guessed, what notes the language model was handed, what it thought and what it asked.
The picture itself, its thumbnails and the stream's frames are never read.
Usage: mind_people.py <build folder> <scratch memory folder> <log file>"""
import http.client
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

build, memory, log_path = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
here = Path(__file__).resolve().parent
port = 8767
env = dict(os.environ, HF_HOME=r"D:\Client\Eyes\models", HF_HUB_OFFLINE="1")
log = open(log_path, "w", encoding="utf-8")
proc = subprocess.Popen([sys.executable, "-I", "-B", "-X", "utf8", str(here / "mind_run.py"), str(build / "eyes.py"), "4",
                         "--pictures", r"D:\Client\Eyes\test-pictures\people", "--memory", str(memory), "--port", str(port),
                         "--seconds", "150", "--mind-log", "--guide-log", "--library", r"D:\Client\Eyes\library"],
                        stdout=log, stderr=subprocess.STDOUT, env=env)
started = time.time()
PEOPLE = {"man", "men", "woman", "women", "boy", "boys", "girl", "girls", "person", "persons", "people", "child", "children",
          "kid", "kids", "baby", "he", "she", "his", "her", "skier", "guy", "lady"}


def call(method, path, body=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    headers = {}
    data = json.dumps(body).encode() if body is not None else None
    if data is not None:
        headers = {"Content-Type": "application/json", "Origin": f"http://127.0.0.1:{port}"}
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


def wait(what, test, timeout):
    until = time.time() + timeout
    while time.time() < until and proc.poll() is None:
        try:
            found = test()
        except (OSError, KeyError, TypeError, ValueError):
            found = None
        if found:
            return found
        time.sleep(0.5)
    print(f"[{time.time() - started:4.0f}s] timed out waiting for {what}", flush=True)
    return None


if wait("the viewer page", lambda: call("GET", "/memory")[0] == 200, 60) is None:
    raise SystemExit("his eyes did not open")
guessed = wait("the guide model to guess at something", lambda: [t for t in mem()["things"] if t.get("guess")], 100)
time.sleep(6)
things = mem()["things"]
print(f"[{time.time() - started:4.0f}s] things he has: {len(things)}")
for thing in things:
    guess = thing.get("guess") or {}
    print(f"  thing #{thing['id']}: guess name {guess.get('name')!r}, described as {guess.get('line')!r}")
chosen = next((t for t in things if (t.get("guess") or {}).get("name", "").casefold() == "person"), None)
chosen = chosen or next((t for t in things if t.get("guess")), None) or (things[0] if things else None)
if chosen is None:
    proc.wait(timeout=200)
    raise SystemExit("he kept nothing from this picture, so there was nothing to name")
print(f"naming thing #{chosen['id']} after a person, with two things told about him")
status, said = call("POST", "/tell", {"thing": chosen["id"], "name": "Omar", "by": "Tester",
                                      "note": "He is my brother. He skis every winter."})
print(f"  told: {status} {said}")


def omar():
    concept = next((c for c in mem()["concepts"] if c["name"] == "Omar"), None)
    return concept and [q for q in concept.get("questions", [])]


def omar_thought():
    concept = next((c for c in mem()["concepts"] if c["name"] == "Omar"), None)
    return concept and concept.get("thought")


thought = wait("a thought about Omar", omar_thought, 60)
print(f"[{time.time() - started:4.0f}s] his thought: {thought and thought['text']!r}")
asked = wait("a question about Omar", omar, 60)
print(f"[{time.time() - started:4.0f}s] his question: {asked and asked[0]['q']!r}")
read = wait("his library to be asked about Omar",
            lambda: next((c for c in mem()["concepts"] if c["name"] == "Omar"), {}).get("read"), 30)
print(f"[{time.time() - started:4.0f}s] what his library gave him under the name: {read!r}")
say_status, _ = call("POST", "/say", {"text": "who is Omar", "by": "Tester"})
proc.wait(timeout=220)
log.close()
lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
print("---- what the language model was handed and what it wrote ----")
for line in lines:
    if line.startswith("mind:"):
        print(line)
notes = [line for line in lines if line.startswith("mind: notes about")]
described = [part for line in notes for part in re.findall(r"It described what it saw as: (.*?)\\n", line)]
leaked = [part for part in described if PEOPLE & set(re.findall(r"[a-z]+", part.lower()))]
print("---- checks ----")
print(("PASS" if notes else "FAIL") + f"  the language model was called ({len(notes)} time(s))")
print(("PASS" if thought else "FAIL") + "  he wrote a thought about the person-named thing (read it above: is it right?)")
print(("PASS" if asked else "FAIL") + "  he asked a question about the person-named thing")
print(("PASS" if not leaked else "FAIL") + f"  no description of a person reached it (descriptions passed on: {described})")
print(("PASS" if read and read.get("none") == "name" and "text" not in read else "FAIL")
      + "  a name for someone is not looked up in his library, so nothing about another person of that name is kept")
print(("PASS" if say_status == 403 and not any(line.startswith("mind: heard") for line in lines) else "FAIL")
      + "  talking is switched off: a question about the person is refused and reaches no model")
print(("PASS" if not any(line.startswith("BLOCKED") for line in lines) else "FAIL") + "  no outgoing connection was tried")
print(("PASS" if not any(w in line for line in lines for w in ("Traceback", "could not", "Error")) else "FAIL")
      + "  nothing went wrong in his own output")
print("---- his own output ----")
for line in lines:
    if not line.startswith(("mind:", "guide:")):
        print(line)
