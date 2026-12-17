"""Checks the view into his mind, the switch on talking, and his library's bookkeeping, without the camera or any model.
It also pins the text that would be sent for an answer to the text that was measured (tests\\talk_trial.py).
Usage: mind_view_test.py <build folder> <copy of a memory folder>
The copy is written to and should be thrown away afterwards."""
import contextlib
import hashlib
import http.client
import io
import json
import queue
import sys
import threading
import time
import types
from http.server import ThreadingHTTPServer
from pathlib import Path

dev, folder = sys.argv[1], Path(sys.argv[2])
here = Path(__file__).resolve().parent
sys.path.insert(0, dev)
import eyes  # noqa: E402
import torch  # noqa: E402

sys.path.insert(0, str(here))
import talk_trial  # noqa: E402

checks = []


def check(label, ok):
    checks.append(bool(ok))
    print(("PASS  " if ok else "FAIL  ") + label)


# -- the measured wording for talking is untouched ---------------------------------------------
rows = json.loads((here / "measured-talk-prompts.json").read_text(encoding="utf-8"))
pages = {"dev": talk_trial.DEV, "gate": talk_trial.GATE}
differ = [row["name"] for row in rows if eyes.Mind._talk_prompt(pages[row["set"]][row["name"]]) != row["prompt"]]
mark = hashlib.sha256("".join(row["prompt"] for row in rows).encode("utf-8")).hexdigest()[:16]
check(f"the text sent for an answer matches the measured text on all {len(rows)} pages {differ or ''}",
      not differ and len(rows) == 29 and mark == "f0fc95fb0570fbd0")
check("as shipped, talking is switched off", eyes.TALK is False)
check('what a guide types is turned into his own words ("who am i", "can you see me")',
      eyes.to_inner("who am i") == "who is my guide" and eyes.to_inner("can you see me") == "can I see my guide")

m = eyes.Memory(torch.device("cuda"), folder, 384)
for concept in m.concepts.values():          # a copy of a real memory: its names are taken off, the things stay
    for thing in concept["things"]:
        m.things.get(thing, {}).pop("concept", None)
m.concepts.clear()
ids = sorted(m.things)
a, b, c, d = ids[:4]
now = time.time()
diary = lambda: [json.loads(line) for line in (folder / "diary.jsonl").read_text(encoding="utf-8").splitlines()]
talk_file = folder / "talk.jsonl"
talk_file.unlink(missing_ok=True)
m.talk.clear()

# -- the view into his mind ---------------------------------------------------------------------
out = queue.Queue()
mind = eyes.Mind(None, out)
mind.mark("voice", state="ready")
mind.mark("kept", what="question", name="mug", text="What is it for?")
view = mind.view(m, now)
check("a line in his mind is numbered, timed and handed to the page",
      [line["kind"] for line in view["lines"]] == ["voice", "kept"] and view["last"] == view["lines"][-1]["n"]
      and view["talk"] is False and view["library"] == "none")
check("the page can ask for only the lines it has not seen", [line["kind"] for line in mind.view(m, now, view["lines"][0]["n"])["lines"]] == ["kept"])
for n in range(eyes.MIND_TRACE + 20):
    mind.mark("voice", state="ready")
check(f"only the newest {eyes.MIND_TRACE} lines are kept", len(mind.view(m, now)["lines"]) == eyes.MIND_TRACE)
mind.reset()
check("forgetting clears the view", mind.view(m, now)["lines"] == [] and mind.doing is None)
born = [view["born"], mind.view(m, now)["born"]]
mind.reset()
born.append(mind.view(m, now)["born"])
check("and each time the mark an open page watches changes, so the page clears what it still shows", len(set(born)) == 3)

# -- talking is off: nothing typed to him is taken in ---------------------------------------------
m.tell(a, "mug", "It is my mug.", "Tester", now)
mug = m.concepts[m.things[a]["concept"]]
told_before, basis_before = json.dumps(mug["told"]), m.basis(mug)
mind.state = "ready"
check("with talking switched off, what is typed to him is not taken in",
      mind.hear(eyes.Saying("hello there", "Tester"), m, now) is False and not talk_file.exists()
      and not mind.heard and mind.view(m, now)["lines"] == [])

