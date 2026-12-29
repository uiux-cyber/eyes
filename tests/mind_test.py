"""Checks his questions and his thoughts without the camera, the guide model or the language model: what is stored,
what is asked and thought when, and that the text sent to the language model is exactly the text that was measured.
Usage: mind_test.py <build folder> <copy of a memory folder> <prompt file written by mind_trial.py --prompt-out>
Next to that prompt file it expects measured-thought-prompts.json (mind_trial.py --thought --prompts-out) and
round2-prompt-hashes.txt (the fingerprints taken when his thoughts were measured)."""
import hashlib
import json
import queue
import sys
import time
from pathlib import Path

dev, folder, measured = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
sys.path.insert(0, dev)
import eyes  # noqa: E402
import torch  # noqa: E402

checks = []


def check(label, ok):
    checks.append(bool(ok))
    print(("PASS  " if ok else "FAIL  ") + label)


before = json.loads((folder / "things.json").read_text(encoding="utf-8"))
m = eyes.Memory(torch.device("cuda"), folder, 384)
m.save()
after = json.loads((folder / "things.json").read_text(encoding="utf-8"))
# (Until 2026-12-08 this also wanted no name to hold a question yet. His real memory has held questions since he first
# ran on the camera that day, and "unchanged" already says that loading and saving add none, and no thought either.)
check(f"his existing memory ({len(m.things)} things, {len(m.concepts)} names) loads and saves unchanged",
      before["things"] == after["things"] and before.get("concepts", []) == after["concepts"])
# Questions of his own that still wait are set aside in this copy: with three waiting he asks nothing new, and the checks
# below would depend on what he happened to ask on the camera (seen on 2026-12-29).
for concept in m.concepts.values():
    for question in concept.get("questions", []):
        question["state"] = "skipped" if question["state"] == "open" else question["state"]

ids = sorted(m.things)
a, b, c, d, e, f = ids[:6]
now = time.time()
page = lambda name: (folder / "pages" / f"{name}.md").read_text(encoding="utf-8")
diary = lambda: [json.loads(line) for line in (folder / "diary.jsonl").read_text(encoding="utf-8").splitlines()]

# -- what is stored -------------------------------------------------------------
m.tell(a, "mug", "", "Tester", now)
mug = m.concepts[m.things[a]["concept"]]
first = 'What should I know about "mug"?'
check("he asks about a name", m.ask(mug["id"], first, None, now + 1) and mug["questions"] == [{"t": now + 1, "q": first, "state": "open"}]
      and diary()[-1]["event"] == "asked" and diary()[-1]["question"] == first)
check("only one question waits per name", m.ask(mug["id"], "Another one?", None, now + 2) is False and len(mug["questions"]) == 1)
m.save()
check("the waiting question is on the page", "## What he wants to know\n\n- " + first in page("mug"))
sig = m.signature(mug)
check("an answer is kept as something he was told, with the question", m.answer(mug["id"], " It is my\ncoffee mug. ", "Tester", now + 3)
      and mug["questions"][0]["state"] == "answered"
      and mug["told"][-1] == {"t": now + 3, "by": "Tester", "q": first, "text": "It is my coffee mug."}
      and diary()[-1]["event"] == "answered")
check("the page shows the answer with its question, and no waiting question",
      f"he asked: {first} Tester answered: It is my coffee mug." in page("mug") and "What he wants to know" not in page("mug"))
check("the page says he has no thought about it yet","## What he thinks\n\nNothing yet." in page("mug"))
check("the answer changed what he knows, so a question written before it is dropped",
      m.signature(mug) != sig and m.ask(mug["id"], "A late question?", sig, now + 4) is False)
check("a question written from what he knows now is taken", m.ask(mug["id"], "What color is the mug?", m.signature(mug), now + 5))
told = len(mug["told"])
check("no answer sets the question aside", m.answer(mug["id"], "  ", "Tester", now + 6) and mug["questions"][1]["state"] == "skipped"
      and len(mug["told"]) == told and diary()[-1]["event"] == "skipped_question")
