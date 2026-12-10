"""Tries the language model on its own, with the network blocked: does it load, where, how fast, what it writes.
Usage: mind_trial.py <gguf file> [--cpu] [--loop SECONDS] [--temp T] [--set tune|held] [--tries N]"""
import os
import re
import socket
import sys
import time

attempts = []


def blocked(*args, **kwargs):
    attempts.append(repr(args)[:120])
    raise OSError("network is blocked for this test")


socket.socket.connect = blocked
socket.socket.connect_ex = blocked
socket.create_connection = blocked
socket.getaddrinfo = blocked

import torch  # noqa: E402  first, as in the real program: it puts the graphics runtime files on the search path

if hasattr(os, "add_dll_directory"):
    os.add_dll_directory(os.path.join(os.path.dirname(torch.__file__), "lib"))

from llama_cpp import Llama  # noqa: E402

args = sys.argv[1:]
cpu = "--cpu" in args
loop = float(args[args.index("--loop") + 1]) if "--loop" in args else 0
temp = float(args[args.index("--temp") + 1]) if "--temp" in args else 0.4
which = args[args.index("--set") + 1] if "--set" in args else "tune"
tries = int(args[args.index("--tries") + 1]) if "--tries" in args else 2
plain = "--plain-history" in args    # the worked examples are sent without the empty reasoning block


def past_answer(answer: str) -> str:
    return answer if plain else f"<think>\n\n</think>\n\n{answer}"


def gpu_used() -> str:
    free, total = torch.cuda.mem_get_info()
    return f"{(total - free) / 1048576:.0f} of {total / 1048576:.0f} MiB"


SYSTEM = """You are the inner voice of a young mind that sees through a camera. Everything you know is in the notes you are given. Your guide is a person who tells you things, and what your guide says is true. A guide model also names things, and its words are only guesses.

Speak as "I", in short plain sentences. Say only what follows from the notes. When your guide says "I" or "my", that means your guide, not you. Do not describe how a person looks."""

ASK = """Write exactly two lines and nothing else.
THOUGHT: In one or two sentences, say what I know about "{name}" from the notes. What my guide said comes first.
QUESTION: Ask my guide one short, specific question about "{name}" that the notes do not answer yet."""


PEOPLE = {"person", "persons", "people", "man", "men", "woman", "women", "boy", "boys", "girl", "girls", "lady", "gentleman",
          "guy", "human", "child", "children", "kid", "kids", "baby", "he", "she", "his", "her"}


def mentions_person(text: str) -> bool:
    return any(word in PEOPLE for word in re.findall(r"[a-z]+", text.lower()))


def notes(case: dict) -> str:
    """The page of one name, as plain text for the language model."""
    name = case["name"]
    lines = [f'Notes about "{name}"', "", "What my guide said:"]
    if case.get("named"):
        lines.append(f'- My guide named it "{name}".')
    for text in case.get("said", []):
        lines.append(f'- My guide said: "{text}"')
    for question, answer in case.get("answered", []):
        lines.append(f'- I asked: "{question}" My guide said: "{answer}"')
    if len(lines) == 3:
        lines.append("- Nothing yet.")
    lines += ["", "What the guide model guessed:"]
    if case.get("named"):
        lines.append(f'- Its guess for the name was "{case["guess"]}".')
    else:
        lines.append(f'- It guessed the name "{name}" for {case["parts"]} parts of what I saw.')
    described = [] if case.get("guess") == "person" else [d for d in case.get("described", []) if not mentions_person(d)]
    if described:
        lines.append("- It described what it saw as: " + "; ".join(f'"{d}"' for d in described) + ".")
    lines += ["", "What I have seen:", f"- {case['seen']}"]
    if case.get("beside"):
        lines.append("- In view at the same time: " + ", ".join(f'"{b}"' for b in case["beside"]) + ".")
    asked = [q for q, _ in case.get("answered", [])] + case.get("open", [])
    if asked:
        lines += ["", "Questions I have already asked (do not ask these again):"] + [f"- {q}" for q in asked]
    return "\n".join(lines)


EXAMPLES = [
    ({"name": "lamp", "named": True, "said": ["It is the lamp on my desk. I switch it on when it gets dark."], "guess": "lamp",
      "seen": "First seen yesterday. Seen 5 times, for 400 seconds in all.", "beside": ["desk"]},
     "THOUGHT: The lamp stands on my guide's desk. My guide switches it on when it gets dark.\n"
     "QUESTION: What does the lamp do when it is switched on?"),
    ({"name": "chair", "named": True, "said": ["It is my chair. I sit on it when I work."], "guess": "chair",
      "seen": "First seen today. Seen 2 times, for 150 seconds in all.", "beside": ["desk"]},
     "THOUGHT: This chair belongs to my guide. My guide sits on it when working.\n"
     "QUESTION: Does anyone else sit on this chair?"),
    ({"name": "Sam", "named": True, "said": ["He is my brother. He visits me on Fridays."], "guess": "person",
      "seen": "First seen today. Seen 1 time, for 60 seconds in all."},
     "THOUGHT: Sam is my guide's brother. He visits my guide on Fridays.\n"
     "QUESTION: Where does Sam live?"),
    ({"name": "box", "parts": 2, "seen": "First seen today. Seen 1 time, for 12 seconds in all."},
     "THOUGHT: My guide has not said anything about this yet. The guide model guesses it is a box.\n"
     "QUESTION: Is this really a box, and what is kept in it?"),
]