# -- the talking path itself, switched on only inside this test -----------------------------------
eyes.TALK = True
try:
    check("switched on, he takes in what is said", mind.hear(eyes.Saying("what do you know about the mug", "Tester"), m, now + 1))
    kept = [json.loads(line) for line in talk_file.read_text(encoding="utf-8").splitlines()]
    check("it is kept in a file of its own, with who said it", kept == [{"t": now + 1, "who": "guide", "text": "what do you know about the mug", "by": "Tester"}])
    check("and is no part of what he was told about the name: no thought can rest on it",
          json.dumps(mug["told"]) == told_before and m.basis(mug) == basis_before)
    mind.here, mind.here_at = [a], now + 1
    mind.tick(m, now + 2, 0)
    job = mind.jobs.get_nowait()
    check("between two looks the language model is handed his notes and what was said",
          job[0] == "talk" and job[1]["say"] == "what do you know about the mug" and mind.busy and not mind.heard
          and any(about["name"] == "mug" for about in job[1].get("about", [])))
    lines = mind.view(m, now + 2)["lines"]
    handed = next((line for line in lines if line["kind"] == "handed"), {})
    check("the view shows the notes he was handed, with the guide's words turned into his own",
          [line["kind"] for line in lines] == ["heard", "handed"] and handed.get("what") == "reply"
          and 'in my own words: "what do I know about the mug"' in handed.get("notes", "") and mind.view(m, now + 2)["doing"]["what"] == "reply")
    mind.took(eyes.Said("what do you know about the mug", "My guide told me it is my guide's mug.", 0), m, 0, now + 3)
    kept = [json.loads(line) for line in talk_file.read_text(encoding="utf-8").splitlines()]
    check("his answer is kept and shown", kept[-1] == {"t": now + 3, "who": "him", "text": "My guide told me it is my guide's mug."}
          and mind.view(m, now + 3)["lines"][-1]["kind"] == "said" and not mind.busy and mind.view(m, now + 3)["doing"] is None)
    mind.took(eyes.Said("x", "", 0), m, 0, now + 4)
    last = mind.view(m, now + 4)["lines"][-1]
    check("an answer he cannot keep is shown as lost, and nothing is said in its place",
          (last["kind"], last["what"], last["why"]) == ("lost", "reply", "nothing") and len(talk_file.read_text(encoding="utf-8").splitlines()) == 2)
    mind.took(eyes.Said("x", "Too late.", 5), m, 6, now + 5)
    check("an answer written before he forgot everything is dropped", len(talk_file.read_text(encoding="utf-8").splitlines()) == 2)
    taken = [mind.hear(eyes.Saying(f"line {n}", "Tester"), m, now + 6) for n in range(eyes.TALK_WAITING + 1)]
    check(f"at most {eyes.TALK_WAITING} things said wait for an answer", taken == [True] * eyes.TALK_WAITING + [False])
    silent = eyes.Mind(None, queue.Queue())
    check("with no language model he hears it and shows that he cannot answer",
          silent.hear(eyes.Saying("hello", "Tester"), m, now + 7) and [line["kind"] for line in silent.view(m, now)["lines"]] == ["heard", "lost"])
    again = eyes.Mind(None, queue.Queue())
    again.recall(m)
    old = again.view(m, now)["lines"]
    check("after a restart the earlier talk is shown again, marked as old", len(old) >= 2 and all(line.get("old") for line in old))
finally:
    eyes.TALK = False

# -- his library: what is kept, and what it may not touch ------------------------------------------
page = {"title": "Mug", "wiki": "simple", "text": "A mug is a container for drinking.", "links": ["container", "drinking", "Handle (grip)", "ceramic"]}
basis_before, signature_before = m.basis(mug), m.signature(mug)
check("what he read about a name is kept with the name", m.read(mug["id"], "mug", page, "", now + 10)
      and mug["read"]["title"] == "Mug" and mug["read"]["text"] == page["text"] and mug["read"]["for"] == "mug")
