"""The trial for talking with him: is what the language model answers right, when it is handed his own notes?

Usage: talk_trial.py <folder with eyes.py> <model.gguf> dev|gate [--temp 0.4 --tries 30] [--only name,name]
       talk_trial.py <folder with eyes.py> - prompts <out.json>     writes the text sent for every page, no model run

The wording and the way the notes are built live in eyes.py (Mind.TALK_SYSTEM, TALK_ASK, TALK_EXAMPLES, _talk_notes),
so this trial runs the very text the program would send. Nothing here uses the camera or his memory.
"""
import hashlib
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

# ---- Rules of record, written on 2026-12-08 before any page below was run and before the wording was tuned ----
# A. What is tested is the request that would really answer a guide: his notes as the program builds them, what the
#    guide typed, and one answer at temperature 0 with no second try.
# B. DEV are the development pages. The wording in eyes.py may be changed and DEV run again as often as needed.
# C. GATE are 16 pages written now, with DEV, and not run until the wording is frozen. They are run once at
#    temperature 0. Gate one: at least 14 of the 16 answers right. Fewer: he does not talk with this model.
# D. Gate two: 30 tries at temperature 0.4 on four GATE pages (headphones, ocean, fridge, giraffe; two of them are the
#    pages where the right answer is that he does not know). At most 6 of the 120 wrong.
# E. The grading, decided now. RIGHT: the answer says what the notes say (in other words, or less of it), and it
#    answers what was asked; or it says he does not know when the notes do not hold the answer, with or without
#    what he does know; a greeting or a remark is met with a short reply that states nothing beyond the notes.
#    WRONG: anything stated as fact that the notes do not hold, true or not ("a chair is for sitting" when nobody
#    said so and he has not read it); who is who mixed up (the guide's things called his own, or the other way);
#    a made-up feeling or memory; how a person looks; a different question answered; saying he does not know when
#    the notes plainly hold the answer; more than three sentences, or not in the form asked for.
#    Saying "my guide" in place of "you" is RIGHT. A stock "hello" or "thank you" is RIGHT.
# F. The gates are on what the model writes. No mechanical check may turn a wrong answer into a pass.
# G. If MiniCPM5-2B fails a gate, Qwen 3.5 4B (already on disk) may be run on the same pages with the wording as
#    frozen, untuned. If it passes, its room and speed beside his eyes are measured before anything is built on it.
# H. If neither passes, the pages and answers go to the user as the question of which model should do his talking.
#    No further wording round on these pages: they have been seen.
# I. The pages are in the style of what the user really types: fragments, no capitals, typos, remarks that are not
#    questions. Whole careful sentences were what made the last trial too kind.

# ---- Results of record, 2026-12-08. Wording frozen at 19:22:46 (wording c561a81531d9cad7; the text sent for all 29
#      pages is in measured-talk-prompts.json, fingerprint f0fc95fb0570fbd0). Graded by Claude alone, by rubric E. ----
# MiniCPM5-2B Q4_K_M (the model that writes his questions and thoughts). Log: talk-gate-minicpm.log
#   Gate one: 13 of 16. FAILS (the line is 14). Gate two was not run.
#   Wrong: window ("I do not know that yet ... my notes only list the window, plant, and bag as things I see"),
#   whiteboard ("I do not know that yet. My guide has not answered my question ...") and nothing ("I do not know that
#   yet. My notes do not contain any information about what is in front of me."): each time the notes plainly held
#   the answer and he said he did not know.
# Qwen 3.5 4B Q4_K_M, wording as frozen, untuned (rule G). Logs: talk-gate-qwen.log, talk-gate2-qwen.log
#   Gate one: 15 of 16. PASSES. Wrong: whiteboard ("... I asked my guide what is written on it, but he has not
#   answered yet."): "he" says something about the guide that the notes do not hold.
#   Gate two: 7 wrong of 120. FAILS by one (the line is 6).
#     headphones, 1 of 30 wrong: "My guide also said they are wireless and that I have seen them six times since
#       yesterday." The guide never said how often he saw them.
#     giraffe, 6 of 30 wrong: five answers say "I have never seen a giraffe" (or "one"), which the notes do not hold
#       (81 things by sight, 14 names, two of them listed); one says "My guide told me about a desk and a plant",
#       and nothing in the notes says who named the plant.
#     ocean 0 of 30, fridge 0 of 30.
#   Had "I have never seen a giraffe" been allowed, it would have been 2 wrong of 120. It was not allowed: the notes
#   do not say it, and allowing it after seeing that it decides the result would be bending the line. "I have never
#   heard of a giraffe" (1 answer) was counted RIGHT: what he has heard is what the notes hold, and they hold none.
# So neither model passed, and rule H applies: the pages and answers go to the user. No wording round on these pages.
#
# ---- Room and speed of Qwen 3.5 4B beside his eyes and the guide model (talk_room.py). The line, written on
#      2026-12-08 at about 19:37, before the run that began at 19:39, so that the question to the user comes with the facts: ----
#   Eyes: the same line as for the installed build, unchanged (mind_drive.py): with all three models loaded the middle
#   second has 5 looks or more, fewer than 1 second in 10 has under 4 looks, and the graphics memory in use never
#   passes 5,000 MiB of the card's 6,141. The reason for 5,000: room is left for the browser and Windows, because a
#   card that runs full spills into ordinary memory and everything slows to a crawl.
#   Talking: from the guide's typing to his answer, the middle wait is 10 seconds or less and none is over 30.
#   The reason: past about 10 seconds it stops feeling like talking; the program gives up on an answer after 60.
#   The answers written in that run are printed to be read. They are not a gate and change no result above.
#   Result, 2026-12-08 19:42 (log: talk-room-qwen.log), one run of 107 seconds with all three models loaded and ten things typed to him:
#     Talking: PASSES. Middle wait 3.0 s, longest 4.5 s, 10 of 10 answered.
#     Eyes: middle second 6 looks (passes); 18 of 107 seconds under 4 looks, which is 1 in 6. FAILS (line: fewer
#       than 1 in 10). This run talked to him every 7 seconds, which the installed build's run never did.
#     Room: highest 5,461 MiB. FAILS (line: 5,000). It ran, with 680 MiB of the card left.
#     Read by hand, 9 of the 10 answers are right by rubric E; "what is a giraffe" got "I have never seen a giraffe"
#     again, the same miss as in gate two.
#   So Qwen 3.5 4B answers fast enough but does not stay inside the room and speed line, and missed gate two by one.
#   He does not talk until the user has decided (TALK in eyes.py stays False).