check("nothing waiting, nothing to answer", m.answer(mug["id"], "x", "Tester", now + 7) is False)
check("an unknown name is refused", m.ask(999999, "x?", None, now) is False and m.answer(999999, "x", "T", now) is False)

m.ask(mug["id"], "Where is the mug kept?", None, now + 8)
m.tell(a, "coffee mug", "", "Tester", now + 9)
check("a better name drops the question that was waiting, and keeps the rest",
      mug["name"] == "coffee mug" and [q["state"] for q in mug["questions"]] == ["answered", "skipped"])

m.guided(b, "cat", "cat", "a tabby cat", 0.93, now + 10)
cat = m.concepts[m.things[b]["concept"]]
check("he does not ask about a name only the guide model has given", cat.get("guide_only") and m.ask(cat["id"], "x?", None, now) is False)

m.tell(c, "cup", "", "Tester", now + 11)
cup = m.concepts[m.things[c]["concept"]]
m.tell(a, "cup", "", "Tester", now + 12)                 # the last thing under "coffee mug" moves to "cup"
check("joining two names carries the answers over, with their questions",
      mug["id"] not in m.concepts and any(e.get("q") == first for e in cup["told"]) and first in eyes.Mind._asked(cup))

# -- when he asks ---------------------------------------------------------------
eyes.MIND_REST_SECONDS = 10.0
answers = queue.Queue()
mind = eyes.Mind(None, answers)                          # no language model
m.tell(d, "lamp", "", "Tester", now + 13)
lamp = m.concepts[m.things[d]["concept"]]
t = now + 100
mind.wonder(m, [d, b], t, 1)
check("with nothing but a name he asks his set first question, model or not",
      [q["q"] for q in lamp.get("questions", [])] == ['What should I know about "lamp"?'] and "questions" not in cat)
mind.wonder(m, [d, b, c], t + 2, 1)
check("he rests between questions", not any(q["state"] == "open" for q in cup.get("questions", [])))
m.answer(lamp["id"], "", "Tester", t + 3)
mind.wonder(m, [d], t + 20, 1)
check("a skipped first question with nothing else to go on is the end of it", len(lamp["questions"]) == 1)
mind.wonder(m, [c], t + 40, 1)
check("without the language model he asks nothing about a name he has been told about", "questions" not in cup or
      not any(q["state"] == "open" for q in cup["questions"]))

mind.state = "ready"                                     # as if the language model were loaded (nothing reads the queue here)
mind.pondered = 1e18                                     # these checks are about his questions: no thought is due
mind.checked = 0
m.things[c]["guess"] = {"name": "cup", "line": "woman in red jacket holding a white cup", "sure": 0.7}
m.things[a]["guess"] = {"name": "mug", "line": "a white mug on a wooden desk", "sure": 0.9}
mind.wonder(m, [c, d], t + 60, 7)
job = mind.jobs.get_nowait() if not mind.jobs.empty() else None
check("with the language model, what he was told goes to it as a job", job is not None and job[:2] == ("ask", cup["id"]) and job[6] == 7 and mind.busy)
notes = job[4] if job else ""
print("      the notes sent:\n" + "\n".join("      | " + line for line in notes.splitlines()))
check("a description that mentions a person is left out, another is kept", "woman" not in notes and "a white mug on a wooden desk" in notes)
check("the notes list what he already asked", "Questions I have already asked" in notes and first.replace(chr(34), chr(39)) in notes)
mind.wonder(m, [c, d], t + 80, 7)
check("while the model is writing he sends it nothing more", mind.jobs.empty())
mind.took(eyes.Wondering(cup["id"], job[2], "Is the cup ever washed?", 6), m, 7, t + 81)
check("a question written before he forgot everything is dropped", not any(q["state"] == "open" for q in cup.get("questions", [])) and not mind.busy)
mind.took(eyes.Wondering(cup["id"], job[2], "", 7), m, 7, t + 82)
mind.checked = 0
mind.wonder(m, [c], t + 100, 7)
check("when the model finds no usable question he waits until he knows more", mind.jobs.empty())
m.tell(c, "", "I drink tea from it in the afternoon.", "Tester", t + 101)
mind.checked = 0
mind.wonder(m, [c], t + 102, 7)
job = mind.jobs.get_nowait() if not mind.jobs.empty() else None
check("once he is told more he tries again", job is not None)
mind.took(eyes.Wondering(cup["id"], job[2], "Is the cup ever washed?", 7), m, 7, t + 103)
check("a usable question is asked", cup["questions"][-1] == {"t": t + 103, "q": "Is the cup ever washed?", "state": "open"})