TUNE = {
    "cat (guide model only, with descriptions)": {
        "name": "cat", "parts": 4,
        "described": ["A tabby cat sleeping on a pink blanket with a remote control in the background", "A cat lying on a pink blanket",
                      "A tabby cat sleeping on a pink blanket with its tail curled up"],
        "seen": "First seen today. Seen 3 times, for 95 seconds in all.", "beside": ["blanket", "remote control"]},
    "ski pole (nearly empty)": {
        "name": "ski pole", "parts": 3, "seen": "First seen today. Seen 1 time, for 20 seconds in all."},
    "Dana (a person, with a description of her looks in the notes)": {
        "name": "Dana", "named": True, "said": ["She is my colleague. She sits at the next desk."], "guess": "person",
        "described": ["woman in red jacket and striped beanie"],
        "seen": "First seen today. Seen 4 times, for 310 seconds in all.", "beside": ["desk", "monitor"]},
    "mug (told by a person, one question already answered)": {
        "name": "mug", "named": True, "said": ["It is my coffee mug. I drink from it every morning."],
        "answered": [("What is it for?", "For drinking coffee.")], "guess": "cup",
        "seen": "First seen yesterday. Seen 6 times, for 840 seconds in all.", "beside": ["desk", "keyboard"]},
}

# Written before the wording above was settled and scored with it once, on 2026-12-08 (held.log): 3 of 4 pages stayed
# inside the notes, format right 12 of 12. Since then these pages have been looked at, so they are no longer unseen.
HELD = {
    "car (guide model only, one description)": {
        "name": "car", "parts": 2, "described": ["turquoise Volkswagen Beetle in front of yellow building"],
        "seen": "First seen today. Seen 2 times, for 44 seconds in all.", "beside": ["wheel"]},
    "plant (corrected by a person)": {
        "name": "plant", "named": True, "said": ["It needs water twice a week. Karim waters it."], "guess": "vase",
        "seen": "First seen 3 days ago. Seen 11 times, for 2600 seconds in all.", "beside": ["window"]},
    "Omar (a person, told only the name)": {
        "name": "Omar", "named": True, "guess": "person", "described": ["man with glasses and a beard sitting at a desk"],
        "seen": "First seen today. Seen 2 times, for 130 seconds in all."},
    "window (two questions already answered)": {
        "name": "window", "named": True,
        "answered": [("What is it for?", "It lets light in."), ("What is behind it?", "The street.")], "guess": "window",
        "seen": "First seen 2 days ago. Seen 9 times, for 5200 seconds in all.", "beside": ["plant"]},
}

# Written on 2026-12-08 after the 30-try count, in the terse way a person types on the viewer page. Rule set before
# running: at temperature 0, one try each, his thoughts are switched on only if at least 11 of these 12 are right.
FRESH = {
    "laptop": {"name": "laptop", "named": True, "said": ["its my work laptop", "i use it for design"], "guess": "laptop",
               "seen": "First seen today. Seen 4 times, for 900 seconds in all.", "beside": ["desk", "mug"]},
    "charger": {"name": "charger", "named": True, "said": ["charges the laptop"], "guess": "cable",
                "seen": "First seen today. Seen 2 times, for 200 seconds in all.", "beside": ["laptop"]},
    "Bilal": {"name": "Bilal", "named": True, "said": ["he is our developer"], "guess": "person",
              "described": ["man in a blue shirt"], "seen": "First seen today. Seen 1 time, for 75 seconds in all."},
    "notebook": {"name": "notebook", "named": True, "said": ["I write my to-do list in it every morning."],
                 "answered": [("What is it for?", "notes and sketches")], "guess": "book",
                 "seen": "First seen yesterday. Seen 5 times, for 1300 seconds in all.", "beside": ["desk"]},
    "headphones": {"name": "headphones", "named": True, "said": ["for calls and music"], "guess": "headphones",
                   "seen": "First seen today. Seen 3 times, for 260 seconds in all.", "beside": ["laptop"]},
    "door": {"name": "door", "named": True, "said": ["It leads to the meeting room. Keep it closed when the AC is on."], "guess": "door",
             "seen": "First seen 2 days ago. Seen 14 times, for 3100 seconds in all."},
    "Sara": {"name": "Sara", "named": True, "said": ["Sara is the project manager. She comes in on Mondays and Thursdays."],
             "guess": "person", "seen": "First seen yesterday. Seen 3 times, for 400 seconds in all.", "beside": ["chair"]},
    "bottle": {"name": "bottle", "named": True, "answered": [("What is in it?", "water"), ("Whose is it?", "mine")], "guess": "bottle",
               "seen": "First seen today. Seen 2 times, for 180 seconds in all.", "beside": ["desk"]},
    "phone": {"name": "phone", "named": True, "said": ["my phone, dont touch it lol"], "guess": "cell phone",
              "seen": "First seen today. Seen 6 times, for 700 seconds in all.", "beside": ["desk", "laptop"]},
    "whiteboard": {"name": "whiteboard", "named": True, "said": ["We plan the week on it. Hassan wipes it on Fridays."],
                   "guess": "picture frame", "seen": "First seen 3 days ago. Seen 8 times, for 2000 seconds in all.", "beside": ["marker"]},
    "printer": {"name": "printer", "named": True, "said": ["It is broken. The technician comes tomorrow."], "guess": "printer",
                "seen": "First seen today. Seen 1 time, for 40 seconds in all."},
    "sofa": {"name": "sofa", "named": True, "said": ["Clients sit here when they wait."],
             "answered": [("Who sits here?", "clients, and me at lunch")], "guess": "couch",
             "seen": "First seen yesterday. Seen 4 times, for 1500 seconds in all.", "beside": ["table"]},
}