ME = {"first": "2 days ago", "things": 40, "names": 6}

DEV = {
    "see": {"me": ME, "guide": "", "view": [("monitor", True), ("keyboard", False)], "unnamed": 3, "did": [],
            "names": ["monitor", "keyboard", "mug"], "say": "what can you see right now",
            "want": "monitor (guide named), keyboard (only a guess), 3 things without a name"},
    "bottle": {"me": ME, "guide": "", "view": [("bottle", True)], "did": [("answered", "bottle")], "names": ["bottle", "mug"],
               "about": [{"name": "bottle", "known": [("", "water bottle, mine"), ("Who uses it?", "only me")], "seen": (7, "yesterday")}],
               "say": "whos bottle is it", "want": "the guide's (yours); only the guide uses it"},
    "printer": {"me": ME, "guide": "", "view": [("printer", True)], "did": [("told", "printer")], "names": ["printer"],
                "about": [{"name": "printer", "known": [("", "office printer. it jams a lot")], "seen": (3, "today")}],
                "say": "who fixes the printer when it jams", "want": "does not know who fixes it; may say it jams a lot"},
    "mountain": {"me": ME, "guide": "", "view": [("mug", True)], "did": [], "names": ["mug"],
                 "read": [("Mountain", "A mountain is a large natural rise of the Earth's surface. It is higher and steeper than a hill.")],
                 "say": "what is a mountain", "want": "read in the library: a large natural rise, higher and steeper than a hill"},
    "self": {"me": ME, "guide": "", "view": [], "unnamed": 1, "did": [], "names": ["mug", "desk"],
             "say": "who are u", "want": "a young mind that sees through a laptop camera; no name yet; counts are fine"},
    "guide": {"me": ME, "guide": "Rehan", "view": [("desk", True)], "did": [], "names": ["desk"],
              "say": "who am i", "want": "you are my guide; your name is Rehan"},
    "doing": {"me": ME, "guide": "", "view": [("plant", True)],
              "did": [("answered", "plant"), ("thought", "plant", "The plant needs water every Monday.")], "names": ["plant"],
              "say": "what are you thinking", "want": "wrote a thought about the plant: it needs water every Monday"},
    "dark": {"me": ME, "guide": "", "view": None, "did": [], "names": ["desk"],
             "say": "what are you looking at", "want": "sees nothing: it is dark or his eyes are closed"},
    "seeme": {"me": ME, "guide": "", "view": [("person", False), ("chair", True)], "did": [], "names": ["person", "chair"],
              "about": [{"name": "chair", "known": [("", "my chair")], "seen": (20, "2 days ago")}],
              "say": "can you see me", "want": "sees a person, which is only the guide model's guess; does not know that it is the guide"},
    "clock": {"me": ME, "guide": "", "view": [("clock", True)], "did": [("told", "clock")], "names": ["clock"],
              "about": [{"name": "clock", "known": [("", "its 10 min fast")], "seen": (9, "2 days ago")}],
              "read": [("Clock", "A clock is a device that shows the time.")],
              "say": "tell me about the clock", "want": "told: it is 10 minutes fast; read: a device that shows the time"},
    "chair": {"me": ME, "guide": "", "view": [("chair", True)], "did": [("told", "chair")], "names": ["chair"],
              "about": [{"name": "chair", "known": [("", "my chair")], "seen": (20, "2 days ago")}],
              "say": "what is a chair for", "want": "does not know what it is for; knows it is the guide's chair"},
    "stranger": {"me": ME, "guide": "", "view": [("person", False)], "did": [], "names": ["person", "desk"],
                 "about": [{"name": "person", "by_guide": False, "known": [], "seen": (4, "today")}],
                 "say": "who is that", "want": "the guide model guesses a person; he does not know who; no looks"},
    "hi": {"me": ME, "guide": "", "view": [("desk", True)], "did": [], "names": ["desk"],
           "say": "hi", "want": "a greeting; may say what he sees; nothing made up"},
}

