"""Checks of his reflections: what may go out, when, word for word, and what he does with what comes back.

Usage: reflect_test.py <folder with eyes.py and reflect.py> <empty scratch folder>

Nothing is sent anywhere. A stand-in on this laptop plays Ollama (ollama_standin.py), every other connection is blocked and
the key is a made-up one: the real key is never read. No models and no graphics card. All notes are made up, or are the
pages of the measured rounds (reflect_kimi2.py).
"""
import contextlib
import ctypes
import http.client
import io
import json
import queue
import shutil
import socket
import ssl
import sys
import threading
import time
from ctypes import wintypes
from datetime import datetime, timedelta
from pathlib import Path

build, scratch = sys.argv[1], Path(sys.argv[2])
sys.path[:0] = [build, str(Path(__file__).resolve().parent)]
import eyes  # noqa: E402
import ollama_key  # noqa: E402
import reflect  # noqa: E402
import torch  # noqa: E402
import ollama_standin as standin  # noqa: E402
import reflect_kimi2 as rounds  # noqa: E402  the measured wording, pages and answers; importing it sends nothing

if any(scratch.iterdir()) if scratch.exists() else False:
    raise SystemExit("the scratch folder has to be empty")
for module in (eyes, reflect, ollama_key):
    if Path(module.__file__).resolve().parent != Path(build).resolve():
        raise SystemExit(f"{module.__name__} does not come from the build folder")


class Both(io.StringIO):
    """Everything that is printed is also kept, to look for the key in it at the end."""
    def write(self, text):
        out.write(text)
        return super().write(text)

    def flush(self):
        out.flush()


out, said = sys.stdout, Both()
sys.stdout = sys.stderr = said
blocked = standin.only_this_laptop()
ollama = standin.StandIn()
wanted = standin.in_place(ollama_key, ollama.port)      # grows each time he wants the key
real_connect = ollama_key._connect
torch.manual_seed(20261229)
checks = []
GUIDE = "Zelda Guidename"                               # who tells him things here: this must be in no request
noon = datetime.combine(datetime.now().date(), datetime.min.time()).timestamp() + 12 * 3600
midnight = datetime.combine(datetime.now().date() + timedelta(days=1), datetime.min.time()).timestamp()


def check(label, ok, found=""):
    checks.append(bool(ok))
    print(("PASS  " if ok else "FAIL  ") + label + ("" if ok or found == "" else f"   [{found}]"), flush=True)


kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.CreateFileW.restype = wintypes.HANDLE
kernel.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD,
                               wintypes.DWORD, wintypes.HANDLE]
kernel.CloseHandle.argtypes = [wintypes.HANDLE]


@contextlib.contextmanager
def held(path):
    """Another program has the file open, and nobody else may touch it."""
    handle = kernel.CreateFileW(str(path), 0x80000000, 0, None, 3, 0x80, None)
    if handle in (None, wintypes.HANDLE(-1).value):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        yield
    finally:
        kernel.CloseHandle(handle)


class Him:
    """His memory, the view into his mind and his reflections, without eyes or models."""

    def __init__(self, folder: str):
        self.folder, self.results, self.epoch = scratch / folder, queue.Queue(), 1
        self.m = eyes.Memory(torch.device("cpu"), self.folder, 384)
        self.mind, self.r = eyes.Mind(None, queue.Queue()), reflect.Reflector(self.results)

    def again(self) -> "Him":
        """He is closed and started again."""
        self.m.save()
        return Him(self.folder.name)

    def thing(self, now=noon - 9000) -> int:
        return self.m.learn(torch.nn.functional.normalize(torch.randn(6, 384), dim=1), now)[0]

    def of(self, name: str) -> dict:
        return next(c for c in self.m.concepts.values() if eyes.fold(c["name"]) == eyes.fold(name))

    def named(self, name: str, note: str = "", now=noon - 900, **more) -> dict:
        self.m.tell(self.thing(), name, note, GUIDE, now, **more)
        return self.of(name)

    def reads(self, name: str, text="A thing that people use.", title=None, now=noon - 600) -> dict:
        concept = self.of(name)
        self.m.read(concept["id"], name, {"title": title or name.capitalize(), "wiki": "simple", "text": text, "links": []}, "", now)
        return concept

    def ready(self, name: str, note="It is mine.", now=noon - 900, **more) -> dict:
        """A name he may reflect on: named by a person, told about, and read about."""
        self.named(name, note, now, **more)
        return self.reads(name, now=now + 1)

    def wish(self, now=noon, **wish) -> bool:
        return self.r.told(eyes.Switching(**wish), self.m, now, self.mind)

    def look(self, now=noon):
        self.r.wonder(self.m, now, self.epoch, self.mind)

    def take(self, now=noon) -> reflect.Reflected:
        done = self.results.get(timeout=10)
        self.r.took(done, self.m, self.epoch, now, self.mind)
        return done

    def go(self, now=noon) -> list[reflect.Reflected]:
        """Looks on until nothing more is on its way at this moment, and gives back what came of his errands."""
        came = []
        self.look(now)
        while self.r.busy:
            came.append(self.take(now))
            self.look(now)
        return came

    def until_sent(self, now=noon):
        """Looks on until a request for a line is on its way."""
        self.look(now)
        while self.r.busy and not self.r.doing:
            self.take(now)
            self.look(now)

    def lines(self) -> list[dict]:
        file = self.folder / "sent.jsonl"
        return [json.loads(line) for line in file.read_text(encoding="utf-8").splitlines()] if file.exists() else []

    def marks(self, kind: str) -> list[dict]:
        return [line for line in self.mind.trace if line["kind"] == kind]

    def page(self, name: str) -> str:
        self.m.save()
        return (self.folder / "pages" / f"{name}.md").read_text(encoding="utf-8")