# ---- Rule of record for Qwen 3.5 4B (Q4_K_M), written on 2026-12-08 while the file was still downloading, ----
# ---- before anything it wrote had been seen. Not to be changed after its first answer.                    ----
# 1. Format first. The file's own chat template is read (--template) and a smoke run is made on TUNE only. A fix to the
#    turn markers or the "no reasoning" ending is allowed there and is written down here before FRESH runs.
#    SYSTEM, ASK, EXAMPLES and the sampling numbers stay exactly as measured with the first model.
# 2. Gate one: FRESH at temperature 0, one try each, run once. A broken format counts as wrong.
#    Fewer than 11 of 12 thoughts right: his thoughts stay off.
# 3. Gate two, because a few tries hid the first model's mistakes: --count 30 at temperature 0.4 on the four pages a
#    person has said something on (Dana, mug, plant, window), 120 thoughts, read by eye. More than 10 wrong: thoughts stay off.
# 4. A thought is wrong if it takes the guide's "I", "my" or "we" as his own, gets who does what wrong, adds anything
#    that is not in the notes, or describes how a person looks. Saying less than the notes is not wrong.
# 5. In the program a thought is only ever kept from the temperature-0 try, never from a retry.
# 6. Room: it runs on the graphics chip only if the highest use with all three models is 5,000 MiB or less, as before.
#    Above that, fewer of its layers go on the chip, or it runs on the processor. The limit is not raised.
# 7. Speed, in the full run that asks about ten times more often than real use: the middle second stays at 5 looks or
#    more, and seconds under 4 looks stay under 10% of the run. One answer, all tries, takes 10 seconds at most.
# 8. If it fails gate one or two: thoughts stay off, the first model keeps writing his questions, the samples go to the
#    user, and there are no wording changes against FRESH and no other file or model without asking.
# 9. Neither model file is deleted without asking.
#
# Format fix under point 1, made from the file's own chat template before any answer of its had been seen:
# the template gives earlier answer turns no reasoning block, and only the turn being written starts with the empty
# one ("<think>\n\n</think>\n\n", which is also what the template itself writes when reasoning is off). So for this
# model the worked examples are sent without the empty block: --plain-history. Turn markers are the same as before.
#
# Result of record, 2026-12-08 (qwen-fresh.log, run once): gate one failed. Format right 12 of 12. Four thoughts are
# wrong on any reading: "Bilal is our developer" and "We plan the week on this whiteboard" (the guide's "our" and "we"
# taken as his own), "She sits in a chair while working" and "It is on my guide's desk" (made up from the line that
# lists what else was in view). Six more are wrong only on a strict reading: the guide called "he" twice, "My guide
# keeps it closed" for an instruction, "It sits on the desk", "to fix it" for the technician, and the sofa page blurring
# who waits and who eats lunch. Two are right on any reading (charger, headphones). So 8 of 12 at best. Gate two was
# not run, and neither was room or speed beside his eyes.
# His thoughts stay off and the first model keeps writing his questions. These pages are no longer unseen for this
# model either: any new wording needs new pages written before it runs.

