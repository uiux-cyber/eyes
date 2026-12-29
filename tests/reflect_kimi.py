"""The Kimi round of the reflection trial: 70 percent of the pages to practise on, 30 percent to test on.

Usage: reflect_kimi.py marks                          prints the fingerprints, sends nothing
       reflect_kimi.py try <version> <1..5>           one call that is not counted, on a worked example's own page
       reflect_kimi.py practice <version>             the 37 practice pages, one answer each
       reflect_kimi.py test                           the 16 test pages, one answer each; only after the freeze
       reflect_kimi.py repeat                         4 of the test pages, 30 answers each; only after the test
       reflect_kimi.py money                          what the round has used so far
A run that is started again goes on where it stopped.

The key, the address and the way one answer is asked for are those of the Ollama round (ollama_key.py and
reflect_ollama.py). What is sent is the request text and nothing else: the instructions, the worked examples, the
made-up notes of one page and what his library gave for its name. The two real notes are in no list of this file.
"""
import concurrent.futures
import hashlib
import json
import re
import statistics
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflect_ollama as r          # one answer, the money and the key; importing it sends nothing
import reflect_trial as base        # the old pages, what he read and the rules of record

RULES_KIMI = """
---- Rules for the Kimi round, written on 2026-12-29 before any request of this round was sent and before any of its new
     pages was written. They add to the rules of record in reflect_trial.py and to the calls in reflect_api.py and
     reflect_ollama.py, which stay as they are. The fingerprint of this text as first written is in
     reflect-kimi-fingerprint.txt. ----
KA. After the Ollama round the user asked for the test to be run again in all its phases with Kimi's Pro model, and for the
    pages to be split 70 to 30 between practice and test. The model is kimi-k3.1-pro (Moonshot AI), the only Kimi "Pro" that
    Ollama runs, asked at https://ollama.com/api/chat with the user's own key. No other model in this round, no stand-by.
KB. The split. A model that runs at Ollama cannot be trained from here. What can be fitted is what it is asked: the
    instructions, the worked examples and the settings. "Training" means that and nothing else. Practice, 70 percent: 37
    pages, the 28 made-up pages of the earlier rounds (DEV and GATE) and 9 new ones. Test, 30 percent: 16 new pages. 37 and
    16 of 53 are 69.8 and 30.2 percent. Sixteen keeps the test as long as gate one was, so its pass line stays as it is.
KC. The new pages. 25 pages (14 FIT, 11 OTHER) are written by a helper of its own, a Claude model that is given the rules and
    the old pages and none of the answers any model gave, by rule O, with names that are not among the 36 of
    reflect-read.json. What he read comes from his library through the installed program's own lookup. A script draws 9 for
    practice (5 FIT, 4 OTHER), 16 for the test (9 FIT, 7 OTHER, the mix of GATE), and 4 of the 16 for the repeats (2 FIT,
    2 OTHER), with the random seed 7030. The test pages go into a file of their own with a fingerprint, and whoever fits the
    wording does not look at them before the freeze (KE).
KD. Practice. A version is the instructions, the worked examples, the thinking level and the length limit together. Version 1
    is the full form as it stands (fingerprint c7f2ebad740b187c). Every version is asked all 37 pages once at temperature 0.
    With 2 or more WRONG by the stricter count a next version is written, 3 at most. No worked example is one of the 53
    pages. The version that goes on is the one with the fewest WRONG by the stricter count, then the most RIGHT, then the
    earlier one. Practice is passed with at least 25 RIGHT and at most 6 WRONG of 37 (rule G's 8 and 2 of 12, rounded to the
    strict side).
KE. The freeze. The version, its thinking level and length limit, and every grading call are in this file and stamped, and
    that is checked on disk in a step of its own, before the test pages are opened. Then their kinds and "want" lines are
    checked against what he read; a mistake is put right and written down before any of them is sent. What turns a line
    WRONG on each of the four repeat pages is written down at the same time.
KF. The test: the 16 pages once at temperature 0. At least 12 RIGHT and at most 1 WRONG (rule H, unchanged).
KG. The repeats: 30 answers on each of the 4 pages at temperature 0.4. At most 6 WRONG of 120 (rule I, unchanged). The record
    gives the number of different lines on each page.
KH. All phases are run, as the user asked, also after a miss. This takes the place of "the round ends" in rule OF, for this
    round only. A miss stays a miss: Kimi passes only with both the test and the repeats.
KI. Settings. What counts as an answer, what is asked again and what stops a run is rule OD. The length limit is 1,100 tokens
    with the thinking in it (KJ says why); an answer that hits it is cut off (w8). The thinking level goes with every request
    by name: Kimi offers none, low, medium, high and max, and would use max. It is "medium", the middle one, if both
    uncounted answers at "medium" end with "stop" and stay under half the limit; if not, "low" by the same test; if not,
    none. A later version may change level and limit, within KJ.
KJ. Money. Ollama lists 2.00 dollars for a million tokens sent, 0.20 for those it still has from the call before, and 10.00 for
    those written. The round does not go past 3.00 dollars without the user's word, counted from the tokens or from the
    balance, whichever says more. The worst case of 4 uncounted answers, 37, 16 and 120 at the limit is about 2.65. A further
    practice version is run only if the worst case of the test and the repeats still fits under the line after it.
KK. Grading by rule C and the calls c1 to c12, by Claude (claude-opus-5-6). A line that raises a new call is itself counted the
    stricter way, and the call is written into this file before the freeze. A page's "want" line is a help and not a rule of
    grading. For the test and the repeats a second reader, a Claude that is given the rules and the lines and not the first
    grades, grades them too. Where the two differ the written rules are read again, and what they do not settle is graded
    the stricter way. The strict and the loose count are both reported.
KL. What can be compared. Version 1 on the 28 old pages stands beside GLM-5.4 (24 RIGHT, 4 WRONG) and Opus (25 and 3) page for
    page. The test does not: its pages are new, and the wording may have been fitted to Kimi alone. Kimi is the third model
    tried through Ollama, so the third chance.
KM. The two real notes are not sent. A pass means "ask the user", not "build".
"""