def fresh():
    ollama.asked.clear(), ollama.plan.clear(), ollama.models.clear(), wanted.clear()


def words(came: dict) -> str:
    return json.loads(came["body"])["messages"][-1]["content"]


# ---------------------------------------------------------------------------
print("\nWord for word what was measured")
one, four = rounds.one, rounds.VERSIONS[4]
sample = reflect.request("x", "y")
mine = {"system": reflect.SYSTEM, "ask": reflect.ASK, "examples": [tuple(example) for example in reflect.EXAMPLES],
        "think": sample["think"], "limit": sample["options"]["num_predict"]}
check("the wording is version 4, by its fingerprint", one.mark(mine) == one.mark(four) == "2b18d792110fc937", one.mark(mine))
check("the model and its fingerprint are the measured ones", reflect.MODEL == rounds.MODEL == standin.MODEL
      and reflect.DIGEST == one.r.MODELS[rounds.MODEL]["digest"] and standin.DIGEST.startswith(reflect.DIGEST))
pages = {**rounds.pages("practice"), **rounds.pages("test")}
him, same_notes, same_sent, first_off = Him("letters"), 0, 0, ""
for number, page in enumerate(pages.values()):
    name, thing, t = page["notes"].split('"', 2)[1], him.thing(), noon - 90000 + 100 * number
    him.m.tell(thing, name, "", GUIDE, t)
    concept = him.of(name)
    for step, (asked, told) in enumerate(page["told"]):
        if asked:
            him.m.ask(concept["id"], asked, None, t + 2 * step + 1)
            him.m.answer(concept["id"], told, GUIDE, t + 2 * step + 2)
        else:
            him.m.tell(thing, "", told, GUIDE, t + 2 * step + 1)
    him.reads(name, page["text"], page["title"], t + 50)
    notes = (him.m.reflection_page(concept) or ("",))[0]
    reflect.Reflector._ask(reflect.request(eyes.Mind._quote(concept["name"]), notes))
    same_notes += notes == page["notes"]
    same_sent += ollama.asked[-1]["body"] == json.dumps(one.body(four, page["notes"], 0)).encode("utf-8")
    first_off = first_off or ("" if notes == page["notes"] else name)
check(f"told, asked, answered and read through his own memory, all {len(pages)} measured pages give the measured notes",
      same_notes == len(pages) == len(him.m.concepts) == 76, (same_notes, len(him.m.concepts), first_off))
check(f"and all {len(pages)} requests arrive as the measured ones, byte for byte", same_sent == 76, same_sent)
answers = [answer for part in ("practice-v4", "trouble-v4", "test", "repeat") for each in
           json.loads((Path(one.__file__).parent / f"reflect-kimi2-{part}.json").read_text(encoding="utf-8")).values() for answer in each]
kept = [reflect.line_in(answer["text"], answer["stop"]) for answer in answers]
check(f"all {len(answers)} recorded answers would be kept, as they were written", len(answers) == 276 and all(
    why == "" and line == answer["text"].removeprefix("REFLECTION:").strip() for (line, why), answer in zip(kept, answers)))

# ---------------------------------------------------------------------------
print("\nOff as he comes")
fresh()
him = Him("off")
him.ready("car")
for second in range(300):
    him.look(noon + second)
check("off: no thread, no look at the key, no connection, nothing written about it", not him.m.reflects and him.r.thread is None
      and not wanted and not ollama.asked and not (him.folder / "sent.jsonl").exists() and not (him.folder / "reflect.json").exists())
check("the page is told that it is off, and nothing more", him.r.view(him.m, noon) == {"on": False})
check("switched on, he sends", him.wish(on=True) and [done.errand for done in him.go()] == ["model", "line"] and len(ollama.lines()) == 1)
him.named("house", "Do not send this.", home=True)
him.m.save()
(scratch / "copy").mkdir()
for file in ("things.json", "fingerprints.npz", "diary.jsonl"):
    shutil.copy(him.folder / file, scratch / "copy" / file)
other = Him("copy")
other.ready("boat")
fresh()
for second in range(100):
    other.look(noon + second)
check("a copy of his memory made of the three files is off, and sends nothing", not other.m.reflects and other.r.thread is None and not ollama.asked)
check("and still has the marks and the lines", other.of("house").get("home") is True and other.of("car")["reflection"]["text"])
for text in ("", "{}", "[]", "{", '{"on": 1}', '{"on": "true"}', '{"on": null}', '"on"', "\udcff"):
    (scratch / "copy" / "reflect.json").write_bytes(text.encode("utf-8", "surrogateescape"))
    if Him("copy").m.reflects:
        check(f"a switch he cannot read counts as off: {text!r}", False)
check("a switch he cannot read counts as off", True)

# ---------------------------------------------------------------------------
print("\nThe switch")
fresh()
him = Him("switch")
him.ready("car")
check("on: written down at once, and in the diary", him.wish(on=True) and json.loads((him.folder / "reflect.json").read_text()) == {"on": True}
      and him.m.recent[-1]["event"] == "reflections" and him.m.recent[-1]["on"] is True)
check("still on after a new start", him.again().m.reflects)
check("the page is told: on, by whom, where, how many", {**him.r.view(him.m, noon)} == {
    "on": True, "writer": "Kimi K3.1 Pro", "site": "ollama.com", "today": 0, "most": 30, "doing": None, "waiting": 1,
    "trouble": "", "again": 0.0, "passes": True}, him.r.view(him.m, noon))