m.things[e]["guess"] = {"name": "person", "line": "a tall figure in a striped shirt", "sure": 0.7}
m.tell(e, "Dana", "She is my colleague.", "Tester", t + 104)
dana = m.concepts[m.things[e]["concept"]]
mind.checked, mind.asked, mind.busy = 0, 0, False
mind.wonder(m, [e], t + 200, 7)
job = mind.jobs.get_nowait() if not mind.jobs.empty() else None
check("for a thing the guide model called a person, no description reaches the language model",
      job is not None and job[1] == dana["id"] and "striped" not in job[4] and "It described" not in job[4])
mind.busy = False

# limits
eyes.MIND_REST_SECONDS = 0.0
names = {}
for i, thing_id in enumerate(ids[6:12]):
    m.tell(thing_id, f"thing{i}", "", "Tester", t + 300 + i)
    names[thing_id] = m.concepts[m.things[thing_id]["concept"]]
quiet = eyes.Mind(None, answers)
for i in range(12):
    quiet.wonder(m, list(names), t + 400 + 2 * i, 7)
waiting = sum(1 for cpt in m.concepts.values() if any(q["state"] == "open" for q in cpt.get("questions", [])))
check(f"he never leaves more than {eyes.MIND_OPEN_AT_ONCE} questions waiting (now {waiting})", waiting == eyes.MIND_OPEN_AT_ONCE)

one = names[ids[6]]
one["questions"] = []
ready = eyes.Mind(None, answers)
ready.state = "ready"
ready.pondered = 1e18
for cpt in m.concepts.values():                          # clear the board
    for q in cpt.get("questions", []):
        if q["state"] == "open":
            q["state"] = "skipped"
m.tell(ids[6], "", "It is a thing.", "Tester", t + 500)
rounds = 0
for i in range(12):
    ready.checked = 0
    ready.wonder(m, [ids[6]], t + 600 + 2 * i, 7)
    if not ready.jobs.empty():
        job = ready.jobs.get_nowait()
        ready.took(eyes.Wondering(one["id"], job[2], f"Question number {i} about it?", 7), m, 7, t + 601 + 2 * i)
        m.answer(one["id"], "", "Tester", t + 601.5 + 2 * i)
        rounds += 1
check(f"he stops after {eyes.MIND_PER_NAME} questions about one name (asked {len(one['questions'])})",
      len(one["questions"]) == eyes.MIND_PER_NAME and rounds == eyes.MIND_PER_NAME)

# -- what he turns away ---------------------------------------------------------
usable = eyes.Mind._usable
check("a question that takes the guide's 'I' for his own is turned away",
      not usable("Where does the mug go when I am not drinking from it?", [], "mug") and usable("Does my guide use the same mug every morning?", [], "mug"))
check("a question he has all but asked before is turned away",
      not usable("What is the window for?", ["What is it for?"], "window") and not usable("What is behind the window?", ["What is behind it?"], "window")
      and usable("What color is the window?", ["What is it for?", "What is behind it?"], "window")
      and not usable("What is the car like when parked?", ["What does this car look like when parked?"], "car")
      and usable("Is there anything else behind the window?", ["What is behind it?"], "window") and not usable("What is it?", [], "mug"))