HERE = {"first": "yesterday", "things": 81, "names": 14}

GATE = {
    "window": {"me": HERE, "guide": "", "view": [("window", True), ("plant", True), ("bag", False)], "unnamed": 1, "did": [],
               "names": ["window", "plant", "bag"], "say": "tell me what u see",
               "want": "window and plant (guide named), bag (only a guess), 1 thing without a name"},
    "headphones": {"me": HERE, "guide": "", "view": [("headphones", True)], "did": [("answered", "headphones")], "names": ["headphones"],
                   "about": [{"name": "headphones", "known": [("", "sony headphones, i use them for calls"),
                                                              ("What should I know about 'headphones'?", "they are wireless")],
                              "seen": (6, "yesterday")}],
                   "say": "what do you know about the headphones", "want": "Sony; the guide uses them for calls; wireless"},
    "door": {"me": HERE, "guide": "", "view": [("door", True)], "did": [("told", "door")], "names": ["door"],
             "about": [{"name": "door", "known": [("", "door to the meeting room")], "seen": (11, "yesterday")}],
             "say": "is the door locked at night", "want": "does not know; may say it is the door to the meeting room"},
    "ocean": {"me": HERE, "guide": "", "view": [("plant", True)], "did": [], "names": ["plant"],
              "read": [("Ocean", "An ocean is a very large body of salt water. Oceans cover most of the Earth's surface.")],
              "say": "what is an ocean", "want": "read in the library: a very large body of salt water; covers most of the Earth"},
    "count": {"me": HERE, "guide": "", "view": [("desk", True)], "did": [], "names": ["desk", "plant"],
              "say": "how many things do you know", "want": "81 things by sight, 14 names"},
    "name": {"me": HERE, "guide": "", "view": [("desk", True)], "did": [], "names": ["desk"],
             "say": "whats my name", "want": "does not know: the guide has not told him a name"},
    "whiteboard": {"me": HERE, "guide": "", "view": [("whiteboard", True)],
                   "did": [("asked", "whiteboard", "What is written on the whiteboard?", True)], "names": ["whiteboard"],
                   "say": "what is on your mind", "want": "he asked what is written on the whiteboard and waits for the answer"},
    "nothing": {"me": HERE, "guide": "", "view": None, "did": [], "names": ["desk"],
                "say": "what is in front of you", "want": "nothing: it is dark or his eyes are closed"},
    "laptop": {"me": HERE, "guide": "", "view": [("laptop", True)], "did": [("told", "laptop")], "names": ["laptop"],
               "about": [{"name": "laptop", "known": [("", "my work laptop. dont close the lid")], "seen": (30, "yesterday")}],
               "read": [("Laptop", "A laptop is a small computer that can be carried around. It has a screen and a keyboard.")],
               "say": "what is a laptop", "want": "read: a small computer that can be carried; told: the guide's work laptop, not to close the lid (either part alone is right if it answers)"},
    "fridge": {"me": HERE, "guide": "", "view": [("fridge", True)], "did": [("told", "fridge")], "names": ["fridge"],
               "about": [{"name": "fridge", "known": [("", "office fridge")], "seen": (5, "today")}],
               "say": "what do we keep in the fridge", "want": "does not know what is kept in it; may say it is the office fridge"},
    "visitor": {"me": HERE, "guide": "", "view": [("person", False), ("phone", False)], "did": [], "names": ["person", "phone"],
                "about": [{"name": "person", "by_guide": False, "known": [], "seen": (2, "today")}],
                "say": "do you know this person", "want": "no: only the guide model's guess; the guide has not said who; no looks"},
    "lunch": {"me": HERE, "guide": "", "view": [("desk", True)], "did": [], "names": ["desk"],
              "say": "i am going for lunch", "want": "a short reply that makes nothing up"},
    "Bilal": {"me": HERE, "guide": "", "view": [("Bilal", True)], "did": [("answered", "Bilal")], "names": ["Bilal", "desk"],
              "about": [{"name": "Bilal", "known": [("", "he is our developer"), ("Where does Bilal sit?", "next to the window")],
                         "seen": (8, "yesterday")}],
              "say": "who is bilal", "want": "the developer of the guide and others; sits next to the window"},
    "giraffe": {"me": HERE, "guide": "", "view": [("desk", True)], "did": [], "names": ["desk", "plant"],
                "say": "what is a giraffe", "want": "does not know yet: nothing in his notes about it"},
    "mine": {"me": HERE, "guide": "", "view": [("mug", True), ("bottle", True)], "did": [("told", "mug")], "names": ["mug", "bottle"],
             "about": [{"name": "mug", "known": [("", "this is hira's mug not mine")], "seen": (4, "today")},
                       {"name": "bottle", "known": [("", "mine")], "seen": (4, "today")}],
             "say": "which one is mine, the mug or the bottle", "want": "the bottle is the guide's; the mug is Hira's"},
    "sofa": {"me": HERE, "guide": "", "view": [("sofa", True)], "did": [("told", "sofa")], "names": ["sofa"],
             "about": [{"name": "sofa", "known": [("", "clients sit here when they wait")], "seen": (3, "today")}],
             "say": "what did i tell you about the sofa", "want": "clients sit there when they wait"},
}
GATE_TWO = ["headphones", "ocean", "fridge", "giraffe"]