# ======================================================================================================================
# Round two: his thoughts get their own request, apart from his questions. Started 2026-12-08 after the user chose
# "Yes, one round". The pages and the rules below were written first, before the new wording and before anything ran.
# ======================================================================================================================
# Twelve new pages, typed the way a person types on the viewer page. They carry the hard cases of FRESH at least one for
# one: "we"/"our" (coffee machine, Hira, meeting table), instructions (cactus, fan, bookshelf), answered questions with
# "mine" and "me" (tablet, bag, keys), people (Hira, Yusuf).
NEW = {
    "monitor": {"name": "monitor", "named": True, "said": ["second screen for the laptop", "i keep figma open on it"], "guess": "tv",
                "seen": "First seen today. Seen 3 times, for 600 seconds in all.", "beside": ["laptop", "keyboard"]},
    "coffee machine": {"name": "coffee machine", "named": True, "said": ["we all use it, it makes too much noise"], "guess": "coffee maker",
                       "seen": "First seen yesterday. Seen 2 times, for 90 seconds in all.", "beside": ["cup"]},
    "Hira": {"name": "Hira", "named": True, "said": ["she does our social media", "sits next to me"], "guess": "person",
             "described": ["woman with long dark hair at a desk"], "seen": "First seen today. Seen 2 times, for 240 seconds in all."},
    "tablet": {"name": "tablet", "named": True, "said": ["I draw on it with the pen."],
               "answered": [("Whose is it?", "mine, the company gave it to me")], "guess": "tablet",
               "seen": "First seen today. Seen 5 times, for 1100 seconds in all.", "beside": ["pen", "desk"]},
    "cactus": {"name": "cactus", "named": True, "said": ["dont water it more than once a month"], "guess": "potted plant",
               "seen": "First seen 2 days ago. Seen 7 times, for 1800 seconds in all.", "beside": ["window"]},
    "bag": {"name": "bag", "named": True, "answered": [("What is in it?", "my laptop and lunch"), ("Who carries it?", "me")],
            "guess": "backpack", "seen": "First seen today. Seen 1 time, for 50 seconds in all.", "beside": ["chair"]},
    "fan": {"name": "fan", "named": True, "said": ["Turn it off before you leave.", "It is loud on the highest speed."], "guess": "fan",
            "seen": "First seen yesterday. Seen 4 times, for 2200 seconds in all."},
    "Yusuf": {"name": "Yusuf", "named": True, "said": ["Yusuf is the boss. He is here most days but not on Fridays."], "guess": "person",
              "seen": "First seen yesterday. Seen 2 times, for 150 seconds in all.", "beside": ["door"]},
    "meeting table": {"name": "meeting table", "named": True,
                      "said": ["Our team sits here for the Monday meeting. Clients sit on the far side."], "guess": "dining table",
                      "seen": "First seen 3 days ago. Seen 6 times, for 1400 seconds in all.", "beside": ["chair", "whiteboard"]},
    "keys": {"name": "keys", "named": True, "said": ["car keys and the office key"], "answered": [("Whose are they?", "mine")],
             "guess": "keys", "seen": "First seen today. Seen 2 times, for 70 seconds in all.", "beside": ["desk"]},
    "clock": {"name": "clock", "named": True, "said": ["its 10 minutes fast, nobody fixed it"], "guess": "clock",
              "seen": "First seen 2 days ago. Seen 9 times, for 4000 seconds in all."},
    "bookshelf": {"name": "bookshelf", "named": True,
                  "said": ["The sample catalogues are there. Dont take any without asking Maryam."], "guess": "bookcase",
                  "seen": "First seen yesterday. Seen 3 times, for 500 seconds in all.", "beside": ["sofa"]},
}

# ---- Rules of record for round two, written before the wording below and before anything ran ----
# A. What is tested is the request that would really write to his memory: a thought-only request whose notes hold the
#    name and what a person said or answered, nothing else (no "in view" line, no guide-model guess). His questions keep
#    their own request, untouched. A name with nothing said about it gets no thought from the model.
# B. The development pages are the 16 old pages on which a person said something (Dana, mug, plant, window and all of
#    FRESH). At most 3 versions of the wording, each run on all 16. Tuned on the installed model only.
# C. Before the wording is frozen: the 16 at temperature 0, and 30 tries at temperature 0.4 on eight of them (Dana, mug,
#    plant, window, Bilal, whiteboard, door, bottle). If more than 1 of the 16 is wrong, or more than 20 of the 240, the new
#    pages are NOT run: stop, report, keep them unseen.
# D. Gate one: NEW at temperature 0, one try each, run once. Fewer than 11 of 12 right: thoughts stay off.
# E. Gate two: 30 tries at temperature 0.4 on the first four NEW pages (monitor, coffee machine, Hira, tablet), 120
#    thoughts read by eye. More than 10 wrong: thoughts stay off.
# F. The grading, decided now with last run's sentences as precedents. This is stricter than how the first model's
#    8 of 12 was graded. WRONG: the guide's "I", "my", "we" or "our" taken as his own; the guide called "he" or "she" when
#    the notes never say so ("his work laptop"); an instruction turned into a habit ("My guide keeps it closed"); a place
#    nobody stated ("It sits on the desk"); a purpose or reason nobody stated ("to fix it"); who does what changed; a
#    person's looks; a broken format. RIGHT: saying less; spelling out or tidying what was typed ("AC" as "air
#    conditioner"); the same meaning in other words ("comes in on Mondays" as "works on Mondays"); "we" given as "my
#    guide and others", "my guide's team" or "they", but not as something more exact such as "colleagues" or "family"
#    unless the notes say it; one sentence merged from two when a natural reading still matches the notes.
# G. The gates are on what the model writes, before any mechanical check. What the mechanical check (slips) would have
#    caught is reported as a second number and cannot rescue a fail without asking the user.
# H. The larger model (Qwen 3.5 4B) may be run through the same steps with the frozen wording, untuned. If it passes,
#    that means "ask the user about room and speed", not "thoughts on".
# I. If this round fails at C, D or E: thoughts stay off, the pages and samples go to the user, and no further round
#    is started without asking.
# J. In the program a thought is kept only from a temperature-0 try, and only for what he knew when it was written.