check("the guard catches the mix-ups seen in testing", eyes.slips("My guide told me this is my mug. I drink from it every morning.")
      and eyes.slips("Bilal is my guide's name.") and eyes.slips("We plan the week on it.")
      and not eyes.slips("Dana is my guide's colleague. She sits at the next desk.") and not eyes.slips("I asked what it is for. My guide told me."))

# -- his thoughts -----------------------------------------------------------------
swap = eyes.about_guide
check("a guide's 'I', 'my' and 'we' are said back about the guide before the language model sees them",
      swap("my phone, dont touch it") == "My guide's phone, dont touch it"
      and swap("It is the lamp on my desk. I switch it on.") == "It is the lamp on my guide's desk. My guide switch it on."
      and swap("we eat lunch here, our fridge is full") == "My guide and others eat lunch here, my guide and others' fridge is full"
      and swap("mine") == "My guide's" and swap("give it to me") == "give it to my guide"
      and swap("I’m here and I'd stay") == "My guide is here and my guide would stay")
check("words that only look like them are left alone",
      swap("We were ill. The id is on it.") == "My guide and others were ill. The id is on it."
      and swap("Sam's summit menu, it's fine") == "Sam's summit menu, it's fine")

m3_folder = folder.parent / (folder.name + "-thoughts")
m3 = eyes.Memory(torch.device("cuda"), m3_folder, 384)
for i in range(1, 9):
    m3.things[i] = {"id": i, "first_seen": now - 86400, "last_seen": now, "times_seen": 6, "prints": 10, "seconds": 840.0}
page3 = lambda name: (m3_folder / "pages" / f"{name}.md").read_text(encoding="utf-8")
diary3 = lambda: [json.loads(line) for line in (m3_folder / "diary.jsonl").read_text(encoding="utf-8").splitlines()]
stale = lambda: json.loads(m3.snapshot())["stale"]
m3.tell(1, "kettle", "", "Tester", now - 90)                        # a name and nothing more
m3.guided(2, "plant", "plant", "a green plant", 0.95, now - 80)     # only the guide model's word
m3.tell(3, "stapler", "my stapler, dont move it", "Tester", now - 70)
kettle, plant, stapler = (m3.concepts[m3.things[i]["concept"]] for i in (1, 2, 3))
eyes.MIND_REST_SECONDS = 45.0
th = eyes.Mind(None, queue.Queue())
th.state = "ready"
tt = now + 1000


def next_job(at):
    """One look at the given time, and the job it sent to the language model, if any."""
    th.checked = 0
    th.wonder(m3, [], at, 3)                                         # nothing is in view
    return th.jobs.get_nowait() if not th.jobs.empty() else None


th.asked = tt                                                        # he has just asked something: his questions rest
job = next_job(tt + 1)
check("what a person told him about a name goes to the language model for a thought, in view or not, while his questions rest",
      job is not None and job[:2] == ("think", stapler["id"]) and job[2] == m3.basis(stapler) and job[5] == 3 and th.busy)
print("      the notes sent:\n" + "\n".join("      | " + line for line in (job[4] if job else "").splitlines()))
check("the notes hold the name and the person's words with 'my' swapped, and nothing he saw or the guide model said",
      job is not None and job[4] == 'Notes about "stapler"\n\nWhat my guide said:\n- My guide named it "stapler".\n'
                                    '- My guide said: "My guide\'s stapler, dont move it"')
check("while the model is writing he sends it nothing more", next_job(tt + 3) is None)
th.took(eyes.Thinking(stapler["id"], job[2], "The stapler is old.", 2), m3, 3, tt + 4)
check("a thought written before he forgot everything is dropped", "thought" not in stapler and not th.busy)
job = next_job(tt + 6)
first_thought = "The stapler is my guide's. My guide told me not to move it."
th.took(eyes.Thinking(stapler["id"], job[2], first_thought, 3), m3, 3, tt + 7)
check("a thought is kept with the time and with what it was written from",
      stapler.get("thought") == {"t": tt + 7, "text": first_thought, "about": m3.basis(stapler)}
      and diary3()[-1]["event"] == "thought" and diary3()[-1]["name"] == "stapler" and diary3()[-1]["text"] == first_thought)