check("his diary says so", diary()[-1]["event"] == "read" and diary()[-1]["name"] == "mug" and diary()[-1]["title"] == "Mug")
check("it is no part of what he was told: his thought and his questions rest on the same as before",
      m.basis(mug) == basis_before and m.signature(mug) == signature_before and json.dumps(mug["told"]) == told_before
      and all("container" not in said for _, said in m.known(mug)))
notes = eyes.Mind(None, queue.Queue())._notes(m, mug, [mug], now)
told = eyes.Mind._told("mug", m.known(mug))
check("and it is in nothing the language model is handed for a question or a thought", "container" not in notes and "container" not in told)
check("a word he met there is kept under the name", m.met(mug["id"], "mug", "container", {"title": "Container", "wiki": "simple", "text": "A container holds things.", "links": []}, now + 11)
      and mug["read"]["met"][0]["name"] == "container" and mug["read"]["tried"] == 1 and diary()[-1].get("from") == "mug")
check("a word with no page, or a page he has read, only counts as tried",
      m.met(mug["id"], "mug", "drinking", None, now + 12) is False and m.met(mug["id"], "mug", "x", {"title": "Mug", "wiki": "simple", "text": "t", "links": []}, now + 13) is False
      and mug["read"]["tried"] == 3 and len(mug["read"]["met"]) == 1)
check("what was read for another name is refused", m.read(mug["id"], "cup", page, "", now + 14) is False and mug["read"]["title"] == "Mug")
m.save()
text = (folder / "pages" / "mug.md").read_text(encoding="utf-8")
check("the name's page shows it apart from what he was told and what he thinks",
      '## What he read about the word\n\nA mug is a container for drinking.\n\n*Simple English Wikipedia, page "Mug".*' in text
      and 'A word he met there, "container": A container holds things.' in text and text.index("## What he was told") < text.index("## What he read"))

# -- his library: what he chooses to read ------------------------------------------------------------
lib = eyes.Library(None, queue.Queue())
check("without a library folder he has none, and looks nothing up", lib.state == "none" and lib.wonder(m, now + 20, 0, None) is None and lib.jobs.empty())
lib.state = "ready"
m.guided(b, "car", "car", "a red car", 0.9, now)
m.things[c].pop("guess", None)               # whatever the guide model made of this thing in the memory that was copied
m.tell(c, "desk", "", "Tester", now)
lib.wonder(m, now + 30, 0, mind)
job = lib.jobs.get_nowait()
check("he looks up a name a person gave him, not one only the guide model gave", job[1:3] == ("desk", ""))
check("one lookup at a time, and not often", lib.wonder(m, now + 31, 0, mind) is None and lib.jobs.empty() and lib.busy)
desk = m.concepts[m.things[c]["concept"]]
mind.reset()
lib.took(eyes.Reading(desk["id"], "desk", "", None, "many", 0), m, 0, now + 32, mind)
seen = mind.view(m, now)["lines"][-1]
check("a word with many meanings is kept as not read, and shown", desk["read"] == {"for": "desk", "t": now + 32, "none": "many"}
      and (seen["kind"], seen["name"], seen["why"]) == ("sought", "desk", "many") and not lib.busy)
lib.wonder(m, now + 40, 0, mind)
job = lib.jobs.get_nowait()
check("then he follows the next word he met on a page he has read", job[1:3] == ("mug", "ceramic"))
lib.took(eyes.Reading(mug["id"], "mug", "ceramic", {"title": "Ceramic", "wiki": "simple", "text": "Ceramic is baked clay.", "links": []}, "", 0), m, 0, now + 41, mind)
seen = mind.view(m, now)["lines"][-1]
check("and that is shown as read on the way", (seen["kind"], seen["name"], seen["from"]) == ("read", "ceramic", "mug") and len(mug["read"]["met"]) == 2)
lib.wonder(m, now + 50, 0, mind)
check(f"he stops at {eyes.LIBRARY_MET} words met for a name", lib.jobs.empty())
m.things[d]["guess"] = {"name": "person", "line": "", "sure": 0.5}
m.tell(d, "Omar", "", "Tester", now)
omar = m.concepts[m.things[d]["concept"]]
lib.wonder(m, now + 60, 0, mind)
seen = mind.view(m, now)["lines"][-1]
check("a name for someone is not looked up at all", lib.jobs.empty() and omar["read"]["none"] == "name" and (seen["kind"], seen["why"]) == ("sought", "name"))
lib.busy = True
lib.took(eyes.Reading(desk["id"], "desk", "", page, "", 3), m, 4, now + 61, mind)
check("what was looked up before he forgot everything is dropped", "text" not in desk["read"] and not lib.busy)