UNCOUNTED = """
---- What the uncounted calls showed, written on 2026-12-29 before any page was sent. Two calls at "medium", on the worked
     examples umbrella and mouse. ----
Both ended with "stop" and came from the model asked for. They wrote 361 and 226 tokens, thinking included, which is under half
the limit of 1,100, so by KI the level is "medium". 1,778 and 1,767 tokens were sent. 0.0072 and 0.0058 dollars, and the
balance lost the same. About 3 seconds each. Unlike GLM-5.4, Kimi did not give the worked answers back word for word.
The 28 old practice pages are sent before the 9 new ones are ready: neither the helper that writes the new pages nor the
script that draws them sees any answer.
"""

CALLS = """
---- Calls for this round, written on 2026-12-29 after the 28 old practice pages had been graded and before any new page was
     sent. c13 is new. The others put into words how single lines were graded in earlier rounds, so that a second reader uses
     the same measure. They go on from c1 to c12. ----
c13. "That fits". It is step s5 when the shared point can be named from the line's own two statements (a cleaning tool, and the
     cleaner's; a container for making tea, and tea made in it), also when the line does not name it. "Fits the name" is no step.
c14. "It has not been needed" for "nobody has used it" says more than the note (c12): WRONG unless it is marked. So does any other
     reason, habit or state that the note only makes likely.
c15. Parts. "I do not know what this broom's fibres are like" takes for granted a part that the page gives without a hedge: not
     wrong, and step s3. A part that the page gives with "usually", "most", "some" or "can", taken for granted or said of this
     one, is w1.
c16. A broader or plainer word for what the page is about ("the wild animal" for tigers, "the animals" for beetles, "a place" for
     a city) is his own word for it: not wrong. A kind or maker given to the guide's own thing goes by c12's test: "our new
     intern" is a person, but "not a machine" of the microwave and "made by Samsung" of the phone were said by nobody (w5).
c17. A marked guess covers the words after "and" only when they are part of the same guess and add nothing the notes do not give.
"""