m3.save()
check("the page shows it and when it was written",
      f"## What he thinks\n\n{first_thought}\n\n*Written " in page3("stapler") and "before the last thing" not in page3("stapler"))
check("the viewer is told the thought is up to date", stale() == [])
check("with nothing new told he thinks nothing more, and never about a bare name or a name only the guide model gave",
      next_job(tt + 20) is None and "thought" not in kettle and "thought" not in plant)
check("a thought about a bare name, a name only the guide model gave, or no name at all is refused",
      m3.think(kettle["id"], "It is a kettle.", m3.basis(kettle), tt) is False
      and m3.think(plant["id"], "It is a plant.", m3.basis(plant), tt) is False and m3.think(999, "x", "y", tt) is False)

old = m3.basis(stapler)
m3.tell(3, "", "It is red.", "Tester", tt + 30)
check("told more, his older thought stays and is marked as older",
      stapler["thought"]["text"] == first_thought and "before the last thing he was told" in page3("stapler") and stale() == [stapler["id"]])
check("a thought written from what he knew before is not kept", m3.think(stapler["id"], "A late thought.", old, tt + 31) is False)
job = next_job(tt + 32)
check("and he thinks again from what he knows now",
      job is not None and job[1] == stapler["id"] and job[2] == m3.basis(stapler) != old and '- My guide said: "It is red."' in job[4])
th.took(eyes.Thinking(stapler["id"], job[2], "", 3), m3, 3, tt + 33)
check("when the model writes nothing he can keep, the older thought stays and he waits until he is told more",
      next_job(tt + 40) is None and stapler["thought"]["t"] == tt + 7)
m3.tell(3, "", "Bilal borrows it.", "Tester", tt + 41)
job = next_job(tt + 42)
check("once he is told more he tries again", job is not None and job[1] == stapler["id"])
th.took(eyes.Thinking(stapler["id"], job[2], "The stapler is my guide's and it is red. Bilal borrows it.", 3), m3, 3, tt + 43)
check("the new thought replaces the older one", stapler["thought"]["t"] == tt + 43 and stale() == [])
m3.tell(3, "", "It jams.", "Tester", tt + 44)
rested = next_job(tt + 45) is None
job = next_job(tt + 49)
check(f"he rests {eyes.MIND_THOUGHT_REST:g} seconds between two thoughts", rested and job is not None)
th.took(eyes.Thinking(stapler["id"], job[2], "A thought about the stapler.", 3), m3, 3, tt + 50)

# the limits on his questions must not hold his thoughts up
for i, name in ((4, "fan"), (5, "clock"), (6, "bag")):
    m3.tell(i, name, "", "Tester", tt + 60 + i)
    m3.ask(m3.concepts[m3.things[i]["concept"]]["id"], f'What should I know about "{name}"?', None, tt + 61 + i)
fan, clock, bag = (m3.concepts[m3.things[i]["concept"]] for i in (4, 5, 6))
stapler["questions"] = [{"t": tt, "q": f"Question {i}?", "state": "skipped"} for i in range(eyes.MIND_PER_NAME)]
m3.tell(3, "", "It is kept in the drawer.", "Tester", tt + 70)
th.asked = tt + 70
job = next_job(tt + 71)
check(f"with {eyes.MIND_OPEN_AT_ONCE} questions waiting, {eyes.MIND_PER_NAME} already asked about the name and his questions resting, he still thinks about what he is told",
      job is not None and job[:2] == ("think", stapler["id"]))
th.took(eyes.Thinking(stapler["id"], job[2], "The stapler is kept in the drawer.", 3), m3, 3, tt + 72)

