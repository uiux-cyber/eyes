"""His reflections: one line about a name that joins what a guide told him with what he read. Kimi K3.1 Pro writes it, on
Ollama's computers. This is the only part of him that sends anything off this laptop, and it is off until you switch it
on, on the viewer page (tab "His mind").

What goes out, to ollama.com only: the fixed instructions and made-up examples below, and one page of notes as text: the
name, the last two things people told him about it, and the first lines of the page he read. Never a picture, and never
who said it. Each request is written into sent.jsonl in his memory folder, word for word, before it goes.

The wording is the one that was measured (version 4 in tests\\reflect_kimi2.py). Change it only with a new measurement:
tests\\reflect_test.py compares every request with the measured ones, letter for letter.

Nothing here touches a file or decides what he may know. That is the memory's work, in eyes.py.
"""
from __future__ import annotations

import http.client
import json
import queue
import re
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timedelta

SITE = "ollama.com"                             # the only address (ollama_key.py makes the connection)
MODEL, DIGEST = "kimi-k3.1-pro", "dae5e179170d"     # the model that was measured, and the start of its fingerprint
WRITER = "Kimi K3.1 Pro"

TOLD = 2            # how many of the last things a person told him go with a name: the measured pages had one or two
SETTLE = 60.0       # how long after the last thing he was told or read about a name he waits: you may still be typing
REST = 60.0         # the least time between two requests
A_DAY = 30          # the most requests in one day, those that failed included
AGAIN = 900.0       # how long he waits after a trouble that may pass by itself
SILENCE, WHOLE = 30.0, 90.0     # the longest silence and the longest answer he waits for: under two minutes together
LETTERS = 500       # a line longer than this is not kept (the longest measured one had 314)

# The measured wording.
SYSTEM = ('You are the inner voice of a young mind that sees through a camera. Your guide is a person who tells '
          'you things about what you see, and what your guide says is true. You also looked the name of the thing '
          'up in your library and read the start of a page.\n\n'
          'What my guide said is about the one thing in front of me. What I read is about the word in general, and '
          'it can be about something else that only has the same name: a film, a place, an animal, a plant.\n\n'
          'You write one line of three short plain sentences. The first says what my guide told me: every fact as '
          'the notes give it, and nothing added. The second says what I read. Keep the two apart. Always write "my '
          'guide" for your guide, never "he" or "she".\n\n'
          'The third sentence is my own, and nothing comes after it. When what I read is about the same kind of '
          'thing, it is one guess about this one that joins something my guide said with something I read. It says '
          'one thing only and starts with "I think", or with "I do not know" when I can guess nothing. When what I '
          'read is about something else that only has the same name, it says that what I read is not about this '
          'one.')
ASK = ('\n\n'
       'Write exactly one line and nothing else. It starts with "REFLECTION:" and has three short sentences: what '
       'my guide told me about "{name}", what I read, and one guess of my own that starts with "I think". If what '
       'I read is about something else than the thing my guide named, the third sentence says that it is not about '
       'this "{name}".')