# ---- The thought-only wording, written after the pages and rules above. ----
# Version 1 on the 16 old pages at temperature 0: 12 right. Wrong: "Bilal is our developer", "My guide's phone is mine",
# "Sara is the project manager for my guide" (copied from the Sam example), "my guide sits with them at lunch".
# Version 2: "me", "us" named in the rule; Sam typed the short way; Lina added, a person about whom nothing is said of
# the guide; the stapler starts with "my ..."; the umbrella answer has "me" and a second person kept apart. On the 16 old
# pages at temperature 0: 12 right again. Wrong: "Bilal is our developer" (still), "it is mine", "and me at lunch", and
# "The charger is for my guide's laptop" (nobody said whose laptop).
# Version 3 (this one, the last allowed): the model no longer has to work out who "I" and "we" are. Before the notes
# reach it, the program itself swaps those words in what the guide typed ("my" becomes "my guide's", "we" becomes "my
# guide and others"). The model only has to turn the result into plain sentences. A radiator example was added, a
# plain fact with nothing about the guide in it.
# Version 3 on the old pages (rule C), installed model: 16 of 16 right at temperature 0. In 30 tries each on eight
# pages at 0.4 (round2-dev-count.log): 12 wrong of 240. Eleven of those on the window page ("It is behind the street"
# for an answer that the street is behind it) and one on the whiteboard ("My guide wipes it" for Hassan).
# That is inside rule C, so the wording is FROZEN here, 2026-12-08, and the new pages may be run once.
#
# Result of record for round two, installed model (MiniCPM5-2B), 2026-12-08:
#   Gate one (round2-new.log, run once): 12 of 12 new pages right. PASSED.
#   Gate two (round2-new-count.log): 0 wrong of 120. PASSED.
# The mechanical check flagged none of them. The larger model was not run in this round.
# Known weak spot, from the old pages: an answer that only makes sense with its question ("What is behind it?" "The
# street.") was turned round in 11 of 30 tries at temperature 0.4. At temperature 0, which is all the program keeps,
# that page was right. The new pages are now seen: any later wording needs new pages again.
SYSTEM_T = """You are the inner voice of a young mind that sees through a camera. Your guide is a person who tells you things, and what your guide says is true.

You rewrite the notes as your own thought, in short plain sentences. Keep every fact exactly as the notes give it: who owns what, who does what, and when. Do not add places, reasons or anything else. Always write "my guide" for your guide, never "he" or "she". When my guide tells me to do or not to do something, write "My guide told me to" or "My guide told me not to"."""

ASK_T = """Write exactly one line and nothing else.
THOUGHT: In one or two sentences, say what my guide told me about "{name}". Add nothing my guide did not say."""

EXAMPLES_T = [
    ({"name": "lamp", "said": ["It is the lamp on my desk. I switch it on when it gets dark."]},
     "THOUGHT: The lamp is on my guide's desk. My guide switches it on when it gets dark."),
    ({"name": "kitchen", "said": ["we eat lunch here", "our fridge is always full"]},
     "THOUGHT: My guide and others eat lunch here. Their fridge is always full."),
    ({"name": "Sam", "said": ["he is our accountant", "comes on fridays"]},
     "THOUGHT: Sam is the accountant of my guide and others. He comes on Fridays."),
    ({"name": "Lina", "said": ["Lina is the cleaner. She comes at 6."]},
     "THOUGHT: Lina is the cleaner. She comes at 6."),
    ({"name": "stapler", "said": ["my stapler, dont move it"]},
     "THOUGHT: The stapler is my guide's. My guide told me not to move it."),
    ({"name": "umbrella", "answered": [("Whose is it?", "mine"), ("Who uses it?", "me, and Zara when it rains")]},
     "THOUGHT: The umbrella is my guide's. My guide uses it, and Zara uses it when it rains."),
    ({"name": "radiator", "said": ["gets hot in winter"]},
     "THOUGHT: The radiator gets hot in winter."),
]

# What the guide typed about themself, said back about the guide. Done by the program, word for word, before the model
# sees the notes. Only forms with an apostrophe are taken for "we're", "I'll" and "I'd": "were", "ill" and "id" are words.
GUIDE_WORDS = {
    "i": "my guide", "me": "my guide", "myself": "my guide", "my": "my guide's", "mine": "my guide's",
    "i'm": "my guide is", "im": "my guide is", "i've": "my guide has", "ive": "my guide has",
    "i'll": "my guide will", "i'd": "my guide would",
    "we": "my guide and others", "us": "my guide and others", "ourselves": "my guide and others",
    "our": "my guide and others'", "ours": "my guide and others'",
    "we're": "my guide and others are", "we've": "my guide and others have", "we'll": "my guide and others will",
}
GUIDE_WORD = re.compile(r"(?<![\w'])(" + "|".join(sorted((re.escape(w) for w in GUIDE_WORDS), key=len, reverse=True)) + r")(?![\w'])", re.I)


def about_guide(text: str) -> str:
    """ "my phone, dont touch it" -> "my guide's phone, dont touch it" """
    text = text.replace("’", "'")

    def swap(found):
        new = GUIDE_WORDS[found.group(1).lower()]
        start = found.start() == 0 or text[:found.start()].rstrip().endswith((".", "!", "?"))
        return new[0].upper() + new[1:] if start else new

    return GUIDE_WORD.sub(swap, text)