# -- whose name it is: the guide model's look decides whether a name is a word to look up -------------
clock = [now + 70]


def looked(thing, name, guess, asks=1):
    """Names a thing as a person would, with the guide model's guess for it, and gives what he then does about it."""
    m.things[thing]["guess"] = {"name": guess, "line": "", "sure": 0.5} if guess else None
    m.things[thing]["asks"] = asks
    m.tell(thing, name, "", "Tester", clock[0])
    clock[0] += 10
    lib.busy = False
    lib.wonder(m, clock[0], 0, mind)
    concept = m.concepts[m.things[thing]["concept"]]
    job = None if lib.jobs.empty() else lib.jobs.get_nowait()
    why = (concept.get("read") or {}).get("none") if (concept.get("read") or {}).get("for") == eyes.fold(name) else None
    if job:                                  # so the next name gets its turn
        m.read(concept["id"], name, None, "none", clock[0])
    return (job[1] if job else None), why


e, f, g, h = ids[6:10]
check('a face the guide model calls "human face" is someone too', looked(e, "Sara", "human face") == (None, "name"))
check("an animal's own name is not looked up", looked(f, "Tiger", "cat") == (None, "pet")
      and mind.view(m, now)["lines"][-1]["why"] == "pet")
check("but the guide model's own word for the thing is a word", looked(f, "cat", "cat") == ("cat", None))
check("and so is another word for an animal", looked(f, "kitten", "cat") == ("kitten", None))
m.things[g]["guess"], m.things[g]["asks"] = {"name": "person", "line": "", "sure": 0.5}, 1
m.tell(g, "armchair", "", "Tester", clock[0])
check("a chair with someone in it is still a chair, when the guide model calls a part of it so",
      looked(h, "armchair", "armchair") == ("armchair", None))
from library_pilot import LIST_B  # noqa: E402  the names of the English trial: what people call each other and their animals
seen_as = {guess: [looked(e, name, guess) for name in LIST_B] for guess in ("person", "cat", "dog")}
check(f"of the {len(LIST_B)} names people give each other and their animals, none is looked up when the guide model sees "
      "a person or an animal there",
      all(found == (None, "name") for found in seen_as["person"])
      # ("Omar" already goes by a part the guide model calls a person, so there it stays someone's name)
      and all(job is None and why == ("name" if name == "Omar" else "pet")
              for guess in ("cat", "dog") for name, (job, why) in zip(LIST_B, seen_as[guess])))
lib.guide = types.SimpleNamespace(state="ready")
check("a new name waits for the guide model's look at the thing", looked(h, "stool", "", asks=0) == (None, None))
m.things[h]["asks"] = 1
lib.busy, clock[0] = False, clock[0] + 10
lib.wonder(m, clock[0], 0, mind)
check("and is looked up once it has looked", not lib.jobs.empty() and lib.jobs.get_nowait()[1] == "stool")
m.read(m.things[h]["concept"], "stool", None, "none", clock[0])
check("or after a while, if it never does", looked(h, "bench", "", asks=0) == (None, None)
      and (lib.wonder(m, clock[0] + eyes.LIBRARY_WAIT, 0, mind), lib.jobs.get_nowait()[1])[1] == "bench")
m.read(m.things[h]["concept"], "bench", None, "none", clock[0])
lib.guide = None