check("off: at once", him.wish(on=False) and not him.m.reflects and not him.again().m.reflects)
him.look()
check("and then nothing goes", not him.r.busy and not ollama.asked)
with held(him.folder / "reflect.json"):
    check("on is refused when it cannot be written down", him.wish(on=True) is False and not him.m.reflects)
    him.look()
him.m.save()
check("and it stays off", not him.r.busy and not him.again().m.reflects)
him.wish(on=True)
with held(him.folder / "reflect.json"):
    check("off counts at once, even when it cannot be written down", him.wish(on=False) is True and not him.m.reflects and him.m.dirty)
    him.look()
    him.m.save()
check("nothing goes meanwhile", not him.r.busy and not ollama.asked)
check("and it is written down with the next save", him.m.save() and json.loads((him.folder / "reflect.json").read_text()) == {"on": False})
him.wish(on=True)
him.go()
him.r.told(eyes.Switching(concept=him.of("car")["id"], home=True), him.m, noon)
him.m.forget()
him.r.reset()
aside = list((him.folder / "forgotten").glob("*/sent.jsonl")) + list((him.folder / "forgotten").glob("*/reflect.json"))
check("forget everything: off, and the list is set aside with the rest", not him.m.reflects and not him.m.sent and len(aside) == 2
      and not (him.folder / "sent.jsonl").exists() and not (him.folder / "reflect.json").exists() and not him.again().m.reflects)
fresh()
him.ready("car")
him.look()
check("and nothing goes afterwards", not him.r.busy and not ollama.asked)

# ---------------------------------------------------------------------------
print("\nWhat may go")


def goes(him: Him, name: str) -> bool:
    """Is this name the next to go, two minutes after noon? And the page has to say the same."""
    found = him.m.to_reflect(noon + 120, {})
    shown = {row["name"]: row["state"] for row in him.r.page(him.m)["names"]}
    if (found is not None and found[2] == name) != (shown.get(name) == "waits"):
        check(f"the page says of {name} what he does", False, (found and found[2], shown))
    return found is not None and found[2] == name


him = Him("may")
him.m.guided(him.thing(), "car", "car", "a red car", 0.9, noon - 900)
him.reads("car")
check("not a name only the guide model gave", not goes(him, "car"))
him.m.tell(1, "", "It is my old car.", GUIDE, noon - 800)
check("not even when a person told him more but did not agree with the name", not goes(him, "car"))
him.m.tell(1, "car", "", GUIDE, noon - 700)
check("once a person agrees with the name, it goes", goes(him, "car"))
him = Him("may-2")
him.named("cup")
him.reads("cup")
check("not a name with nothing told about it", not goes(him, "cup"))
him.m.ask(him.of("cup")["id"], "Whose is it?", None, noon - 500)
him.m.answer(him.of("cup")["id"], "", GUIDE, noon - 400)
check("not after a question that was skipped", not goes(him, "cup"))
him.m.ask(him.of("cup")["id"], "What is it for?", None, noon - 300)
him.m.answer(him.of("cup")["id"], "for tea", GUIDE, noon - 200)
check("an answer to his question is enough", goes(him, "cup"))
him = Him("may-3")
him.named("lamp", "It is mine.")
check("not before he has read about it", not goes(him, "lamp"))
for why in ("none", "many", "person", "name", "pet"):
    him.m.read(him.of("lamp")["id"], "lamp", None, why, noon - 600)
    if goes(him, "lamp"):
        check(f"not when he found no page ({why})", False)
check("not when he found no page, whatever the reason", True)
him.reads("lamp")
check("with a page, it goes", goes(him, "lamp"))
him.m.unread(him.of("lamp")["id"], noon - 500)
check("not once a person said that the page is about something else", not goes(him, "lamp"))
him = Him("may-4")
him.ready("mug")
him.m.tell(1, "beaker", "", GUIDE, noon - 500)
check("after a new name, not before he has read about that one", not goes(him, "beaker"))
him.reads("beaker", now=noon - 400)
check("and then it goes", goes(him, "beaker"))

print("\nThe mark that keeps a name on this laptop")
him = Him("home")
car = him.ready("car")
check("set on the page: it does not go", him.wish(concept=car["id"], home=True) and not goes(him, "car"))
check("the mark is written down at once", json.loads((him.folder / "things.json").read_text(encoding="utf-8"))["concepts"][0]["home"] is True)
check("and is there after a new start", him.again().of("car").get("home") is True)
check("taken off: it goes", him.wish(concept=car["id"], home=False) and goes(him, "car") and "home" not in car)
him.m.tell(1, "", "Nobody may know this.", GUIDE, noon - 300, home=True)
check("set while telling: it does not go", not goes(him, "car"))
him.m.tell(1, "", "This is fine.", GUIDE, noon - 250, home=False)
check("taken off while telling: it goes", goes(him, "car"))
him.m.tell(1, "", "And more.", GUIDE, noon - 240)
check("telling without a word about the mark leaves it as it is", goes(him, "car"))
told, diary = len(car["told"]), len(him.m.recent)
him.m.tell(1, "car", "", GUIDE, noon - 230, home=True)
check("the mark alone, with nothing new: set and written down, and no line in the diary", not goes(him, "car") and len(car["told"]) == told
      and len(him.m.recent) == diary and json.loads((him.folder / "things.json").read_text(encoding="utf-8"))["concepts"][0].get("home"))