EXAMPLES = [      # the notes, and the line that was written for them; all made up
    ('Notes about "lift"\n\n'
     'What my guide said:\n'
     '- My guide named it "lift".\n'
     '- My guide said: "not working. take the stairs"\n\n'
     'What I read in my library when I looked up "lift" (the page is called "Elevator"):\n'
     '- "An elevator or lift is a vertical transport vehicle that efficiently moves people or goods between floors '
     'of a building, ship or other structure. They are generally powered by electric motors that either drive '
     'traction cables and counterweight systems, or pump hydraulic fluid to raise a cylindrical piston."',
     'REFLECTION: My guide told me the lift is not working and to take the stairs. I read that a lift moves people '
     'or goods between the floors of a building. I think this one cannot take anyone up or down now.'),
    ('Notes about "Rocky"\n\n'
     'What my guide said:\n'
     '- My guide named it "Rocky".\n'
     '- My guide said: "thats rocky, sara\'s dog"\n\n'
     'What I read in my library when I looked up "Rocky" (the page is called "Rocky"):\n'
     '- "Rocky is a 1976 American sports drama movie. It was written by, and starred, Sylvester Stallone."',
     "REFLECTION: My guide told me Rocky is Sara's dog. What I read is about a movie from 1976 that is also called "
     'Rocky. So what I read is not about this Rocky.'),
    ('Notes about "paintbrush"\n\n'
     'What my guide said:\n'
     '- My guide named it "paintbrush".\n'
     '- My guide said: "My guide\'s sisters. shes an artist"\n\n'
     'What I read in my library when I looked up "paintbrush" (the page is called "Paintbrush"):\n'
     '- "A paintbrush is a tool that is used to apply paint or ink. On the one end, it has bristles, and on the '
     'other, it has a handle."',
     "REFLECTION: My guide told me the paintbrush is my guide's sister's and that she is an artist. I read that a "
     'paintbrush is a tool used to apply paint or ink. I think she paints with this one.'),
    ('Notes about "mouse"\n\n'
     'What my guide said:\n'
     '- My guide named it "mouse".\n'
     '- My guide said: "wireless mouse for my guide\'s laptop"\n\n'
     'What I read in my library when I looked up "mouse" (the page is called "Mouse"):\n'
     '- "A mouse (plural mice) is a small rodent, which is a kind of mammal. It has a pointed snout, small rounded '
     'ears, a body-length scaly tail and a high breeding rate."',
     "REFLECTION: My guide told me it is a wireless mouse for my guide's laptop. What I read is about a small "
     'animal, a rodent with a tail. So what I read is not about this mouse, only about an animal with the same '
     'name.'),
    ('Notes about "pencil"\n\n'
     'What my guide said:\n'
     '- My guide named it "pencil".\n'
     '- My guide said: "pencils for sketching"\n'
     '- I asked: "What should I know about \'pencil\'?" My guide said: "idk"\n\n'
     'What I read in my library when I looked up "pencil" (the page is called "Pencil"):\n'
     '- "A pencil is a kind of writing equipment that is also used to draw, usually on paper. Most pencil cores '
     'are made of graphite powder mixed with a clay binder."',
     'REFLECTION: My guide told me these are pencils for sketching. I read that a pencil is writing equipment that '
     'is also used to draw, and that most pencil cores are made of graphite. I do not know what these ones are '
     'made of.'),
]

# What can go wrong: what the page says, and whether it may pass by itself. If not, he tries again the next day, or as
# soon as reflections are switched off and on.
TROUBLES = {
    "line": ("Ollama could not be reached.", True),
    "slow": ("Ollama took too long.", True),
    "wait": ("Ollama asked him to wait.", True),
    "down": ("Ollama is not working right now.", True),
    "broken": ("The answer did not arrive whole.", True),
    "list": ("He could not write down what would go out, so nothing was sent. Another program may have sent.jsonl open.", True),
    "no_key": ("There is no Ollama key on this laptop.", False),
    "key": ("Ollama does not accept the key.", False),
    "refused": ("Ollama refused the request.", False),
    "credit": ("Ollama says there is no credit left.", False),
    "model": ("Ollama no longer has the model that was tested, so he does not use it.", False),
    "odd": ("Something went wrong that he does not know.", False),
}
STATUS = {401: "key", 402: "credit", 403: "refused", 404: "model", 429: "wait"}

# A line with a link or with markup in it is not kept: his pages are opened in other programs, and it comes from outside.
MARKS = re.compile(r"[<>\[\]{}|`\\]|https?:|www\.", re.I)


class Trouble(Exception):
    """Holds one of the words above and nothing else: the text of a real error could hold the request or the key."""


@dataclass
class Reflected:
    """What came of one errand to ollama.com, waiting to be taken in between two looks."""
    errand: str             # "model": is it still the one that was measured? "line": a reflection
    epoch: int
    concept: int = 0
    basis: str = ""
    name: str = ""
    text: str = ""          # the line, if he can keep it
    wrote: str = ""         # what came back, as it came
    why: str = ""           # why he cannot keep it: "cut", "form", "long" or "marks"
    trouble: str = ""


def messages(name: str, notes: str) -> list[dict]:
    def asked(name: str, notes: str) -> dict:
        return {"role": "user", "content": notes + ASK.replace("{name}", name)}

    rows = [{"role": "system", "content": SYSTEM}]
    for shown, line in EXAMPLES:
        rows += [asked(shown.split('"', 2)[1], shown), {"role": "assistant", "content": line}]
    return rows + [asked(name, notes)]


def request(name: str, notes: str) -> dict:
    """The whole request for one name. Only its last message is about him; the rest is the same every time."""
    return {"model": MODEL, "messages": messages(name, notes), "stream": True, "think": "medium",
            "options": {"temperature": 0, "num_predict": 1100}}