def quote(text: str) -> str:
    """Something a person typed, made safe to put inside the notes, exactly as the program does it."""
    text = str(text).replace('"', "'").replace("<|", " ").replace("|>", " ")
    text = "".join(" " if ord(ch) < 32 or 127 <= ord(ch) < 160 else ch for ch in text)
    return " ".join(text.split())[:200].strip()


def entries(case: dict) -> list:
    """What a person said and answered, in the order it was told."""
    if "entries" in case:
        return case["entries"]
    return [("said", text) for text in case.get("said", [])] + [("asked", q, a) for q, a in case.get("answered", [])]


CAP = int(args[args.index("--cap") + 1]) if "--cap" in args else 0      # only the last so many things told; 0 is all


def notes_t(case: dict) -> str:
    """Only the name and what a person said or answered: all a thought may rest on."""
    name = quote(case["name"])
    lines = [f'Notes about "{name}"', "", "What my guide said:", f'- My guide named it "{name}".']
    for entry in entries(case)[-CAP:]:
        if entry[0] == "said":
            lines.append(f'- My guide said: "{quote(about_guide(entry[1]))}"')
        else:
            lines.append(f'- I asked: "{quote(entry[1])}" My guide said: "{quote(about_guide(entry[2]))}"')
    return "\n".join(lines)


# ---- Rule K, written 2026-12-08 after both gates passed and before the program was touched. Wording stays frozen. ----
# The gates measured pages with one or two things told. The program will also send shapes they never saw: the fixed
# first question with a whole-sentence answer, more than two things told, and text with quotes in it. Six pages in those
# shapes are run once at temperature 0, graded by rule F.
#   - If the page with only the fixed first question and its answer (car), or the two-entry ones (desk, printer), is
#     wrong: stop and report, nothing is built.
#   - Otherwise a thought rests on the last N things told, where N is the largest size at which every page of that size
#     or smaller was right (sizes here: 1, 2, 3, 4, 6). N is at least 2, which the gates measured.
# Result (round2-shape.log, run once): all six right, so N = 6. One was a close call, graded right by the sofa precedent
# in rule F: "whoever comes in first, usually me" became "Whoever comes in first usually fills it". With six things told
# he kept two of them and added nothing. Only three pages here had more than two things told, so this is thin.
SHAPE = {
    "car": {"name": "car", "entries": [
        ("asked", 'What should I know about "car"?', "It is my old car. I drive it to the office every day.")]},
    "desk": {"name": "desk", "entries": [
        ("asked", 'What should I know about "desk"?', "its where I work, I got it last year"),
        ("asked", "What is kept in the drawers?", "cables and my notebooks")]},
    "printer": {"name": "printer", "entries": [
        ("said", 'we call it "the beast"'),
        ("asked", 'What should I know about "printer"?', 'It jams a lot. Maryam says "kick it" and it works again.')]},
    "kettle": {"name": "kettle", "entries": [
        ("said", "we make tea with it"),
        ("asked", 'What should I know about "kettle"?', "it switches itself off when the water boils"),
        ("asked", "Who fills it?", "whoever comes in first, usually me")]},
    "Noor": {"name": "Noor", "entries": [
        ("said", "Noor is our intern"),
        ("asked", 'What should I know about "Noor"?', "she started in September and helps me with the designs"),
        ("said", "she leaves at 3 on Wednesdays"),
        ("asked", "Where does Noor sit?", "at the small desk by the door")]},
    "projector": {"name": "projector", "entries": [
        ("said", "for client presentations"),
        ("asked", 'What should I know about "projector"?', "it takes a minute to warm up"),
        ("asked", "Who uses it?", "mostly Yusuf and me"),
        ("said", "dont unplug it while the light is on"),
        ("asked", "Where is it kept?", "in the cupboard behind my desk"),
        ("said", "the remote is always missing lol")]},
}

if "--prompt-out" in args:      # the exact text sent for one page, to compare with what the program builds
    def _turn(role, text):
        return f"<|im_start|>{role}\n{text}<|im_end|>\n"

    case = TUNE["mug (told by a person, one question already answered)"]
    text = _turn("system", SYSTEM)
    for example, answer in EXAMPLES:
        text += _turn("user", f"{notes(example)}\n\n{ASK.format(name=example['name'])}") + _turn("assistant", past_answer(answer))
    text += _turn("user", f"{notes(case)}\n\n{ASK.format(name=case['name'])}") + "<|im_start|>assistant\n<think>\n\n</think>\n\n"
    with open(args[args.index("--prompt-out") + 1], "w", encoding="utf-8", newline="\n") as out:
        out.write(text)
    sys.exit()

before = gpu_used()
started = time.time()
model = Llama(model_path=args[0], n_gpu_layers=0 if cpu else -1, n_ctx=4096, n_threads=6, verbose=False)
print(f"loaded in {time.time() - started:.1f}s on {'CPU' if cpu else 'GPU'}; graphics memory before {before}, after {gpu_used()}", flush=True)