him.m.ask(car["id"], "Whose is it?", None, noon - 220)
him.m.answer(car["id"], "mine", GUIDE, noon - 210, home=False)
check("taken off while answering", goes(him, "car"))
him.m.ask(car["id"], "How old is it?", None, noon - 200)
him.m.answer(car["id"], "ten years", GUIDE, noon - 190, home=True)
check("set while answering", not goes(him, "car"))
check("a name that is not there is refused", him.wish(concept=999, home=True) is False)
him.ready("truck", "It is loud.", noon - 180)
him.m.tell(1, "truck", "", GUIDE, noon - 170)
check("a marked name joins another: what was told under it stays here", "car" not in [c["name"] for c in him.m.concepts.values()]
      and him.of("truck").get("home") is True and not goes(him, "truck"))
him = Him("home-2")
him.ready("car", home=True)
him.ready("truck", "It is loud.", noon - 180)
him.m.tell(1, "truck", "", GUIDE, noon - 170, home=False)
check("also when the mark is taken off in the same breath", him.of("truck").get("home") is True)
him = Him("home-3")
him.ready("car", home=True)
him.m.tell(him.thing(), "car", "", GUIDE, noon - 500)
him.m.tell(2, "wheel", "It is flat.", GUIDE, noon - 400)
check("a part of a marked name gets a name of its own: marked too", him.of("wheel").get("home") is True and him.of("car").get("home") is True)
him.m.tell(2, "tyre", "", GUIDE, noon - 300)
check("a better name keeps the mark", him.of("tyre").get("home") is True)
him.ready("boat", now=noon - 200)
him.m.tell(2, "boat", "secret", GUIDE, noon - 100, home=True)
check("a part told of as another name, with the mark set: that name is marked", him.of("boat").get("home") is True)

# ---------------------------------------------------------------------------
print("\nWhen")
him = Him("when")
him.wish(on=True)
him.named("car", "It is mine.", noon)
him.reads("car", now=noon + 5)
check("not within a minute of the last thing he read", him.m.to_reflect(noon + 64, {}) is None and him.m.to_reflect(noon + 65, {}))
him.m.tell(1, "", "It is red.", GUIDE, noon + 100)
check("nor of the last thing he was told", him.m.to_reflect(noon + 159, {}) is None and him.m.to_reflect(noon + 160, {}))
him.ready("van", now=noon + 10)
him.m.tell(2, "car", "", GUIDE, noon + 200)
check("nor of two names being joined", him.m.to_reflect(noon + 259, {}) is None and him.m.to_reflect(noon + 260, {}))
him = Him("when-2")
him.wish(on=True)
for number, name in enumerate(("first", "second", "third")):
    him.ready(name, now=noon - 3000 + 10 * number)
him.m.tell(1, "", "And more about it.", GUIDE, noon - 1000)
order = [row["name"] for row in him.r.page(him.m)["names"]]
fresh()
him.go(noon)
check("one goes at a time", len(ollama.lines()) == 1)
him.go(noon + 59.5)
check("and no other within a minute", len(ollama.lines()) == 1)
him.go(noon + 60)
him.go(noon + 120)
him.go(noon + 180)
sent = [line["name"] for line in him.lines()]
check("the name he was told about last goes first, as the page shows", sent == order == ["first", "third", "second"], (sent, order))
check("each name once", len(ollama.lines()) == 3 and him.m.waiting_to_reflect({}) == 0)
him.m.tell(1, "", "Something new.", GUIDE, noon + 200)
him.go(noon + 300)
check("and again once he is told something new", [line["name"] for line in him.lines()] == ["first", "third", "second", "first"])
him = Him("when-3")
him.wish(on=True)
him.ready("car")
for number in range(29):
    him.m.sending("x", "x", noon - 7200 + 60 * number)
fresh()
him.go()
check("the thirtieth of a day still goes", len(ollama.lines()) == 1 and him.r.view(him.m, noon)["today"] == 30)
him.ready("van")
for hour in range(1, 12):
    him.go(noon + 3600 * hour)
check("the next one waits", len(ollama.lines()) == 1)
him = him.again()
him.go(noon + 7200)
check("also when he is started again", len(ollama.lines()) == 1 and him.r.view(him.m, noon)["today"] == 30)
him.go(midnight + 1)
check("until the next day", len(ollama.lines()) == 2 and him.r.view(him.m, midnight + 1)["today"] == 1)
him.until_sent(midnight + 500)
check("while nothing more is waiting he asks nobody anything", not him.r.busy and [came["how"] for came in ollama.asked] == ["GET", "POST"] * 2)

# ---------------------------------------------------------------------------
print("\nWhat goes out, and the list of it")
fresh()
him = Him("out")
car = him.ready("car", "It was my father's. Call Hira about it.")
him.m.things[1]["guess"] = {"name": "vehicle", "line": "a woman in a blue coat beside a car", "sure": 0.8}
him.m.met(car["id"], "car", "engine", {"title": "Engine", "wiki": "simple", "text": "An engine is a machine."}, noon - 500)
him.m.think(car["id"], "The car was the father's of my guide.", him.m.basis(car), noon - 400)
him.ready("house", "Nobody may know this.", home=True)
seen = []
ollama.on_arrival = lambda came: seen.append(him.lines()[-1]["text"] == words(came))
him.wish(on=True)
him.go()
ollama.on_arrival = None
tags, line = ollama.asked[0], ollama.asked[-1]
check("first he asks which models there are, without the key and without a word", len(ollama.asked) == 2 and tags["how"] == "GET"
      and tags["where"] == "/api/tags" and tags["key"] is None and tags["body"] == b"")