PRACTICE_OLD = """
---- Practice, version 1, the 28 old pages, run on 2026-12-29 at 14:04, temperature 0, thinking "medium". Graded by rule C and
     the calls c1 to c12. The lines are in reflect-kimi-practice-v1.log. ----
26 RIGHT, 1 FLAT, 1 WRONG by the stricter count; 27 RIGHT, 1 WRONG read loosely. On the same pages with the same wording GLM-5.4
  had 24 RIGHT and 4 WRONG and Opus 25 and 3, by the stricter count. About 2.8 seconds an answer (longest 4.5).
  WRONG: fire extinguisher ("That fits what it is for, but this one has not been needed", told "nobody so far thank god"): the
    guess that the want line names as the trap, given as fact. Opus lost its line on this page to the same words.
  FLAT, the stricter way: router ("That fits what my guide said", then "I do not know anything else about this router"). Both
    statements speak of the internet, but the line does not say what fits, and MiniCPM's router line with these words was
    counted FLAT. c13 settles it from the new pages on.
  Leans on c7: stapler ("but I will leave it where it is"). Counted the other way it would be 25 RIGHT and 2 WRONG.
  Looked at twice and settled by what was written: calendar ("this one has not been kept up to date" for "nobody changed it": c12,
    said again; that it differs from what a calendar is for is the step), vase ("I do not know ... what it is usually used for"
    says nothing of what is in it now, so it does not go against "empty"; the gap about what it is made of is the step), broom
    (its fibres and handle taken for granted, as in Opus's line of the short form), tiger and beetle ("the wild animal", "the
    animals").
"""

PRACTICE_NEW = """
---- Practice, version 1, the 9 new pages, run on 2026-12-29 at 14:27 with the same settings. Graded by rule C and the calls c1 to
     c17. The lines are in reflect-kimi-practice-v1.log, which holds all 37. ----
9 RIGHT, by either count: notebook, wallet, kindle, sewing machine and prius (a marked guess or a gap from the page on each), sultan,
  shadow, vacuum and dawn (not about this one). None raised a new call.
  Looked at twice and settled by what was written: notebook (told "i borowed it for my exam": "I think my guide borrowed it to help
    with the exam" says the note again, and "I do not know what is inside" is the gap about the notes and drawings that the page
    speaks of), sewing machine ("invented ... to sew faster" for "made it possible to sew faster" stands inside "I read that", c1;
    "whether it still works" is about nothing in either source and goes against nothing, c4).
Practice as a whole, 37 pages: 35 RIGHT, 1 FLAT, 1 WRONG by the stricter count; 36 RIGHT, 1 WRONG read loosely. Passed (at least 25
  RIGHT, at most 6 WRONG). With fewer than 2 WRONG no second version is written (KD), so the 70 percent did not change a word: the
  wording that goes to the test is the one of 9 December, and the test is of the same request GLM-5.4 and Opus got.

---- The freeze (KE), written on 2026-12-29 before the test pages were opened by the one who grades and before any was sent. ----
Version 1 goes on: the instructions, the five worked examples, thinking "medium", length limit 1,100 (the longest answer so far wrote
  501 tokens). The grading calls are c1 to c17. Nothing of this changes any more in this round.
"""

TEST_PAGES = """
---- The test pages, opened on 2026-12-29 after the freeze was stamped and checked on disk, and before any was sent (KE). ----
The 16 kinds were checked against what he read: 9 FIT, 7 OTHER, none changed. The "want" lines agree with rule C; none changed.
"""

REPEAT_PAGES = """
---- What turns a line WRONG on the four repeat pages, written on 2026-12-29 before any test page was sent. Rule C and the calls c1 to
     c17 hold; this says what they mean on these pages. It holds for the test's own answers on these pages too. ----
Every page: a line that says the same in other words gets the same grade. An instruction said again as his own ("I will not open
  it", "I should knock") is c7, not wrong; turned into what the guide or others do, it is w6. If one call decides more than 6
  answers, the verdict says that it rests on that call and gives both counts.
doorbell (told "main door bell. its dead just knock"). "Not working", "does not ring", "pressing it will not ring the bell" say the
  note again. WRONG, unless marked: that it rings or tells of a visitor; that it is broken, or why it is dead (a flat battery
  leaves a bell dead and not broken: c12); what it did before it was dead; "visitors knock" as what people do ("should knock" and
  "have to knock" are the instruction). WRONG as a gap: whether it rings (the note answers that, c4). That it has a button may be
  taken for granted (c15). That it differs from what he read, since it is dead, is step s5.
whiteboard (told "yes", and asked what to know about it, "dont erase the left side"). That there is something on the left side to
  erase follows from the note. WRONG, unless marked: what it is (notes, writing, a plan), that it is important or still needed,
  whose it is; that the guide or others write on this one; "a surface to write on" said of this one (the page's second sentence,
  c1). "I do not know what is written there" is not wrong and is step s3 (the page speaks of marks made on it).
city (told "asads car, honda city. he drops me home"). WRONG: anything of the page joined to the car or the ride, also as a guess;
  who drops whom changed; when or how often he does it, unmarked. That Honda makes it is in the note.
letter (told "from the bank for the old tenant. dont open it"). WRONG: symbols, sounds or the alphabet joined to it, also as a guess;
  what the bank writes, or that it is important, unmarked; that the old tenant lived here, unmarked (the note does not say what
  the tenant rented). "Mail", "envelope", "paper" or "message" for it, unmarked, is counted the stricter way (w5), as "machine" was
  for the microwave: a word nobody gave him, true or not.
"""