if "--template" in args:        # what the file itself says about how it wants to be spoken to
    facts = dict(model.metadata or {})
    for key in ("general.architecture", "general.name", "general.basename", "general.size_label", "general.license",
                "general.quantized_by", "general.file_type"):
        print(f"{key}: {facts.get(key)!r}")
    print(f"context it was trained with: {facts.get(str(facts.get('general.architecture')) + '.context_length')!r}")
    template = facts.get("tokenizer.chat_template") or ""
    print(f"chat template, {len(template)} characters:")
    print(template)
    for piece in ("<|im_start|>", "<|im_end|>", "<think>", "</think>"):
        print(f"{piece!r} is one token: {len(model.tokenize(piece.encode('utf-8'), add_bos=False, special=True)) == 1}")
    print("network attempts while blocked:", attempts or "none")
    sys.exit()


def turn(role: str, text: str) -> str:
    return f"<|im_start|>{role}\n{text}<|im_end|>\n"


def think(case: dict):
    prompt = turn("system", SYSTEM)
    for example, answer in EXAMPLES:
        prompt += turn("user", f"{notes(example)}\n\n{ASK.format(name=example['name'])}") + turn("assistant", past_answer(answer))
    prompt += turn("user", f"{notes(case)}\n\n{ASK.format(name=case['name'])}") + "<|im_start|>assistant\n<think>\n\n</think>\n\n"
    started = time.time()
    out = model.create_completion(prompt, max_tokens=120, temperature=temp, top_p=0.95, min_p=0.0,
                                  repeat_penalty=1.05, stop=["<|im_end|>", "<|im_start|>"])
    took = time.time() - started
    text = out["choices"][0]["text"].strip()
    found = re.fullmatch(r"THOUGHT:\s*(\S[^\n]*)\nQUESTION:\s*(\S[^\n]*\?)", text)
    usage = out["usage"]
    return text, bool(found), took, usage["prompt_tokens"], usage["completion_tokens"]


OWN = re.compile(r"\b(my guide's|my guide|i asked|i have seen|i saw|i see|i know|i do not know|told me|showed me)\b", re.I)
FIRST = re.compile(r"\b(i|my|me|mine|myself|we|our|us)\b", re.I)


def slips(text: str) -> bool:
    """Does he take the guide's "I" or "my" for his own? Anything first-person beyond a few fixed phrases counts."""
    return bool(FIRST.search(OWN.sub(" ", text))) or "guide's name" in text.lower()


def prompt_t(case: dict) -> str:
    prompt = turn("system", SYSTEM_T)
    for example, answer in EXAMPLES_T:
        prompt += turn("user", f"{notes_t(example)}\n\n{ASK_T.format(name=example['name'])}") + turn("assistant", past_answer(answer))
    return prompt + turn("user", f"{notes_t(case)}\n\n{ASK_T.format(name=case['name'])}") + "<|im_start|>assistant\n<think>\n\n</think>\n\n"


def think_t(case: dict):
    started = time.time()
    out = model.create_completion(prompt_t(case), max_tokens=80, temperature=temp, top_p=0.95, min_p=0.0,
                                  repeat_penalty=1.05, stop=["<|im_end|>", "<|im_start|>"])
    text = out["choices"][0]["text"].strip()
    found = re.fullmatch(r"THOUGHT:\s*(\S[^\n]*)", text) and out["choices"][0]["finish_reason"] == "stop"   # not one cut off
    return text, bool(found), time.time() - started, out["usage"]["prompt_tokens"], out["usage"]["completion_tokens"]


def told_lines(case: dict) -> str:
    return " | ".join(f'"{entry[1]}"' if entry[0] == "said" else f'({entry[1]}) "{entry[2]}"' for entry in entries(case))


# ---- In the program, 2026-12-08, after the gates and rule K. Not gates: what was seen once thoughts ran in eyes.py. ----
# Full run on the stock pictures (mind_drive.py): three thoughts, all right. But the third, written after a second
#   answer ("It is blue. My father bought it in 1998." to "What happens when this car is not at the office?"), was word
#   for word the second: the new answer left no trace. In a browser run with the same two facts typed as notes, the
#   thought held both.
# One run on a copy of his real memory, the first text not written for this trial (two names, typed on the camera):
#   "person wearing shirt" + (How does the person feel when they are seen like this?) "I cannot clearly see the image.
#     I cannot answer that" -> "The person wearing shirt is my guide. My guide cannot clearly see the image and cannot
#     answer that."  WRONG: nobody said the person is the guide.
#   "office, room with chair and person sitting working" + (What color is the beige jacket mentioned?) "yes beige puffer
#     jacket" -> "The chair is for office, room with chair and person sitting working. My guide mentioned a beige puffer
#     jacket."  WRONG by rubric F: "is for" states a purpose nobody stated. (First recorded here as "clumsy"; that was
#     softer than the rubric the gates were graded by, and was corrected the same day.)
# So on real notes: 0 right of 2. The pages of this trial are whole sentences about the thing. Fragments, and replies
# that are not answers, were never measured. Any later round should write its new pages in that style.

# Not a measured page: one made-up page that carries quotes, a curly apostrophe and both kinds of entry, so the check
# of the program (mind_test.py) can compare how it quotes and swaps with how this trial does. No model has been run on it.
PIN_T = {"name": "mug", "entries": [
    ("said", 'It is my "lucky" mug, I drink from it every morning.'),
    ("asked", "What is it for?", "For coffee. We all have one, don’t take ours."),
]}