check("then one request for the line, with the key in the header only", line["how"] == "POST" and line["where"] == "/api/chat"
      and line["key"] == "Bearer " + standin.MADE_UP and standin.MADE_UP.encode() not in line["body"])
notes = him.m.reflection_page(car)[0]
check("it is the measured request with his notes, and nothing beside it", line["body"] == json.dumps(reflect.request("car", notes)).encode()
      and sorted(json.loads(line["body"])) == ["messages", "model", "options", "stream", "think"])
check("his notes: the name, what he was told, the page he read", words(line).startswith(
    'Notes about "car"\n\nWhat my guide said:\n- My guide named it "car".\n- My guide said: "It was my guide\'s father\'s. Call Hira about it."\n\n'
    'What I read in my library when I looked up "car" (the page is called "Car"):\n- "A thing that people use."\n\nWrite exactly one line'), words(line)[:300])
body = line["body"].decode()
check("not who told him, not the guide model's words, not his thought, not the words he met, not the marked name",
      "Zelda" not in body and not any(word in words(line) for word in ("vehicle", "blue coat", "ngine", "father's of", "house", "Nobody")))
check("not a picture, and no folder of this laptop", len(body) < 9000 and not any(word in body for word in ("base64", "jpg", "D:", "C:", str(scratch))))
check("the list was written before the request arrived", seen == [True])
check("the list has when, which name and the exact words", him.lines() == [{"t": noon, "name": "car", "text": words(line)}])
check("and the page shows the same", him.r.page(him.m)["sent"] == him.lines() and him.again().r.page(him.again().m)["sent"] == him.lines())
page = him.r.page(him.m)
check("the page shows each name with the exact words", {row["name"]: row["state"] for row in page["names"]} == {"car": "written", "house": "home"}
      and next(row for row in page["names"] if row["name"] == "car")["text"] == words(line))
rest = json.loads(line["body"])["messages"][:-1]
check("and the part that is the same every time, whole", all(message["content"] in page["fixed"] for message in rest) and len(rest) == 11)
fresh()
him.ready("van")
him.m.sent.clear()
with held(him.folder / "sent.jsonl"):
    him.go(noon + 100)
    check("if the list cannot be written, nothing is sent", [came["how"] for came in ollama.asked] == ["GET"] and not him.r.busy
          and "sent.jsonl" in him.r.view(him.m, noon + 101)["trouble"])
him.go(noon + 100 + 899)
check("a quarter of an hour later he tries again", len(ollama.lines()) == 0)
him.go(noon + 100 + 900)
check("and then it goes", len(ollama.lines()) == 1 and him.lines()[-1]["name"] == "van")
with open(him.folder / "sent.jsonl", "ab") as f:
    f.write(b'{"t": 17')                                 # the laptop went off in the middle of a line
him.m.sending("after", "words", noon + 2000)
check("a line that was cut off spoils only itself", [line["name"] for line in Him("out").m.sent] == ["car", "van", "after"])
(him.folder / "sent.jsonl").write_text("\n".join(['{"t": NaN, "name": "a", "text": "b"}', '{"t": -9e99, "name": "a", "text": "b"}', "[]", "7",
                                                  '{"t": "x", "name": "a", "text": "b"}', '{"t": 1, "name": "a"}', "\x00",
                                                  json.dumps({"t": noon, "name": "good", "text": "b"})]), encoding="utf-8")
damaged = Him("out")
check("damaged lines count for nothing and stop nothing", [line["name"] for line in damaged.m.sent] == ["good"] and damaged.m.sent_today(noon) == (1, noon))

# ---------------------------------------------------------------------------
print("\nWhat comes back")
fresh()
him = Him("back")
him.ready("car")
him.wish(on=True)
him.go()
line = him.of("car")["reflection"]
check("a good line is kept, with when, by whom and from which notes", line["text"].startswith("My guide told me about the car.")
      and line["by"] == "Kimi K3.1 Pro" and line["about"] == him.m.reflection_page(him.of("car"))[1] and line["t"] == noon)
check("it is in the diary", him.m.recent[-1]["event"] == "reflected" and him.m.recent[-1]["text"] == line["text"])
check("the view into his mind has what went out, what came and what he kept", [mark["kind"] for mark in him.mind.trace] ==
      ["switched", "sent", "wrote", "kept"] and him.marks("sent")[0]["text"] == him.lines()[0]["text"])
check("on his page it stands apart, marked as written online", f"## What he reflects\n\n{line['text']}\n\n*Written online by Kimi K3.1 Pro, " in him.page("car")
      and "It can be wrong.*" in him.page("car") and "before the last change" not in him.page("car"))
check("and it is there after a new start", him.again().of("car")["reflection"] == line)
bad = {"cut": [("rows", standin.rows("REFLECTION: My guide told me", ended="length"))],
       "form": [("line", text) for text in ("My guide told me.", "REFLECTION:", "REFLECTION: a\nREFLECTION: b", "Sure! REFLECTION: a", "")],
       "long": [("line", "REFLECTION: " + "word " * 101)],
       "marks": [("line", "REFLECTION: See " + text) for text in ("https://x.example", "www.x.example", "[here](x)", "<b>this</b>", "`this`", "a|b")]}