# -- a guide says the page he read is about something else ----------------------------------------------
check("he read about the mug", "text" in mug["read"])
check("told that the page is not about it, he lets it go with the words he met there",
      m.unread(mug["id"], clock[0]) == "mug" and mug["read"] == {"for": "mug", "t": clock[0], "none": "wrong"}
      and (diary()[-1]["event"], diary()[-1]["name"], diary()[-1]["title"]) == ("unread", "mug", "Mug"))
check("there is nothing to take back twice, or for a name he never read about",
      m.unread(mug["id"], clock[0]) == "" and m.unread(desk["id"], clock[0]) == "" and m.unread(99999, clock[0]) == "")
lib.busy = False
lib.wonder(m, clock[0] + 100, 0, mind)
check("and he does not look the name up again", lib.jobs.empty())
check("it is gone from the name's page", "What he read" not in (folder / "pages" / "mug.md").read_text(encoding="utf-8"))

# -- how he picks the first sentences of a page (the faults found in the reading trials) ----------------
import mwparserfromhell  # noqa: E402
lib.parser = mwparserfromhell
lead = lambda markup: lib._lead(markup)[0]
check("a note set in above the text is not the first sentence",
      lead(":''This article is about the paper kind. For the computer, see [[Laptop]].''\n[[Image:N.jpg|thumb|A notebook]]\n"
           "A '''notebook''' is a collection of sheets of [[paper]], bound as a [[book]]. It can be used to make notes.")
      == "A notebook is a collection of sheets of paper, bound as a book. It can be used to make notes.")
check("a line break inside a paragraph is only a space",
      lead("{{short description|Machine}}\n[[File:W.jpg|thumb|A dispenser]]\nA '''water dispenser''',\nsometimes called a "
           "'''water cooler''', is a [[machine]] that dispenses water. It is often near a kitchen.")
      == "A water dispenser, sometimes called a water cooler, is a machine that dispenses water. It is often near a kitchen.")
check("what trails off into a long list is left out",
      lead("'''Fans''' are a device used for cooling many things down when they are hot. Fans can be:\n"
           "# A machine using an electric motor to rotate vanes in order to move air for cooling.\n# A tool people wave.")
      == "Fans are a device used for cooling many things down when they are hot.")
check("a few short items after a colon are read on as the end of the sentence",
      lead("'''Scissors''' are a [[tool]] used for cutting thin material like:<ref>x</ref>\n* [[paper]]\n* [[cloth]]\n* [[hair]]\n\n"
           "Knives are better than scissors for some uses. Unlike a knife, scissors have two sharp edges.")
      == "Scissors are a tool used for cutting thin material like: paper, cloth, hair.")
check("only the first paragraph is read: when it has no whole sentence he keeps nothing rather than a later one",
      lead("'''Kettles''' are of these kinds and of many more besides, such as:\n\nIn the past, kettles were made of metal. "
           "They were put above the fire.") == "")
check("a name inside a wrapping template is kept, and a sentence with words missing is left out",
      lead("A '''swivel chair''' is a chair that turns on one central leg. It was drawn by the noble "
           "{{ill|Martin Löffelholz|de}} in 1505. The seat of it was fixed {{unknown thing|x}} by a pin.")
      == "A swivel chair is a chair that turns on one central leg. It was drawn by the noble Martin Löffelholz in 1505."
      and lead("A '''swivel chair''' is a chair that turns on one central leg and has a seat. It was drawn by "
               "{{unknown thing|x}} in 1505.") == "A swivel chair is a chair that turns on one central leg and has a seat."
      and lead("A '''swivel chair''' is a chair first drawn by {{unknown thing|x}} in the year 1505. It turns.") == "")
check("brackets with words missing inside go whole, and a doubt mark leaves no gap",
      lead("A '''microphone''', or '''mic''' (both said: {{IPA|[maɪk]}}), turns [[sound]] into a signal.{{cn}} It is used "
           "in telephones.") == "A microphone, or mic, turns sound into a signal. It is used in telephones.")