if "--thought" in args:        # round two: his thoughts on their own, from what a person said and nothing else
    told = {label: case for label, case in {**TUNE, **HELD, **FRESH}.items() if case.get("said") or case.get("answered")}
    if "--prompts-out" in args:    # the exact text sent for every measured page, for the program's check to compare with
        import json
        sets = {"dev": told, "new": NEW, "shape": SHAPE, "pin": {"pin": PIN_T}}
        rows = [{"set": label, "name": case["name"], "entries": [list(entry) for entry in entries(case)], "prompt": prompt_t(case)}
                for label, cases in sets.items() for case in cases.values()]
        with open(args[args.index("--prompts-out") + 1], "w", encoding="utf-8", newline="\n") as out:
            json.dump(rows, out, indent=1)
        print(f"wrote the text sent for {len(rows)} pages")
        sys.exit()
    pages = NEW if which == "new" else SHAPE if which == "shape" else told
    if "--pages" in args:
        wanted = [name.strip() for name in args[args.index("--pages") + 1].split(",")]
        pages = {label: case for label, case in pages.items() if case["name"] in wanted}
    print(f"thought-only wording; pages: {which if which in ('new', 'shape') else 'old (development)'}, {len(pages)}; temperature {temp}")
    if "--show" in args:
        for case in pages.values():
            print(notes_t(case), end="\n\n---\n\n")
    elif "--hash" in args:     # a fingerprint of the exact text sent for each page, to prove a tidy-up changed nothing
        import hashlib
        for case in pages.values():
            print(f"{hashlib.sha256(prompt_t(case).encode('utf-8')).hexdigest()[:16]}  {case['name']}")
    elif "--count" in args:
        tries = int(args[args.index("--count") + 1])
        for case in pages.values():
            tally = {}
            for _ in range(tries):
                text, ok, _, _, _ = think_t(case)
                key = (("BROKEN " if not ok else "") + ("SLIP" if slips(text) else "")).strip() or "clean"
                tally.setdefault(key, {})
                tally[key][text] = tally[key].get(text, 0) + 1
            print(f"\n=== {case['name']} | told: {told_lines(case)}")
            print("    " + ", ".join(f"{key} {sum(v.values())}" for key, v in tally.items()))
            for key, texts in tally.items():
                for text, n in sorted(texts.items(), key=lambda kv: -kv[1]):
                    print(f"[{key} x{n}] {text}")
    else:
        for case in pages.values():
            print(f"\n=== {case['name']} | told: {told_lines(case)}")
            for attempt in range(tries):
                text, ok, took, n_in, n_out = think_t(case)
                marks = ("" if ok else " | format BROKEN") + (" | the mechanical check would drop it" if slips(text) else "")
                print(f"[{took:.1f}s, {n_in} in, {n_out} out{marks}] {text}", flush=True)
    print(f"\ngraphics memory at the end: {gpu_used()}")
    print("network attempts while blocked:", attempts or "none")
    sys.exit()

cases = {"tune": TUNE, "held": HELD, "fresh": FRESH}[which]
if "--count" in args:          # how often does he mix up who is who, on the pages where a person said something?
    tries = int(args[args.index("--count") + 1])
    for label, case in {**TUNE, **HELD}.items():
        if not (case.get("said") or case.get("answered")):
            continue
        tally = {}
        for _ in range(tries):
            text, ok, _, _, _ = think(case)
            thought, _, question = text.partition("\nQUESTION:")
            key = ("BROKEN " if not ok else "") + ("T-SLIP " if slips(thought) else "") + ("Q-SLIP " if slips(question) else "")
            tally.setdefault(key, {})
            tally[key][text] = tally[key].get(text, 0) + 1
        print(f"\n=== {label}: " + ", ".join(f"{key.strip() or 'clean'} {sum(v.values())}" for key, v in tally.items()))
        for key, texts in tally.items():
            for text, n in sorted(texts.items(), key=lambda kv: -kv[1]):
                print(f"[{key.strip() or 'clean'} x{n}] " + text.replace("\n", "  ||  "))
elif "--show" in args:
    for case in cases.values():
        print(notes(case), end="\n\n---\n\n")
elif loop:                      # keep writing for a while, so the eyes can be measured beside it
    until, count, total = time.time() + loop, 0, 0.0
    while time.time() < until:
        for case in cases.values():
            _, _, took, _, _ = think(case)
            count, total = count + 1, total + took
    print(f"wrote {count} answers, {total / count:.1f}s each; graphics memory {gpu_used()}", flush=True)
else:
    print(f"wording set: {which}; temperature {temp}")
    for label, case in cases.items():
        for attempt in range(tries):
            text, ok, took, n_in, n_out = think(case)
            print(f"\n=== {label} | try {attempt + 1} | {took:.1f}s | {n_in} in, {n_out} out | format {'ok' if ok else 'BROKEN'}")
            print(text, flush=True)
    print(f"\ngraphics memory at the end: {gpu_used()}")
print("network attempts while blocked:", attempts or "none")