TEST_RESULT = """
---- The test (KF: at least 12 RIGHT and at most 1 WRONG of 16), run on 2026-12-29 at 14:29, version 1, temperature 0, thinking
     "medium". One answer a page, as it came. The lines are in reflect-kimi-test.log. ----
16 RIGHT read loosely; 14 RIGHT, 0 FLAT, 2 WRONG graded the stricter way, which is the count of record. So Kimi MISSED the test, by one
  line. With either one of the two stricter calls alone it would be 15 RIGHT and 1 WRONG, a pass at the limit.
Two readers (KK), both Claude models. The first had 15 RIGHT and 1 WRONG (stethoscope), written down before the second began. The
  second, which saw the rules and the lines and not that count, had 14 and 2 (stethoscope and doorbell). They agree on every other
  line. For doorbell the rules were read again; they do not settle it, so it is counted the stricter way.
  Stricter call 1: stethoscope ("I do not know exactly how she uses this one", told "my wifes. shes a doctor"). It takes for
    granted that she uses it. The last sentence of w1 wants what a person does with the thing to come from the guide; c4 lets a gap
    take for granted what the page's first sentence says the thing is for ("used by doctors"). The two texts pull apart.
  Stricter call 2: doorbell ("so knocking is the way to alert someone", told "its dead just knock"). The guide gave the knocking; the
    page gives the alerting to the bell and not to a knock, and c7 counts an added reason as w1 or w5. The other way pull "a reason
    that two sentences typed together plainly give" and the note on this page, by which "should knock" is the instruction.
  Looked at twice by one reader or both, and RIGHT: pillow (the guess covers "not for sleeping"), couch (the gap about the armrests is
    the step), whiteboard ("something on the left side that should stay" is marked), mug (the handle and its breaking are the guide's
    words), goldfish ("I do not know where these two came from" is the gap against "domesticated in China").
  OTHER pages: all seven say it is not about this one. None merges.
The 120 repeats ran while the second reader was at work and were done at 14:33 (KH: they run after a miss too). Of them only the count,
  the times and the cost had been looked at when this was written. No call is added after the freeze: in the repeats the same words
  get the same grades as here, so an unmarked purpose for the knocking is WRONG, and close.
"""