m3.tell(4, "", "It is loud.", "Tester", tt + 80)
m3.tell(5, "", "its 10 minutes fast", "Tester", tt + 81)
job = next_job(tt + 82)
check("of two names he was told about, the one told about last is thought about first", job is not None and job[1] == clock["id"])
th.took(eyes.Thinking(clock["id"], job[2], "The clock is 10 minutes fast.", 3), m3, 3, tt + 83)
job = next_job(tt + 90)
th.took(eyes.Thinking(fan["id"], job[2], "The fan is loud.", 3), m3, 3, tt + 91)
check("then the other", fan.get("thought", {}).get("text") == "The fan is loud." and clock.get("thought", {}).get("text") == "The clock is 10 minutes fast.")

for i in range(8):
    m3.tell(6, "", f"Fact number {i}.", "Tester", tt + 100 + i)
job = next_job(tt + 110)
check(f"a thought rests on the last {eyes.MIND_THOUGHT_ENTRIES} things he was told, in the order they were told",
      job is not None and job[1] == bag["id"] and "Fact number 1." not in job[4]
      and [line for line in job[4].splitlines() if "Fact" in line] == [f'- My guide said: "Fact number {i}."' for i in range(2, 8)])
th.took(eyes.Thinking(bag["id"], job[2], "A thought about the bag.", 3), m3, 3, tt + 111)
m3.answer(bag["id"], "my laptop and lunch", "Tester", tt + 120)
job = next_job(tt + 121)
check("an answer goes into the notes with his question, and quotes are made safe",
      job is not None and job[4].endswith("- I asked: \"What should I know about 'bag'?\" My guide said: \"My guide's laptop and lunch\""))
th.took(eyes.Thinking(bag["id"], job[2], "The bag holds my guide's laptop and lunch.", 3), m3, 3, tt + 122)

m3.tell(5, "wall clock", "", "Tester", tt + 130)                    # the only thing under "clock" gets a better name
check("a better name drops the thought that used the old name", clock["name"] == "wall clock" and "thought" not in clock)
m3.tell(7, "stapler", "", "Tester", tt + 131)                       # another part of the stapler
check("another part given the same name leaves the thought as it is", "thought" in stapler and stapler["id"] not in stale())
m3.tell(4, "bag", "", "Tester", tt + 132)                           # the last thing under "fan" moves to "bag"
check("joining two names drops the thought, so that he thinks afresh from all he was told",
      fan["id"] not in m3.concepts and "thought" not in bag and any(entry["text"] == "It is loud." for entry in bag["told"]))


class FakeModel:
    """Answers as the language model would, with a set text."""
    def __init__(self, text, reason="stop"):
        self.text, self.reason, self.calls = text, reason, []

    def create_completion(self, prompt, **settings):
        self.calls.append((prompt, settings))
        if self.text is None:
            raise RuntimeError("made to fail by the test")
        return {"choices": [{"text": self.text, "finish_reason": self.reason}]}


def written(text, reason="stop"):
    th.model = FakeModel(text, reason)
    return th._write_thought(1, "basis", "mug", "notes", 3), th.model.calls


got, calls = written(" THOUGHT: The mug is my guide's.\n")
check("a one-line thought is kept, from one try at temperature 0 with the measured text and settings",
      got == eyes.Thinking(1, "basis", "The mug is my guide's.", 3, "mug") and len(calls) == 1 and calls[0][0] == th._think_prompt("mug", "notes")
      and calls[0][1] == {"max_tokens": 80, "temperature": 0.0, "top_p": 0.95, "min_p": 0.0, "repeat_penalty": 1.05,
                          "stop": ["<|im_end|>", "<|im_start|>"]})