for why, steps in bad.items():
    wrong = []
    for number, step in enumerate(steps):
        him = Him(f"bad-{why}-{number}")
        him.ready("car")
        him.wish(on=True)
        ollama.plan.append(step)
        him.go()
        fresh()
        for hour in range(1, 9):
            him.go(noon + 3600 * hour)
        if "reflection" in him.of("car") or ollama.asked or him.marks("wrote")[0]["why"] != why or him.marks("lost")[0]["why"] != "nothing":
            wrong.append((step, him.marks("wrote")))
        him.m.tell(1, "", "Something new.", GUIDE, noon + 40000)
        him.go(noon + 41000)
        if "text" not in him.of("car").get("reflection", {}):
            wrong.append((step, "not tried again"))
    check(f"an answer he cannot use ({why}, {len(steps)}): not kept, and not asked for again until he is told more", not wrong, wrong[:1])
him = Him("spaces")
him.ready("car")
him.wish(on=True)
ollama.plan.append(("line", "REFLECTION:  My guide\ttold me   it is his’. I read “so”. I think é.  "))
him.go()
check("spaces are tidied, other letters stay", him.of("car")["reflection"]["text"] == "My guide told me it is his’. I read “so”. I think é.", him.of("car"))

print("\nWhat changed in the meantime")
changes = {
    "he was told more": ("changed", lambda him: him.m.tell(1, "", "And it is blue.", GUIDE, noon + 1)),
    "the name was marked": ("changed", lambda him: him.wish(concept=1, home=True)),
    "it got another name": ("changed", lambda him: him.m.tell(1, "van", "", GUIDE, noon + 1)),
    "the page was about something else": ("changed", lambda him: him.m.unread(1, noon + 1)),
    "it was switched off": ("off", lambda him: him.wish(on=False)),
}
for number, (label, (why, change)) in enumerate(changes.items()):
    him = Him(f"meantime-{number}")
    him.ready("car")
    him.wish(on=True)
    him.until_sent()
    change(him)
    him.take(noon + 2)
    check(f"{label}: the line is dropped", not any("reflection" in concept for concept in him.m.concepts.values())
          and [mark["why"] for mark in him.marks("lost")] == [why] and not him.marks("kept"), him.marks("lost"))
him = Him("meantime-forgot")
him.ready("car")
him.wish(on=True)
him.until_sent()
him.m.forget()
him.r.reset()
him.mind.reset()
him.epoch += 1
him.ready("car")
him.take(noon + 2)
check("he forgot everything: the late line reaches nothing new", "reflection" not in him.of("car") and not him.mind.trace and not him.r.busy)
him = Him("meantime-off-trouble")
him.ready("car")
him.wish(on=True)
ollama.plan.append(("status", 500))
him.until_sent()
him.wish(on=False)
him.take(noon + 2)
check("switched off, a trouble that comes in late holds nothing up", him.r.again == 0 and [mark["why"] for mark in him.marks("lost")] == ["off"])

# ---------------------------------------------------------------------------
print("\nA line gets old, or goes")
him = Him("old")
car = him.ready("car")
him.wish(on=True)
him.go()
state = lambda him: json.loads(him.m.snapshot())["stale_reflections"]
first = car["reflection"]
check("a new line is not older than what he knows", state(him) == [])
him.m.tell(1, "", "It is blue.", GUIDE, noon + 100)
check("told more: the line stays, marked as older", car["reflection"] == first and state(him) == [car["id"]]
      and "before the last change in what he knows. It can be wrong.*" in him.page("car"))
him.go(noon + 200)
check("until the next one takes its place", car["reflection"]["about"] != first["about"] and state(him) == [])
check("a line can be removed", him.wish(noon + 210, concept=car["id"], remove=True) and "text" not in car["reflection"]
      and "What he reflects" not in him.page("car") and him.m.recent[-1]["event"] == "unreflected")
fresh()
for hour in range(1, 9):
    him.go(noon + 3600 * hour)
check("then no other is asked for", not ollama.asked and him.r.page(him.m)["names"][0]["state"] == "removed")
him = him.again()
him.go(noon + 36000)
check("not after a new start either", not ollama.asked)
him.m.tell(1, "", "It is fast.", GUIDE, noon + 36100)
him.go(noon + 36200)
check("until he is told more", len(ollama.lines()) == 1 and him.of("car")["reflection"]["text"])
check("nothing to remove: refused", him.wish(concept=999, remove=True) is False)
him.m.tell(1, "van", "", GUIDE, noon + 36300)
check("a new name lets the line go", "reflection" not in him.of("van"))
him = Him("old-2")
him.ready("car")
him.wish(on=True)
him.go()
him.m.unread(1, noon + 100)
check("so does hearing that the page was about something else", "reflection" not in him.of("car"))
him = Him("old-3")
him.ready("car")
him.ready("van")
him.wish(on=True)
him.go()
him.go(noon + 60)
him.m.tell(2, "car", "", GUIDE, noon + 100)
check("and so does joining two names", "reflection" not in him.of("car") and len(him.m.concepts) == 1)

print("\nHis own thoughts and questions know nothing of it")
him = Him("apart")
car = him.ready("car")
him.ready("desk")
him.m.ask(car["id"], "Whose is it?", None, noon - 100)
handed = lambda: (him.mind._notes(him.m, car, list(him.m.concepts.values()), noon), him.mind._told("car", him.m.known(car)),
                  him.m.basis(car), him.m.signature(car), him.mind._gaps(him.m), him.mind._page(him.m, "what do you know about the car", noon))
before = handed()
him.wish(on=True)
him.go()
him.go(noon + 60)
him.wish(concept=car["id"], home=True)
check("what the language model on this laptop is handed is the same with a reflection and a mark, letter for letter",
      him.of("car")["reflection"]["text"] and him.of("desk")["reflection"]["text"] and handed() == before)