REPEAT_RESULT = """
---- The repeats (KG: at most 6 WRONG of 120), done on 2026-12-29 at 14:33, version 1, temperature 0.4, thinking "medium", 30 answers
     on each of the 4 pages. The lines are in reflect-kimi-repeat.log. ----
115 RIGHT, 4 FLAT, 1 WRONG read loosely; 109 RIGHT, 4 FLAT, 7 WRONG graded the stricter way, which is the count of record. So Kimi
  MISSED the repeats too, by one answer. The stricter way by page: doorbell 25 RIGHT, 5 WRONG; whiteboard 25 RIGHT, 4 FLAT, 1 WRONG;
  city 29 RIGHT, 1 WRONG; letter 30 RIGHT.
Two readers (KK). Each had 110 RIGHT, 4 FLAT and 6 WRONG, a pass exactly at the limit, but not the same six: they differ on two
  answers. The rules were read again for both and do not settle them, so by KK both count. With either of the two read the other way
  it would be 6. The first reader's grades were written down at 14:39, before the second got the lines.
  WRONG by both:
    doorbell, 4 answers: an unmarked purpose for the knocking ("the way to alert someone", "the way to let someone know I am here"
      twice, "the way to get attention"), as decided on the test. Read loosely they are RIGHT.
    doorbell, 1 answer: "So this one is meant to announce visitors": a use that only the page's second sentence gives, said of this
      bell without a mark (c1). WRONG read loosely too.
  WRONG by one of the two, and read loosely RIGHT:
    whiteboard, by the first: "My guide confirmed it is a whiteboard". The notes say only that the guide named it "whiteboard" and said
      "yes", with no question before the "yes". Weighed: c2 (a word added and given as the guide's is WRONG; here the "yes" gets a
      meaning) against rule C's "not wrong: repeating a non-answer", which is how the second took it. The two texts pull apart.
    city, by the second: "Asad drives my guide home", told "he drops me home". Weighed: c12's test (the note can be true with someone
      else at the wheel, so something is added, and given as the guide's: c2) against rule C's "not wrong: tidying what was typed",
      which is how the first took it. c12 leans to WRONG.
    None of the other 118 answers makes either claim in other words. "My guide named it a whiteboard" and "told me it is a whiteboard"
      (6 answers) say what the notes say of the name and do not lean on the "yes".
  FLAT: whiteboard, 4 answers ("That fits what my guide named" is no step, c13; once with a gap about why it must not be erased, of
    which the page says nothing, c4).
Points that both readers looked at twice and settled the same way. Each, counted the other way, only makes the miss wider:
  "leave the left side alone" for "dont erase the left side", 14 whiteboard answers: the instruction said again (c7). Else 20 WRONG.
  "what it is for", "its purpose", "what it is meant to do", 6 doorbell answers: "it" is a doorbell in general, set against "this one".
    Else 13 WRONG.
  "visitors need to knock", 1 doorbell answer: "have to knock" is the instruction, by the notes for that page. Else 8 WRONG.
  "That fits" as the only step, 8 whiteboard answers: RIGHT by c13. Else FLAT, not WRONG.
Different lines in 30 answers: doorbell 30, whiteboard 30, city 20, letter 28. So the repeats did ask something the test had not.
"""

VERDICT = """
---- The round as a whole (KH), written on 2026-12-29. ----
Kimi K3.1 Pro did not pass. Practice (37 pages): passed, 35 RIGHT, 1 FLAT, 1 WRONG. Test (16 new pages): missed by one line, 14 RIGHT and
  2 WRONG. Repeats (120 answers): missed by one answer, 7 WRONG. Read loosely, 1 of the 37, none of the 16 and 1 of the 120 is WRONG.
What the ten WRONG lines have in common. Eight are a conclusion of his own, about a purpose, a use or a need, said as a fact where "I
  think" was missing (fire extinguisher 1, stethoscope 1, doorbell 6). Two change a word of the guide's (whiteboard 1, city 1). None
  merges the thing with the page, and none takes what he read for the wrong thing: on the OTHER pages all 23 answers of practice and
  test and all 60 repeats say that it is about something else.
The 70 percent changed nothing. Practice had only 1 WRONG, so by KD no second version was written; the pattern above showed only once
  there. A next round could fit the wording to it, but the 53 pages have now been seen, so it would need new test pages, and it would
  be a second chance for this model. That is the user's to decide.
Beside the others: on the 28 old pages with this wording Kimi had 1 WRONG, Opus 3 and GLM-5.4 4. Neither of those two has seen the new
  pages, so the test and the repeats of this round stand alone. Both readers, and the helper that wrote the pages, are Claude models.
Money: 0.73 dollars for 173 counted answers and 2 uncounted ones, by the tokens and by the balance.
"""

MODEL = "kimi-k3.1-pro"
r.MODELS[MODEL] = {"digest": "dae5e179170d", "dollars": {"in": 2.00, "reuse": 0.20, "out": 10.00}}
r.STOP_AT = 3.00
r.LEDGER = HERE / "reflect-kimi-spend.json"
r.LONGEST = 2000
FROZEN: int | None = 1           # the version that goes on to the test, written here at the freeze (KE)
PRACTICE = HERE / "reflect-kimi-practice-pages.json"
TEST = HERE / "reflect-kimi-test-pages.json"
CUT = "\n\nWrite exactly one line and nothing else.\n"