def read_reply(raw: bytes) -> tuple[str, str]:
    """The text of a whole reply, and why it ended. Ollama sends it in pieces, one to a line, and the last one says so."""
    try:
        rows = [json.loads(row) for row in raw.split(b"\n") if row.strip()]
        if not rows or any("error" in row for row in rows) or rows[-1].get("done") is not True or "model" not in rows[-1]:
            raise Trouble("broken")
        if rows[-1].get("model") != MODEL:
            raise Trouble("model")
        return "".join((row.get("message") or {}).get("content") or "" for row in rows).strip(), str(rows[-1].get("done_reason"))
    except (ValueError, AttributeError, TypeError):
        raise Trouble("broken") from None


def line_in(text: str, ended: str) -> tuple[str, str]:
    """The reflection in what came back, or "" and why he cannot keep it."""
    if ended != "stop":
        return "", "cut"
    found = re.fullmatch(r"REFLECTION:\s*(\S[^\n]*)", text)
    if not found:
        return "", "form"
    line = " ".join(found.group(1).split())
    return ("", "long") if len(line) > LETTERS else ("", "marks") if MARKS.search(line) else (line, "")


def tomorrow(now: float) -> float:
    return datetime.combine(datetime.fromtimestamp(now).date() + timedelta(days=1), datetime.min.time()).timestamp()