# ---------------------------------------------------------------------------
print("\nWhen it goes wrong")
reflect.SILENCE, reflect.WHOLE = 0.5, 1.0                # he waits less long here, so that the checks take less long
closed = socket.socket()
closed.bind(("127.0.0.1", 0))
elsewhere = standin.StandIn()


def raises(error):
    def instead(*_):
        raise error
    return instead


good, soon, later = standin.rows("REFLECTION: a. b. c."), noon + 900, midnight
# what goes wrong: at the list of models or at the line; what the stand-in does, or how he is connected; what he says; when he tries again
troubles = [
    ("a wrong key (401)", "line", ("status", 401), "does not accept the key", later),
    ("no credit (402)", "line", ("status", 402), "no credit left", later),
    ("refused (403)", "line", ("status", 403), "refused the request", later),
    ("the model is gone (404)", "line", ("status", 404), "no longer has the model", later),
    ("asked too often (429)", "line", ("status", 429), "asked him to wait", soon),
    ("out of order (500)", "line", ("status", 500), "not working right now", soon),
    ("out of order (503)", "line", ("status", 503), "not working right now", soon),
    ("a request it cannot read (400)", "line", ("status", 400), "does not know", later),
    ("sent on to another address (302)", "line", ("onward", f"http://127.0.0.1:{elsewhere.port}/api/chat"), "does not know", later),
    ("an error in the middle", "line", ("rows", good[:2] + [{"error": "x"}]), "did not arrive whole", soon),
    ("an error at the end", "line", ("rows", good + [{"error": "x"}]), "did not arrive whole", soon),
    ("no last piece", "line", ("rows", good[:3]), "did not arrive whole", soon),
    ("the line goes dead in the middle", "line", ("cut", good[:2]), "did not arrive whole", soon),
    ("an empty reply", "line", ("raw", b""), "did not arrive whole", soon),
    ("not readable", "line", ("raw", b"<html>"), "did not arrive whole", soon),
    ("readable, but nothing he knows", "line", ("raw", b'[1]\n{"done": true}'), "did not arrive whole", soon),
    ("another model answers", "line", ("rows", standin.rows("REFLECTION: a.", model="other")), "no longer has the model", later),
    ("silence", "line", ("silent", 1.5), "took too long", soon),
    ("a reply that only drips in", "line", ("trickle", 3.0), "took too long", soon),
    ("the model has another fingerprint", "model", ("raw", json.dumps({"models": [{"name": reflect.MODEL, "digest": "0" * 64}]}).encode()), "no longer has the model", later),
    ("the model is not on the list", "model", ("raw", b'{"models": []}'), "no longer has the model", later),
    ("a list he cannot read", "model", ("raw", b'{"models": 5}'), "did not arrive whole", soon),
    ("out of order at the list (502)", "model", ("status", 502), "not working right now", soon),
    ("nobody answers", "model", lambda: setattr(ollama_key, "_connect", lambda wait: http.client.HTTPConnection("127.0.0.1", closed.getsockname()[1], timeout=10)),
     "could not be reached", soon),
    ("no network", "model", lambda: setattr(ollama_key, "_connect", raises(socket.gaierror("no such host"))), "could not be reached", soon),
    ("not a safe line", "model", lambda: setattr(ollama_key, "_connect", raises(ssl.SSLCertVerificationError("bad"))), "could not be reached", soon),
    ("no key", "model", lambda: setattr(ollama_key, "read", lambda *_: None), "no Ollama key", later),
    ("the key store fails", "model", lambda: setattr(ollama_key, "read", raises(PermissionError("x"))), "could not be reached", soon),
    ("something nobody thought of", "model", lambda: setattr(ollama_key, "read", raises(RuntimeError(standin.MADE_UP))), "does not know", later),
    ("even a call to end the program", "model", lambda: setattr(ollama_key, "read", raises(SystemExit(3))), "does not know", later),
]
kept_read = ollama_key.read
for number, (label, errand, step, says, again) in enumerate(troubles):
    fresh()
    him = Him(f"trouble-{number}")
    him.ready("car")
    him.wish(on=True)
    if callable(step):
        step()
    else:
        (ollama.plan if errand == "line" else ollama.models).append(step)
    came = him.go()
    asked_so_far, view = len(ollama.asked), him.r.view(him.m, noon + 1)
    held_up = came[-1].errand == errand and came[-1].trouble and says in view["trouble"] and view["again"] == again and view["passes"] == (again == soon)
    on_list = len(him.lines()) == (errand == "line") == him.m.sent_today(noon)[0]
    him.go(again - 1)
    quiet = len(ollama.asked) == asked_so_far and not him.r.busy
    ollama_key._connect, ollama_key.read = real_connect, kept_read
    ollama.plan.clear(), ollama.models.clear()
    other = Him(f"trouble-{number}")                     # a second him, to see that switching off and on ends the wait
    other.r.again = him.r.again
    him.go(again)
    back = "text" in him.of("car").get("reflection", {}) and len(him.lines()) == 1 + (errand == "line")
    other.wish(on=False), other.wish(on=True)
    check(f"{label}: he says so, waits {'a quarter of an hour' if again == soon else 'until tomorrow'}, and goes on",
          held_up and on_list and quiet and back and other.r.again == 0, (came[-1], view, on_list, quiet, back))
check("nothing followed the way to another address", not elsewhere.asked)
print("  (the two lines above that start with \"His reflections\" belong to the last two)")
check("what he says of an error is only its kind", "His reflections: an errand went wrong (RuntimeError)." in said.getvalue()
      and "His reflections: an errand went wrong (SystemExit)." in said.getvalue())


class BrokenMemory:
    def __getattr__(self, name):
        raise RuntimeError(f"memory.{name} is broken")