# the four faults the mini English Wikipedia trials found in the parts the Simple English reader shares (2026-12-14)
check("a short form with dots before a figure does not end the sentence",
      lead("A '''watering can''' is a container used to water plants by hand. It has been in use since at least A.D. 79 "
           "and has since seen many improvements.")
      == "A watering can is a container used to water plants by hand. It has been in use since at least A.D. 79 and has "
         "since seen many improvements.")
check("a full stop inside brackets does not end the sentence",
      lead("The '''Equal Pay Act of 1963''' (Pub. L. 87–30, 75 Stat. 65) is a law of the [[United States]]. It was signed "
           "in June of that year.")
      == "The Equal Pay Act of 1963 (Pub. L. 87–30, 75 Stat. 65) is a law of the United States. It was signed in June of "
         "that year.")
check("a bracket that is never closed does not swallow the full stops after it",
      lead("'''Eltmann''' is a town of 5256 residents (in Haßberge, in [[Bavaria]]. It is on the south bank of the river "
           "Main. It is made up of the town and six villages.")
      == "Eltmann is a town of 5256 residents (in Haßberge, in Bavaria. It is on the south bank of the river Main.")
check("\"no.\" or \"Vol.\" before a figure does not end the sentence, and the word \"no\" still does",
      lead("'''Goftā borūn šodī''' is a ghazal by the Persian poet [[Hafez]]. It is no. 406 in the collection of his poems.")
      == "Goftā borūn šodī is a ghazal by the Persian poet Hafez. It is no. 406 in the collection of his poems."
      and lead("'''Hips''' is a song from the year 2006. It came out in the album Oral Fixation Vol. 2 with other songs.")
      == "Hips is a song from the year 2006. It came out in the album Oral Fixation Vol. 2 with other songs."
      and lead("A '''veto''' is a way to stop a law. The answer of the king was no. Then the law was dropped.")
      == "A veto is a way to stop a law. The answer of the king was no.")
check("\"may also refer to\" after the first sentence does not make an opening a note, and in the first it still does",
      lead("An '''ingredient''' is a substance that forms part of a mixture. The word may also refer to a part of a plan.")
      == "An ingredient is a substance that forms part of a mixture. The word may also refer to a part of a plan."
      and lead("Mercury may also refer to the planet nearest the Sun and to a metal.\n\n'''Mercury''' is a god in Roman "
               "stories. He carries messages for the other gods.")
      == "Mercury is a god in Roman stories. He carries messages for the other gods.")

# -- the question he asks when his library holds nothing ----------------------------------------------
asker = eyes.Mind(None, queue.Queue())
asker.library = lib
m.tell(ids[4], "zorblat", "", "Tester", now)
zorblat = m.concepts[m.things[ids[4]]["concept"]]
asker._wonder(m, [ids[4]], now + 100, 0)
check("he waits with his first question until he has looked the name up", not zorblat.get("questions"))
m.read(zorblat["id"], "zorblat", None, "none", now + 101)
asker._wonder(m, [ids[4]], now + 102, 0)
check("with nothing told and nothing in his library, his first question says so",
      [q["q"] for q in zorblat.get("questions", [])] == ['My library has nothing about "zorblat". What is it?'])
asker2 = eyes.Mind(None, queue.Queue())
m.tell(ids[5], "lamp", "", "Tester", now)
lamp = m.concepts[m.things[ids[5]]["concept"]]
asker2._wonder(m, [ids[5]], now + 103, 0)
check("without a library he asks his usual first question at once", [q["q"] for q in lamp.get("questions", [])] == ['What should I know about "lamp"?'])
gaps = asker.view(m, now)["gaps"]
check(f"what he does not know yet is counted from his memory: {gaps}",
      set(gaps["waiting"]) == {"zorblat", "lamp"} and "desk" in gaps["nothing"] and "mug" not in gaps["nothing"]
      and gaps["many"] == ["desk"] and gaps["guessed"] == 1)


# -- a failure in any of this never stops his eyes -----------------------------------------------------
class BrokenMemory:
    def __getattr__(self, name):
        raise RuntimeError(f"memory.{name} is broken")


