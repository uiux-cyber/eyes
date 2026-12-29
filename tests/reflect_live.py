"""The real thing, looked at once: the whole program runs on the stock pictures with an empty memory, and his reflections go
to ollama.com with the user's own key, at his own pace. This is a look and not a test: the lines are read afterwards.

Usage: reflect_live.py <build folder> <empty scratch memory folder> <file for the results> [rehearsal]

With the word "rehearsal" at the end everything runs against a stand-in on this laptop, with a made-up key and short
rests: nothing leaves the laptop and nothing is spent. That is for trying this script itself.

Only the made-up notes below can go out: what his page says would go is compared with them before the switch is touched.
At most 8 requests for a line are let through, about 5 cents. Every address but ollama.com is blocked. Two names are from
the test pages of round two, told with the same words, so what leaves has to be the tested text letter for letter. The
other four have shapes that no round has tested. The marks were written in reflection/design.md before this was run.
"""
import http.client
import importlib.util
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

here = Path(__file__).resolve().parent
MOST = 8                                                  # requests for a line that are let through, those that fail included
FIRST = 'What should I know about "{}"?'                  # his set question about a name he knows nothing of
LONG = ("my brothers scooter, he left it with me when he moved to lahore. i dont ride it much, the brakes are weak and the battery "
        "is old so it takes a few kicks to start. he says sell it but i want to keep it till he is back for good")
# what is typed, in this order: ("", a note), ("set", the answer to his set question) or ("any", the answer to one he makes up)
PAGES = {
    "monopoly": ("tested: a note and an answer", [("", "games shelf in the corner, monopoly is at the bottom"),
                                                  ("set", "its a board game, the dice are lost")]),
    "bucket": ("new: an answer alone", [("set", "its for the leak under the ac, empty it in the evening")]),
    "bicycle": ("new: two answers", [("set", "its my sons, too small for him now"), ("any", "no idea, ask him")]),
    "walking stick": ("tested: one note", [("", "my dads stick, he forgot it here on sunday")]),
    "refrigerator": ("new: two notes", [("", "in the kitchen, write your name on your food"), ("", "freezer part doesnt close properly")]),
    "scooter": ("new: a long note, cut at 200 letters", [("", LONG)]),
}


def inside(program: Path, record: Path, stand_in: int):
    """Runs the program itself, lets nothing out but to ollama.com (in a rehearsal nothing at all), and writes down what goes
    and what comes back."""
    sys.path.insert(0, str(here))
    import ollama_standin
    ollama_standin.only_this_laptop(also="" if stand_in else "ollama.com")
    sys.path[:1] = [str(program.parent)]
    spec = importlib.util.spec_from_file_location("eyes", program)
    eyes = importlib.util.module_from_spec(spec)
    sys.modules["eyes"] = eyes
    spec.loader.exec_module(eyes)
    import ollama_key
    for module in (eyes.reflect, ollama_key):
        if Path(module.__file__).resolve().parent != program.parent:
            raise SystemExit(f"{module.__name__} does not come from the folder of the program")
    if stand_in:
        ollama_standin.in_place(ollama_key, stand_in)
        eyes.reflect.REST, eyes.reflect.SETTLE = 6.0, 6.0
    real, gone = ollama_key.send, []

    def send(key, method, path, body=None, wait=30, most=None):
        if method == "POST":
            if path != "/api/chat" or len(gone) >= MOST:
                raise OSError("no more requests in this look")
            gone.append(1)
        row, started = {"t": round(time.time(), 1), "how": method, "where": path, "with_key": key is not None}, time.time()
        if method == "POST":
            row["body"] = body
        try:
            status, raw = real(key, method, path, body, wait=wait, most=most)
            row["status"] = status
            if method == "POST":
                try:
                    came = [json.loads(line) for line in raw.strip().splitlines()] if status == 200 else [{}]
                except ValueError:                        # his own reading of it says what is wrong with it
                    came = [{}]
                row["came"] = "".join((part.get("message") or {}).get("content") or "" for part in came)
                row["ended"] = {name: came[-1].get(name) for name in ("model", "done", "done_reason", "prompt_eval_count",
                                                                      "prompt_eval_cached_count", "eval_count")}
            return status, raw
        except Exception as error:
            row["trouble"] = type(error).__name__         # only its kind: its text could hold the request
            raise
        finally:
            row["seconds"] = round(time.time() - started, 1)
            with open(record, "a", encoding="utf-8") as f:
                f.write(json.dumps(row) + "\n")

    ollama_key.send = send
    eyes.MIND_REST_SECONDS = 4.0                          # his own questions come faster here; his reflections keep their pace
    print(f"{'a rehearsal, nothing is open' if stand_in else 'only ollama.com is open'}; at most {MOST} requests", flush=True)
    eyes.main()
    print("END OF RUN", flush=True)