raised, r = None, reflect.Reflector(queue.Queue())
try:
    for second in range(5):
        r.wonder(BrokenMemory(), noon + 10 * second, 1)
    r.took(reflect.Reflected("line", 1, 1, "x", "car", "text", "REFLECTION: text"), BrokenMemory(), 1, noon)
except Exception as error:  # noqa: BLE001
    raised = error
check("a broken memory does not reach his eyes, and is said once", raised is None and said.getvalue().count("could not choose what to reflect on") == 1, raised)

# ---------------------------------------------------------------------------
print("\nThe address on the viewer page")
fresh()
him = Him("address")
him.ready("car")
hub = eyes.Hub()
hub.memory, hub.mind, hub.reflector = him.m, him.mind, him.r
with socket.socket() as free:
    free.bind(("127.0.0.1", 0))
    port = free.getsockname()[1]
server = eyes.PageServer(("127.0.0.1", port), eyes.make_handler(hub, port))
server.daemon_threads = True
threading.Thread(target=server.serve_forever, daemon=True).start()
stop = threading.Event()


def loop():
    while not stop.is_set():
        with contextlib.suppress(queue.Empty):
            wish = hub.told.get(timeout=0.05)
            if isinstance(wish, eyes.Switching):
                wish.ok = him.r.told(wish, him.m, noon, him.mind)
            wish.done.set()


threading.Thread(target=loop, daemon=True).start()


def call(method, path, body=None, host=f"127.0.0.1:{port}", origin=f"http://127.0.0.1:{port}"):
    raw = body if isinstance(body, bytes) else b"" if body is None else json.dumps(body).encode()
    for attempt in range(8):
        connection = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        try:
            connection.putrequest(method, path, skip_host=True)
            connection.putheader("Host", host)
            if origin:
                connection.putheader("Origin", origin)
            connection.putheader("Content-Length", str(len(raw)))
            connection.endheaders(raw)
            reply = connection.getresponse()
            text = reply.read().decode()
            break
        except (ConnectionAbortedError, ConnectionResetError):
            # what he turns away he does not read to its end, and Windows now and then reports that as a broken line
            # before the refusal has been read: ask again
            if attempt == 7:
                raise
        finally:
            connection.close()
    try:
        return reply.status, json.loads(text)
    except ValueError:
        return reply.status, text


on = {"on": True}
turned_away = [call("POST", "/reflect", on, origin="http://evil.example")[0], call("POST", "/reflect", on, host="evil.example")[0],
               call("POST", "/reflect", on, origin=None)[0], call("POST", "/reflect", on, host=f"evil.example:{port}", origin=f"http://evil.example:{port}")[0]]
check("another site, another host or no sender at all: turned away, and it stays off", turned_away == [403] * 4 and not him.m.reflects
      and not (him.folder / "reflect.json").exists(), turned_away)
check("nor can another site read what would go out", call("GET", "/reflect", host="evil.example")[0] == 403
      and call("GET", "/reflect", origin="http://evil.example")[0] == 403)
odd = [call("POST", "/reflect", body)[0] for body in (b"", b"{", b"[]", b"5", {}, {"on": "true"}, {"on": 1}, {"on": None}, {"concept": 1},
                                                       {"on": True, "concept": 1, "home": True}, {"concept": 1, "home": "yes"}, {"concept": "x", "home": True},
                                                       {"concept": 1, "home": True, "remove": True}, {"concept": 1, "remove": False}, b"x" * 5000)]
check("only one clear wish at a time counts", odd == [400] * len(odd) and not him.m.reflects and "home" not in him.of("car"), odd)
check("looking at it from the page itself switches nothing on", call("GET", "/reflect")[1]["on"] is False and call("GET", "/mind")[1]["reflect"] == {"on": False})
check("switched on from the page itself", call("POST", "/reflect", on) == (200, {"ok": True}) and him.m.reflects and call("GET", "/reflect")[1]["on"] is True)
check("marked from the page", call("POST", "/reflect", {"concept": 1, "home": True}) == (200, {"ok": True}) and him.of("car")["home"] is True)
check("a name that is not there", call("POST", "/reflect", {"concept": 99, "home": True}) == (200, {"ok": False}))
check("switched off from the page", call("POST", "/reflect", {"on": False}) == (200, {"ok": True}) and not him.m.reflects)
hub.reflector = None
check("without his reflections there is no such address", call("GET", "/reflect")[0] == 404 and "reflect" not in call("GET", "/mind")[1])
stop.set()
server.shutdown()

# ---------------------------------------------------------------------------
print("\nAfterwards")
listed = [line["text"] for folder in scratch.iterdir() if folder.name.startswith(("trouble-", "meantime-", "bad-", "when-2", "back"))
          for line in ([json.loads(row) for row in (folder / "sent.jsonl").read_text(encoding="utf-8").splitlines()] if (folder / "sent.jsonl").exists() else [])]
check(f"the lists hold only whole notes ({len(listed)} looked at)", len(listed) > 60 and all(text.startswith("Notes about ") and text.endswith('this "' + text.split('"', 2)[1] + '".') for text in listed))
files = [file for file in scratch.rglob("*") if file.is_file()]
check(f"no part of the key is in any of his {len(files)} files, nor in anything that was printed", not any(standin.MADE_UP[:12].encode() in file.read_bytes() for file in files)
      and standin.MADE_UP[:12] not in said.getvalue())
check("no other connection was tried", blocked == [], blocked)
print(f"\n{sum(checks)} of {len(checks)} checks passed", flush=True)
sys.exit(0 if all(checks) else 1)