said, raised = io.StringIO(), None
with contextlib.redirect_stdout(said):
    try:
        lib.asked = 0.0
        lib.wonder(BrokenMemory(), now + 200, 0, None)
        lib.wonder(BrokenMemory(), now + 300, 0, None)
        lib.took(eyes.Reading(1, "x", "", page, "", 0), BrokenMemory(), 0, now, None)
        eyes.TALK = True
        mind.heard.append("hello")
        mind.busy = False
        mind.tick(BrokenMemory(), now + 200, 0)
    except Exception as error:  # noqa: BLE001
        raised = error
    finally:
        eyes.TALK = False
lines = [line for line in said.getvalue().splitlines() if line.strip()]
check(f"a broken memory stops neither his reading nor his answering ({raised!r}), and each says so once: {lines}",
      raised is None and sum("library" in line for line in lines) == 1 and sum("inner voice" in line for line in lines) == 1)

# -- the page's addresses --------------------------------------------------------------------------------
hub = eyes.Hub()
hub.memory, hub.mind = m, mind
port = 8768
server = ThreadingHTTPServer(("127.0.0.1", port), eyes.make_handler(hub, port))
threading.Thread(target=server.serve_forever, daemon=True).start()


def call(method, path, body=None, host=None, origin="same"):
    headers = {"Host": host or f"127.0.0.1:{port}"}
    if origin:
        headers["Origin"] = f"http://127.0.0.1:{port}" if origin == "same" else origin
    if body is not None:
        headers["Content-Type"] = "application/json"
    for attempt in range(4):
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        try:
            conn.request(method, path, body=json.dumps(body).encode() if body is not None else None, headers=headers)
            response = conn.getresponse()
            return response.status, response.read().decode("utf-8", "replace")
        except (ConnectionAbortedError, ConnectionResetError):
            # a request he refuses is closed without being read to its end, and Windows now and then reports that
            # as a broken line before the refusal has been read: ask again
            if attempt == 3:
                raise
        finally:
            conn.close()


status, text = call("GET", "/mind?after=0", origin=None)
check("the page can read his mind", status == 200 and json.loads(text)["talk"] is False and "lines" in json.loads(text))
check("a page on another site cannot", call("GET", "/mind", origin="http://example.com")[0] == 403 and call("GET", "/mind", host="example.com", origin=None)[0] == 403)
before = len(talk_file.read_text(encoding="utf-8").splitlines())
check("with talking switched off, the address for it refuses", call("POST", "/say", {"text": "hello", "by": "Tester"})[0] == 403
      and len(talk_file.read_text(encoding="utf-8").splitlines()) == before and hub.told.empty())
check("and refuses another site or a bare request all the same", call("POST", "/say", {"text": "hello"}, origin="http://example.com")[0] == 403
      and call("POST", "/say", {"text": "hello"}, origin=None)[0] == 403)
m.read(mug["id"], "mug", page, "", clock[0])


def between_looks():
    """Stands in for his looking loop, which takes in what the page sends."""
    telling = hub.told.get(timeout=5)
    telling.ok = isinstance(telling, eyes.Unread) and bool(m.unread(telling.concept, clock[0]))
    telling.done.set()


threading.Thread(target=between_looks, daemon=True).start()
status, text = call("POST", "/unread", {"concept": mug["id"]})
check('the button "This is not about it" reaches him from the page', status == 200 and json.loads(text) == {"ok": True}
      and mug["read"].get("none") == "wrong")
check("and not from another site, nor without a name to go by",
      call("POST", "/unread", {"concept": mug["id"]}, origin="http://example.com")[0] == 403
      and call("POST", "/unread", {"nothing": 1})[0] == 400 and hub.told.empty())
server.shutdown()

m.forget()
mind.reset()
check("forgetting everything sets the talk aside with the rest and empties the view",
      not talk_file.exists() and not m.talk and mind.view(m, now)["lines"] == [] and not mind.heard)
print(f"\n{sum(checks)} of {len(checks)} checks passed")