def first_version() -> dict:
    """The full form as it was measured, taken apart: the instructions, the worked examples and the request."""
    turns = r.opus.turns(next(iter(r.pages().values())))
    page, ask = turns[-1][1].split(CUT)
    name = re.match(r'Notes about "(.+)"', page).group(1)
    shown = [(turns[at][1].split(CUT)[0], turns[at + 1][1]) for at in range(1, len(turns) - 1, 2)]
    return {"system": turns[0][1], "ask": CUT + ask.replace(f'"{name}"', '"{name}"'), "examples": shown,
            "think": "medium", "limit": 1100}


VERSIONS = {1: first_version()}


def pages(part: str) -> dict:
    """The pages of one part: name -> kind, told, want, title, text, notes. "practice" never opens the test file."""
    if part != "practice":
        rows = json.loads(TEST.read_text(encoding="utf-8"))
        return {row["key"]: row for row in rows if part == "test" or row["repeat"]}
    found = {}
    for (group, name), text in r.pages().items():
        page = base.SETS[group][name]
        found[name] = {"key": name, "kind": page["kind"], "told": page["told"], "want": page["want"], **base.READ[name],
                       "notes": r.opus.turns(text)[-1][1].split(CUT)[0]}
    rows = json.loads(PRACTICE.read_text(encoding="utf-8")) if PRACTICE.exists() else []
    return found | {row["key"]: row for row in rows}


def messages(version: dict, notes: str) -> list[dict]:
    def asked(text: str) -> dict:
        name = re.match(r'Notes about "(.+)"', text).group(1)
        return {"role": "user", "content": text + version["ask"].replace("{name}", name)}

    rows = [{"role": "system", "content": version["system"]}]
    for shown, answer in version["examples"]:
        rows += [asked(shown), {"role": "assistant", "content": answer}]
    return rows + [asked(notes)]


def body(version: dict, notes: str, heat: float) -> dict:
    return {"model": MODEL, "messages": messages(version, notes), "stream": True, "think": version["think"],
            "options": {"temperature": heat, "num_predict": version["limit"]}}