class Reflector:
    """Decides when he reflects, and runs the errands to ollama.com on a thread of its own. What he may send, and what he
    keeps, is decided between two looks and never on that thread, so switching off or marking a name counts at once."""

    def __init__(self, results: queue.Queue):
        self.results = results
        self.jobs: queue.Queue = queue.Queue(maxsize=1)
        self.thread: threading.Thread | None = None     # started with the first errand: none while he is switched off
        self.busy = False
        self.complained = False
        self.reset()

    def reset(self):
        """He forgot everything, or reflections were switched: no trouble stands, and every name may be tried again."""
        self.looked = 0.0                   # when he last looked for a name to reflect on
        self.sure = False                   # the model has just been found to be the measured one
        self.trouble, self.again, self.passes = "", 0.0, True   # what went wrong last, when he tries again, and may it pass by itself
        self.unusable: dict[int, str] = {}  # names whose answer he could not keep, and the notes it was written from
        self.doing: dict | None = None

    # -- between two looks ----------------------------------------------------
    def wonder(self, memory, now: float, epoch: int, mind=None):
        """Called at every look. Starts at most one errand, and not often."""
        try:
            self._wonder(memory, now, epoch, mind)
        except Exception as error:  # noqa: BLE001  whatever goes wrong here, his eyes stay open
            self._complain("could not choose what to reflect on", error)

    def _wonder(self, memory, now: float, epoch: int, mind):
        if not memory.reflects or self.busy or now < self.again or 0 <= now - self.looked < 1.0:
            return
        self.looked = now
        today, last = memory.sent_today(now)
        if today >= A_DAY or 0 <= now - last < REST:
            return
        page = memory.to_reflect(now, self.unusable)
        if page is None:
            self.sure = False
            return
        if not self.sure:                   # before each request, without the key and without a word of his
            return self._give(("model", epoch))
        self.sure = False
        concept_id, basis, name, notes = page
        body = request(name, notes)
        said = body["messages"][-1]["content"]
        if not memory.sending(name, said, now):     # what is not on the list does not go
            return self._hold("list", now, mind)
        if mind:
            mind.mark("sent", name=name, text=said)
        self.doing = {"name": name, "since": now}
        self._give(("line", epoch, concept_id, basis, name, body))

    def took(self, done: Reflected, memory, epoch: int, now: float, mind=None):
        """Takes in what came of an errand."""
        self.busy, self.doing = False, None
        if done.epoch != epoch:
            return                          # sent before he forgot everything
        try:
            if done.trouble:
                if memory.reflects:
                    self._hold(done.trouble, now, mind, done.name)
                elif mind and done.name:
                    mind.mark("lost", what="reflection", name=done.name, why="off")
                return
            self.trouble = ""
            if done.errand == "model":
                self.sure, self.looked = True, 0.0
                return
            if mind:
                mind.mark("wrote", what="reflection", by=WRITER, name=done.name, text=done.wrote, kept=bool(done.text), why=done.why)
            if done.text and memory.reflect(done.concept, done.text, done.basis, now):
                if mind:
                    mind.mark("kept", what="reflection", name=done.name, text=done.text)
                return
            if not done.text:
                self.unusable[done.concept] = done.basis    # he tries again once he is told more
            if mind:
                mind.mark("lost", what="reflection", name=done.name,
                          why="off" if not memory.reflects else "changed" if done.text else "nothing")
        except Exception as error:  # noqa: BLE001
            self._complain("could not keep a reflection", error)

    def told(self, wish, memory, now: float, mind=None) -> bool:
        """A guide switches reflections on or off, marks a name to stay on this laptop, or removes a reflection."""
        if wish.on is not None:
            if not memory.switch_reflections(wish.on, now):
                return False
            self.reset()
            if mind:
                mind.mark("switched", on=wish.on)
            return True
        if wish.home is not None:
            return memory.keep_home(wish.concept, wish.home)
        return bool(wish.remove) and memory.unreflect(wish.concept, now)

    def _hold(self, trouble: str, now: float, mind, name: str = ""):
        self.trouble, self.passes = TROUBLES[trouble]
        self.again, self.sure = now + AGAIN if self.passes else tomorrow(now), False
        if mind:
            mind.mark("trouble", name=name, text=self.trouble, again=self.again, passes=self.passes)

    def _complain(self, what: str, error: Exception):
        if not self.complained:             # said once, not at every look
            self.complained = True
            print(f"His reflections: he {what} ({type(error).__name__}: {error}).", flush=True)

    # -- for the viewer page --------------------------------------------------
    def view(self, memory, now: float) -> dict:
        """What the page shows of his reflections all the time."""
        if not memory.reflects:
            return {"on": False}
        today, _ = memory.sent_today(now)
        return {"on": True, "writer": WRITER, "site": SITE, "today": today, "most": A_DAY, "doing": self.doing,
                "waiting": memory.waiting_to_reflect(self.unusable), "trouble": self.trouble if now < self.again else "",
                "again": self.again, "passes": self.passes}

    def page(self, memory) -> dict:
        """What the page shows when you open his reflections: every name that has something to send, with the exact text,
        what went out before, and the part that is the same every time."""
        names, sent = memory.reflection_names(self.unusable)
        for row in names:
            row["text"] = messages(row["name"], row.pop("notes"))[-1]["content"]
        fixed = "\n\n".join(f"[{row['role']}]\n{row['content']}" for row in messages("", "")[:-1])
        return {"on": memory.reflects, "writer": WRITER, "site": SITE, "most": A_DAY, "names": names, "sent": sent, "fixed": fixed}

    # -- on its own thread ----------------------------------------------------
    def _give(self, job: tuple):
        if self.thread is None or not self.thread.is_alive():
            self.thread = threading.Thread(target=self._run, daemon=True)
            self.thread.start()
        self.jobs.put_nowait(job)           # there is room: he runs one errand at a time
        self.busy = True

    def _run(self):
        while True:
            errand, epoch, *rest = self.jobs.get()
            done = Reflected(errand, epoch, *rest[:3])
            try:
                if errand == "model":
                    self._same_model()
                else:
                    done.text, done.wrote, done.why = self._ask(rest[3])
            except Trouble as trouble:
                done.trouble = str(trouble)
            except TimeoutError:
                done.trouble = "slow"
            except OSError:                 # no connection, or not a safe one
                done.trouble = "line"
            except http.client.HTTPException:
                done.trouble = "broken"
            except BaseException as error:  # noqa: BLE001  nothing may end this thread without a word; only its kind is told
                done.trouble = "odd"
                print(f"His reflections: an errand went wrong ({type(error).__name__}).", flush=True)
            self.results.put(done)

    @staticmethod
    def _same_model():
        """Is the key there, and is the model still the one that was measured? Asked without the key and without his notes."""
        import ollama_key
        if not ollama_key.read():
            raise Trouble("no_key")
        status, raw = ollama_key.send(None, "GET", "/api/tags", wait=SILENCE, most=WHOLE)
        if status != 200:
            raise Trouble(STATUS.get(status, "down" if status >= 500 else "odd"))
        try:
            found = {row["name"]: str(row["digest"]) for row in json.loads(raw)["models"]}
        except (ValueError, KeyError, TypeError):
            raise Trouble("broken") from None
        if not found.get(MODEL, "").startswith(DIGEST):
            raise Trouble("model")

    @staticmethod
    def _ask(body: dict) -> tuple[str, str, str]:
        import ollama_key
        key = ollama_key.read()
        if not key:
            raise Trouble("no_key")
        status, raw = ollama_key.send(key, "POST", "/api/chat", body, wait=SILENCE, most=WHOLE)
        if status != 200:
            raise Trouble(STATUS.get(status, "down" if status >= 500 else "odd"))
        wrote, ended = read_reply(raw)
        text, why = line_in(wrote, ended)
        return text, wrote[:2 * LETTERS], why