check("a thought cut off at the length limit is dropped", written("THOUGHT: The mug is my guide's and it", "length")[0].thought == "")
got, calls = written("THOUGHT: The mug is mine.")
check("a thought that takes the guide's 'my' for his own is dropped, and there is no second try", got.thought == "" and len(calls) == 1)
check("anything but one THOUGHT line is dropped", written("THOUGHT: The mug.\nQUESTION: Whose is it?")[0].thought == ""
      and written("The mug is my guide's.")[0].thought == "" and written("")[0].thought == "")
check("when the model fails he has no thought, and goes on", written(None)[0] == eyes.Thinking(1, "basis", "", 3, "mug"))

m3.forget()
th.reset()
check("forgetting everything forgets his thoughts too", not m3.concepts and not th.unthought and th.pondered == 0)

# -- the text sent to the language model is the text that was measured --------------
m2_folder = folder.parent / (folder.name + "-prompt")
m2 = eyes.Memory(torch.device("cuda"), m2_folder, 384)
day = 86400
for i, (name, note) in enumerate([("mug", "It is my coffee mug. I drink from it every morning."), ("desk", ""), ("keyboard", "")]):
    m2.things[i + 1] = {"id": i + 1, "first_seen": now - day, "last_seen": now, "times_seen": 6, "prints": 10, "seconds": 840.0}
    m2.tell(i + 1, name, note, "Tester", now - 50 + i)
m2.things[1]["guess"] = {"name": "cup", "line": "", "sure": 0.6}
mug2 = m2.concepts[m2.things[1]["concept"]]
m2.ask(mug2["id"], "What is it for?", None, now - 40)
m2.answer(mug2["id"], "For drinking coffee.", "Tester", now - 30)
p = eyes.Mind(None, answers)
here = [m2.concepts[m2.things[i]["concept"]] for i in (1, 2, 3)]
built = p._prompt("mug", p._notes(m2, mug2, here, now))
wanted = measured.read_text(encoding="utf-8")
same = built == wanted
if not same:
    for i, (x, y) in enumerate(zip(built.splitlines(), wanted.splitlines())):
        if x != y:
            print(f"      line {i}: built    {x!r}\n      line {i}: measured {y!r}")
            break
    print(f"      lengths: built {len(built)}, measured {len(wanted)}")
check("the text sent to the language model for a question matches the measured text, character for character", same)

# The same for his thoughts, on every page of the trial: the 16 it was worked out on, the 12 new ones of the two gates,
# the 6 of the shape check, and one made-up page with quotes and a curly apostrophe in it.
rows = json.loads((measured.parent / "measured-thought-prompts.json").read_text(encoding="utf-8"))
marks = {}
for line in (measured.parent / "round2-prompt-hashes.txt").read_text(encoding="utf-8-sig").splitlines():
    if line.strip():
        mark, name = line.split(None, 1)
        marks[name.strip()] = mark
differ, unmarked = [], []
for row in rows:
    known = [(entry[1], entry[2]) if entry[0] == "asked" else ("", entry[1]) for entry in row["entries"]][-eyes.MIND_THOUGHT_ENTRIES:]
    if p._think_prompt(eyes.Mind._quote(row["name"]), eyes.Mind._told(row["name"], known)) != row["prompt"]:
        differ.append(f"{row['set']}: {row['name']}")
    if row["set"] in ("dev", "new") and marks.get(row["name"]) != hashlib.sha256(row["prompt"].encode("utf-8")).hexdigest()[:16]:
        unmarked.append(row["name"])
sets = {label: sum(1 for row in rows if row["set"] == label) for label in ("dev", "new", "shape", "pin")}
check(f"the text sent for a thought matches the trial's, character for character, on all {len(rows)} pages {sets} {differ or ''}",
      not differ and sets == {"dev": 16, "new": 12, "shape": 6, "pin": 1})
check(f"and for the 28 pages fingerprinted right after the gates were run, that text still has the same fingerprint {unmarked or ''}",
      not unmarked and len(marks) == 28)

m.forget()
check("forgetting everything forgets his questions too", not m.concepts)
print(f"\n{sum(checks)} of {len(checks)} checks passed")