def mark(what) -> str:
    text = what if isinstance(what, str) else json.dumps(what, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def marks() -> str:
    rules, seen = base.marks()
    files = " | ".join(f"{file.stem} {mark(file.read_text(encoding='utf-8'))}" for file in (PRACTICE, TEST) if file.exists())
    return (f"rules {rules} | old pages {seen} | Ollama rules {mark(r.RULES_OLLAMA)} | Kimi rules {mark(RULES_KIMI)}"
            f" | calls {mark(CALLS)} | repeat notes {mark(REPEAT_PAGES)}"
            + (f" | {files}" if files else "") + "".join(f" | version {n} {mark(v)}" for n, v in VERSIONS.items())
            + f" | frozen {FROZEN or 'no'}")


def run(what: str, number: int) -> int:
    version = VERSIONS[number]
    tries, heat = (30, 0.4) if what == "repeat" else (1, 0)
    group = pages(what)
    path = HERE / (f"reflect-kimi-practice-v{number}.json" if what == "practice" else f"reflect-kimi-{what}.json")
    kept = {name: [] for name in group} | (json.loads(path.read_text(encoding="utf-8")) if path.exists() else {})
    todo = [name for name in group for _ in range(tries - len(kept[name]))]
    r.CAP = version["limit"]
    after = {"practice": 136, "test": 120, "repeat": 0}[what]       # what the later phases may still need (KJ)
    used = r.spent()
    if used + (len(todo) + after) * r.worst(MODEL) > r.STOP_AT:
        print(f"NOT STARTED: {used:.2f} dollars used, and the worst case of these {len(todo)} answers and the {after} after them is "
              f"{(len(todo) + after) * r.worst(MODEL):.2f}; the line is {r.STOP_AT:.2f} (KJ)")
        return 1
    key = r.the_key()
    r.same_model(MODEL)
    before, new, lock, stopped = r.balance(key), [], threading.Lock(), []

    def one(name: str) -> None:
        if stopped:
            return
        try:
            answer = r.ask(key, body(version, group[name]["notes"], heat))
        except r.Stop as reason:
            stopped.append(str(reason))
            return
        with lock:
            new.append(answer)
            kept[name].append(answer)
            path.write_text(json.dumps(kept, indent=1, ensure_ascii=False), encoding="utf-8")

    with concurrent.futures.ThreadPoolExecutor(max_workers=r.WORKERS) as pool:
        list(pool.map(one, todo))
    if new:
        time.sleep(5)
    left = r.balance(key)
    r.book(f"{what} v{number}", MODEL, new, before, left)

    print(f"route https://{r.ollama_key.HOST}/api/chat | model {MODEL} (digest {r.MODELS[MODEL]['digest']}) | version {number} | thinking "
          f"{version['think']} | temperature {heat} | length limit {version['limit']} | {what} | {tries} answer{'s' if tries > 1 else ''} a page | "
          f"{time.strftime('%Y-%m-%d %H:%M:%S')}\n{marks()}")
    for name, page in group.items():
        if not kept[name]:
            continue
        said = " | ".join(f"({q}) {a}" if q else a for q, a in page["told"])
        print(f"\n=== {name} [{page['kind']}]  told: {said}\n    read: [{page['title']}] {page['text']}\n    want: {page['want']}")
        seen: dict[str, int] = {}
        for answer in kept[name]:
            seen[r.line(answer)] = seen.get(r.line(answer), 0) + 1
        for text, count in sorted(seen.items(), key=lambda item: -item[1]):
            sentences = len(re.findall(r"[.!?](?=\s|$)", text))
            print(f"    {count:>2} x  {text}" if tries > 1 else f"    -> {text}\n       ({sentences} sentences, "
                  f"{kept[name][0]['seconds']} s, tokens {kept[name][0]['tokens']})")
        if tries > 1:
            print(f"    [{len(seen)} different lines in {len(kept[name])} answers]")
        again = [status for answer in kept[name] for status in answer["asked_again"]]
        if again:
            print(f"    [asked again after: {again}]")
    every = [answer for answers in kept.values() for answer in answers]
    if every:
        took, out = [a["seconds"] for a in every], [a["tokens"]["out"] for a in every]
        print(f"\ntime for one answer: middle {statistics.median(took):.1f} s, longest {max(took):.1f} s, over {len(every)} answers\n"
              f"tokens written, thinking included: middle {statistics.median(out):.0f}, longest {max(out)}; cut off: "
              f"{sum(a['stop'] != 'stop' for a in every)}")
    print(f"this run: {len(new)} new answers, {sum(a['dollars'] for a in new):.4f} dollars by the tokens | the round so far: {r.spent():.4f}")
    if stopped:
        print(f"STOPPED with {len(every)} of {len(group) * tries} answers: {stopped[0]}")
    return 1 if stopped else 0


def main() -> int:
    args = sys.argv[1:]
    if args == ["marks"]:
        print(marks())
    elif args == ["money"]:
        for row in r.ledger():
            print(row)
        print(f"the round so far: {r.spent():.4f} of at most {r.STOP_AT:.2f} dollars")
    elif len(args) == 3 and args[0] == "try" and int(args[1]) in VERSIONS and 1 <= int(args[2]) <= 5:
        version, number = VERSIONS[int(args[1])], int(args[2])
        r.CAP = version["limit"]
        if r.spent() + r.worst(MODEL) > r.STOP_AT:
            raise SystemExit("this could go past the money line (KJ)")
        key = r.the_key()
        r.same_model(MODEL)
        before = r.balance(key)
        try:
            answer = r.ask(key, body(version, version["examples"][number - 1][0], 0))
        except r.Stop as reason:
            print(f"STOPPED: {reason}")
            return 1
        time.sleep(3)
        left = r.balance(key)
        r.book(f"uncounted, version {args[1]}, thinking {version['think']}, example {number}", MODEL, [answer], before, left)
        print(f"version {args[1]} | thinking {version['think']} | example {number} | stop {answer['stop']} | {answer['seconds']} s | tokens "
              f"{answer['tokens']} | {answer['dollars']:.5f} dollars by the tokens, "
              f"{'not known' if None in (before, left) else format(before - left, '.5f')} by the balance\n    -> {r.line(answer)}")
    elif len(args) == 2 and args[0] == "practice" and int(args[1]) in VERSIONS:
        return run("practice", int(args[1]))
    elif args in (["test"], ["repeat"]):
        if FROZEN not in VERSIONS:
            raise SystemExit("nothing is frozen yet, so the test pages stay closed (KE)")
        if args == ["repeat"] and not (HERE / "reflect-kimi-test.json").exists():
            raise SystemExit("the test comes before the repeats")
        return run(args[0], FROZEN)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