def outside(build: Path, memory: Path, results: Path, rehearsal: bool) -> int:
    if memory.exists() and any(memory.iterdir()):
        raise SystemExit("the scratch memory has to be empty")
    if memory.resolve() == (here.parent / "memory").resolve():
        raise SystemExit("not with his own memory")
    sys.path[:0] = [str(build), str(here)]
    import eyes
    import reflect_kimi2 as rounds                        # the tested pages and the tested request; importing it sends nothing
    stand_in = 0
    if rehearsal:
        import ollama_standin
        stand_in = ollama_standin.StandIn(slow=lambda: 2.0).port
    record, log_path, port = memory.parent / "live-requests.jsonl", memory.parent / "live.log", 8767
    record.unlink(missing_ok=True)
    env = dict(os.environ, HF_HOME=str(here.parent / "models"), HF_HUB_OFFLINE="1")
    log = open(log_path, "w", encoding="utf-8")
    proc = subprocess.Popen([sys.executable, "-I", "-B", "-X", "utf8", str(Path(__file__).resolve()), "inside", str(build / "eyes.py"), str(record), str(stand_in),
                             "--pictures", str(here.parent / "test-pictures"), "--memory", str(memory), "--port", str(port), "--seconds", "2400",
                             "--mind-log", "--guide-log", "--library", str(here.parent / "library")], stdout=log, stderr=subprocess.STDOUT, env=env)
    started, checks = time.time(), []

    def say(text):
        print(f"[{time.time() - started:5.0f}s] {text}", flush=True)

    def check(label, ok, found=""):
        checks.append(bool(ok))
        say(("PASS  " if ok else "FAIL  ") + label + ("" if ok or found == "" else f"   [{found}]"))
        return ok

    def call(method, path, body=None):
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        try:
            conn.request(method, path, body=json.dumps(body).encode() if body is not None else None,
                         headers={"Origin": f"http://127.0.0.1:{port}"} if method == "POST" else {})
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
        return next((c for c in mem()["concepts"] if c["name"] == name), None)

    def wait(what, test, timeout):
        until = time.time() + timeout
        while time.time() < until and proc.poll() is None:
            try:
                found = test()
            except (OSError, KeyError, TypeError):
                found = None
            if found:
                return found
            time.sleep(0.5)
        say(f"timed out waiting for {what}")
        return None

    def requests():
        rows = []
        for line in record.read_text(encoding="utf-8").splitlines() if record.exists() else []:
            try:
                rows.append(json.loads(line))
            except ValueError:                            # he is writing it at this moment
                break
        return rows

    def done(why: str) -> int:
        proc.terminate()                                  # it is this script's own program, on a scratch memory
        proc.wait(timeout=30)
        log.close()
        print(why, flush=True)
        return 1

    try:
        if wait("the viewer page", lambda: call("GET", "/memory")[0] == 200, 60) is None:
            return done("his eyes did not open")

        def free():
            """Things the guide model took for something else than a person or an animal: their names are looked up."""
            now, taken = mem(), {thing for c in mem()["concepts"] if not c.get("guide_only") for thing in c["things"]}
            found = []
            for thing in now["things"]:
                guess = eyes.fold((thing.get("guess") or {}).get("name") or "")
                if guess and thing["id"] not in taken and guess not in eyes.SOMEONE_WORDS and not set(guess.split()) & (eyes.ANIMAL_WORDS | eyes.SOMEONE_WORDS):
                    found.append((thing["id"], guess))
            return found

        things = wait("six things to give names to", lambda: len(free()) >= len(PAGES) and free(), 240)
        if not things:
            return done(f"not enough things in the pictures: {free()}")
        say(f"things to name: {things[:len(PAGES)]}")

        def tell(thing, name, note):
            status, said = call("POST", "/tell", {"thing": thing, "name": name, "note": note, "by": "Tester"})
            if status != 200 or not said.get("ok"):
                raise SystemExit(f"he did not take in {name!r}")

        def asked(name, kind):
            """The question of his that waits for an answer: the set one, or one he made up."""
            for question in (concept(name) or {}).get("questions", []):
                if question["state"] == "open" and (question["q"] == FIRST.format(name)) == (kind == "set"):
                    return question["q"]
            return None

        place = dict(zip(PAGES, (thing for thing, _ in things)))
        for name, (_, steps) in PAGES.items():            # names alone first, so that his set questions come
            if any(kind == "set" for kind, _ in steps):
                tell(place[name], name, "")
        for name, (shape, steps) in PAGES.items():
            if not any(kind == "set" for kind, _ in steps):
                tell(place[name], name, steps[0][1])
                steps = steps[1:]
            elif not wait(f"his set question about the {name}", lambda: asked(name, "set"), 200):
                return done("his set question did not come; nothing was sent")
            for kind, words in steps:
                if kind == "":
                    tell(place[name], "", words)
                else:
                    if not wait(f"his question about the {name}", lambda: asked(name, kind), 200):
                        return done("a question did not come; nothing was sent")
                    status, said = call("POST", "/answer", {"concept": concept(name)["id"], "text": words, "by": "Tester"})
                    if not said.get("ok"):
                        return done("an answer was not taken in; nothing was sent")
            say(f"told him about the {name} ({shape})")
        if not wait("him to read about all six", lambda: all((concept(name).get("read") or {}).get("text") for name in PAGES), 200):
            return done("he did not read about all of them; nothing was sent")

        page = call("GET", "/reflect")[1]
        shown = {row["name"]: row for row in page["names"]}
        tested = {name: rounds.one.body(rounds.VERSIONS[4], rounds.pages("test")[name]["notes"], 0) for name in ("monopoly", "walking stick")}
        fine = check("only the six made-up names would go", set(shown) == set(PAGES) and all(row["state"] == "waits" for row in shown.values()), list(shown))
        fine = check("the two tested ones word for word as tested", all(shown[name]["text"] == body["messages"][-1]["content"] for name, body in tested.items())) and fine
        for name, (_, steps) in PAGES.items():
            for _, words in steps:
                said = eyes.Mind._quote(eyes.about_guide(words))
                fine = check(f"{name}: what was typed is in the notes", f'My guide said: "{said}"' in shown[name]["text"], shown[name]["text"][:500]) and fine
        fine = check("nothing has gone out so far, and there is no list", not requests() and not (memory / "sent.jsonl").exists() and page["on"] is False) and fine
        if not fine:
            return done("not switched on; nothing was sent")

        check("switched on", call("POST", "/reflect", {"on": True})[1].get("ok") is True)
        lines = lambda: [row for row in requests() if row["how"] == "POST"]
        settled = lambda: all(row["state"] in ("written", "unusable") for row in call("GET", "/reflect")[1]["names"])
        wait("all six", settled, 720)
        states = {row["name"]: row["state"] for row in call("GET", "/reflect")[1]["names"]}
        why = {line["name"]: line.get("why") for line in call("GET", "/mind")[1]["lines"]
               if line["kind"] == "wrote" and line.get("what") == "reflection" and not line["kept"]}
        went = lines()
        say(f"{len(went)} requests went out; the page says: " + ", ".join(f"{name}: {state}" for name, state in states.items()))
        listed = [json.loads(line) for line in (memory / "sent.jsonl").read_text(encoding="utf-8").splitlines()]
        rows, dollars = [], 0.0
        for row, line in zip(went, listed):
            ended = row.get("ended") or {}
            reused = ended.get("prompt_eval_cached_count") or 0
            cost = (((ended.get("prompt_eval_count") or 0) - reused) * 2.00 + reused * 0.20 + (ended.get("eval_count") or 0) * 10.00) / 1e6
            dollars += cost
            rows.append({"name": line["name"], "shape": PAGES[line["name"]][0], "went": line["text"], "came": row.get("came"),
                         "kept": bool(row.get("came")) and states.get(line["name"]) == "written", "seconds": row["seconds"],
                         "status": row.get("status"), "trouble": row.get("trouble"), "tokens": ended, "dollars": round(cost, 6)})
        results.write_text(json.dumps({"when": time.strftime("%Y-%m-%d %H:%M"), "requests": len(went), "dollars": round(dollars, 4),
                                       "lines": rows}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        for row in rows:
            print(f"\n{row['name']} ({row['shape']}), {row['seconds']} s, {row['dollars']:.4f} dollars\n  "
                  f"{row['went'].split(chr(10) + chr(10) + 'Write exactly')[0]}\n  -> {row['came']}")
        print(f"\n{len(went)} requests, {dollars:.4f} dollars by the tokens; results in {results}\n", flush=True)

        check("switched off", call("POST", "/reflect", {"on": False})[1].get("ok") is True)
        count = len(requests())
        tell(place["bucket"], "", "it has a blue handle")
        say("told him something new about the bucket, and waiting to see that nothing goes")
        time.sleep(20 if rehearsal else 135)              # longer than his minute after being told and his minute between two together
        check("off: nothing goes, though a name is waiting", len(requests()) == count and
              next(row for row in call("GET", "/reflect")[1]["names"] if row["name"] == "bucket")["state"] == "waits")
        listed = [json.loads(line) for line in (memory / "sent.jsonl").read_text(encoding="utf-8").splitlines()]
        check("the list holds exactly what was sent", [line["text"] for line in listed] == [row["body"]["messages"][-1]["content"] for row in went]
              and 0 < len(went) <= MOST)
        check("the two tested requests were the tested ones, letter for letter", all(any(row.get("body") == body for row in went) for body in tested.values()))
        check("the models were asked for without the key", all(row["with_key"] == (row["how"] == "POST") for row in requests()))
        took = [row["seconds"] for row in went]
        check(f"every answer within 120 seconds, the middle one within 60: {sorted(took)}", took and max(took) <= 120 and statistics.median(took) <= 60)
        check("every answer in the asked form", set(states) == set(PAGES) and set(states.values()) == {"written"} and not why, {**states, **why})
    finally:
        if proc.poll() is None:
            proc.terminate()                              # it is this script's own program, on a scratch memory
            proc.wait(timeout=30)
        if not log.closed:
            log.close()
    out = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
    check("nothing else was tried, and nothing went wrong in his own output",
          not any(line.startswith("BLOCKED") for line in out) and not any(word in line for line in out for word in ("Traceback", "could not", "went wrong")))
    print(f"{sum(checks)} of {len(checks)} checks passed")
    return 0 if all(checks) else 1


if __name__ == "__main__":
    if sys.argv[1] == "inside":
        program, record, stand_in = Path(sys.argv[2]).resolve(), Path(sys.argv[3]), int(sys.argv[4])
        sys.argv = [str(program)] + sys.argv[5:]
        inside(program, record, stand_in)
    else:
        if sys.argv[4:] not in ([], ["rehearsal"]):
            raise SystemExit(__doc__)
        sys.exit(outside(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), bool(sys.argv[4:])))