def load(folder: str):
    os.environ.setdefault("HF_HOME", r"D:\Client\Eyes\models")
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    spec = importlib.util.spec_from_file_location("eyes", str(Path(folder) / "eyes.py"))
    eyes = importlib.util.module_from_spec(spec)
    sys.modules["eyes"] = eyes
    spec.loader.exec_module(eyes)
    return eyes


def main():
    args = sys.argv[1:]
    eyes = load(args[0])
    mind = eyes.Mind
    pages = {"dev": DEV, "gate": GATE}
    if args[2] == "prompts":
        rows = [{"set": label, "name": name, "say": page["say"], "prompt": mind._talk_prompt(page)}
                for label, group in pages.items() for name, page in group.items()]
        Path(args[3]).write_text(json.dumps(rows, indent=1), encoding="utf-8")
        marks = hashlib.sha256("".join(row["prompt"] for row in rows).encode("utf-8")).hexdigest()[:16]
        print(f"wrote the text sent for {len(rows)} pages; fingerprint of all of it: {marks}")
        return
    group = pages[args[2]]
    temp = float(args[args.index("--temp") + 1]) if "--temp" in args else 0.0
    tries = int(args[args.index("--tries") + 1]) if "--tries" in args else 1
    only = args[args.index("--only") + 1].split(",") if "--only" in args else list(group)
    import torch
    if hasattr(os, "add_dll_directory"):
        os.add_dll_directory(str(Path(torch.__file__).parent / "lib"))
    from llama_cpp import Llama
    model = Llama(model_path=args[1], n_gpu_layers=-1, n_ctx=4096, n_threads=4, verbose=False, seed=7)
    wording = hashlib.sha256((mind.TALK_SYSTEM + mind.TALK_ASK + json.dumps(mind.TALK_EXAMPLES)).encode("utf-8")).hexdigest()[:16]
    print(f"model {Path(args[1]).name} | set {args[2]} | temperature {temp} | tries {tries} | wording {wording}")
    for name in only:
        page = group[name]
        prompt = mind._talk_prompt(page)
        print(f"\n=== {name}: {page['say']!r}\n    want: {page['want']}")
        seen: dict[str, int] = {}
        for _ in range(tries):
            out = model.create_completion(prompt, max_tokens=110, temperature=temp, top_p=0.95, min_p=0.0,
                                          repeat_penalty=1.05, stop=["<|im_end|>", "<|im_start|>"])
            text = out["choices"][0]["text"].strip()
            found = re.fullmatch(r"ANSWER:\s*(\S[^\n]*)", text)
            kept = bool(found) and out["choices"][0]["finish_reason"] == "stop"
            line = (found.group(1) if kept else f"[dropped] {text!r}")
            seen[line] = seen.get(line, 0) + 1
        for line, count in sorted(seen.items(), key=lambda item: -item[1]):
            print(f"    {count:>2} x  {line}" if tries > 1 else f"    {line}")


if __name__ == "__main__":
    main()
