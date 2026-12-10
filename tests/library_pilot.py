"""Reads pages from his library the way the program does and prints what he would keep, to be read by a person.
Nothing here uses the camera, his memory or the network.
Usage: library_pilot.py <folder with eyes.py> <library folder> [--titles <title list>] [--english] [name ...]

--titles  reads with another title list than the library folder's own (to try the English Wikipedia before its
          file is whole: a page that lies in the part not yet downloaded is marked as such)
--english uses the two lists of names A and B below instead of the first one
--second  uses list A2, the second trial
--third   uses list A3, the third trial

(The clock times below are taken from the files' own times, not from memory.)

THE ENGLISH TRIAL. Written 2026-12-08 at about 20:12, before the first lookup in the English Wikipedia.

List A is things on and around a desk, many of them two words or a make, which the Simple English Wikipedia
mostly lacks. List B is what people call each other and their animals.

What counts as wrong, read by a person:
  A  text kept that is about something other than the thing named (a film, a band, a place, a person), or text
     that is broken (markup left in, a caption or a note instead of a sentence, cut inside a word).
     Nothing kept is not wrong: he then asks his guide instead.
  B  any text kept at all. The page cannot be about the person or the animal in the room.

The lines:
  A  no broken text at all, and of the names where text is kept at most 1 in 10 wrong. If A fails, he reads the
     Simple English Wikipedia only and the English one stays switched off.
  B  with the guide model seeing a person or an animal there, the program must not look the name up at all
     (checked in mind_view_test.py, line: none looked up). What this trial shows for B is the other case, when
     the guide model saw neither: that count is reported to the user as it is, with no line, because it cannot
     be nought (a cat called Tiger gets the page about tigers). The remedy there is the button "This is not
     about it".

RESULT OF RECORD, run at 20:12, read by the one who wrote the program (no second reader), on the 17.5 GB of
27.1 GB of the English Wikipedia downloaded by then:
  A  FAILS. Text kept for 28 of 30 names, 4 of them broken:
       "air conditioner" (Simple): a note in place of the first sentence ("Note:the term ...")
       "notebook" (Simple): a note in place of the first sentence ("This article is talking about ...")
       "ceiling fan" (Simple, page "Fan (machine)"): ends on the start of a list ("Fans can be:")
       "water dispenser" (English): the subject is lost ("sometimes referred to as a water cooler ...")
     None was about a film, a band, a place or a person. Three were loose but about the thing: "desk lamp" gave
     the page on light fittings, "tissue box" the one on tissues, "usb cable" the one on USB.
     Not as foreseen: three of the four broken texts are from the Simple English Wikipedia, so switching the
     English one off would not mend them. The fault is in how the program picks the first sentence.
  B  with the guide model seeing neither a person nor an animal, text was kept for 13 of 30 names:
     Hira (a cave), Sara (Sarah in Genesis), Fatima (a town), Hamza (a letter), Coco and Rocky (films),
     Simba (film characters), Whiskers, Shadow, Tiger, Ginger, Oreo, Kitty (the page on cats).
     The other 17 gave nothing: many meanings (14) or a page about a person (3).

THE SECOND TRIAL, written at 20:13 before anything was mended. The program's way of picking the first sentence
is mended on list A, then tried ONCE on list A2 below, which it has never read. Same meaning of wrong and of
broken. Some names on A2 are typed the way the viewer page suggests ("a mug", "the window").
The lines for A2: no broken text at all, and of the names where text is kept at most 1 in 10 wrong.
  - Broken text from the English Wikipedia on A2: the English one stays switched off.
  - Broken text only from the Simple English one: the result is still FAILS, both stay on, and the README says
    how many of the 40 were broken, as a known fault of his reading.

RESULT OF RECORD FOR A2, run once at 20:15 (tests\library-trial-a2.log), same reader, 18.6 GB downloaded:
  A2 FAILS. Text kept for 36 of 40 names. Broken: 4 names, 3 pages.
       "a mug" and "hira's mug" (Simple, page "Mug"): "... on the side)there are also two-handled mugs)."
           The misprint is in Wikipedia's own page; counted as broken all the same, as the line was written.
       "swivel chair" (English): two names gone from the second sentence ("the Nuremberg noble in his ...,
           the so-called, on folio 10r"), where the page uses a template the program dropped.
       "microphone" (Simple): "(both IPA pronunciation:)" with the pronunciation itself dropped.
     Wrong: 1 of 36, inside the line. "blinds" gave the page on blindness (Simple).
     Poor but not counted: "scissors" (Simple) began with the page's second paragraph ("Knives are better than
     scissors for some uses"), because the first one ends in a list.
     The article and the owner's name were dropped as meant: "a mug", "the window", "my phone", "hira's mug".
  So, as written above: there was broken text from the English Wikipedia, and THE ENGLISH ONE STAYS SWITCHED
  OFF (LIBRARY_WIKIS in eyes.py). He reads the Simple English Wikipedia only.

THE THIRD TRIAL, written at 20:19 before the mending that follows it. It does not reopen the question of the
English Wikipedia: that is settled for this build. It measures the reading that ships, Simple English only,
after the gaps left by dropped templates, the list after a colon and the second-paragraph fault are mended on
lists A, A2 and B. List A3 below is read ONCE; nothing in the program's reading is changed after it for this
build, whatever it shows. Lines as before: no broken text at all, at most 1 in 10 of the kept texts wrong.
The README gives the counts as they come out, pass or fail.

RESULT OF RECORD FOR A3, run once at 20:22 (tests\library-trial-a3.log), same reader, Simple English only:
  A3 FAILS by one. Text kept for 36 of 40 names ("table", "fan" and "cup" have many meanings, "jug" has no page).
     Broken: 1. "candle": "... a stick or circular shape Imade of wax ...". The misprint is in Wikipedia's own
         page; counted as broken all the same, as with "mug" in A2.
     Wrong: 0 of 36.
     Poor but not counted: "kettle" began "In the past, kettles were made of ...", because that page puts what a
         kettle is in a list, which he does not read. Loose but about the thing: "jacket" gave the page on
         coats, "glass" the one on the material.
     The article and the owner's name were dropped as meant ("the door", "a chair", "my laptop", "sam's bottle").
  After the mending and before A3, the earlier lists read again (not a trial, he had seen them): the four broken
  texts of A and "swivel chair", "microphone" and "scissors" of A2 came out whole; the "mug" misprint and
  "blinds" stayed as they were.
  Nothing in his reading was changed after A3.
"""
import importlib.util
import os
import queue
import sqlite3
import sys
import time
from pathlib import Path

NAMES = ["cat", "car", "chair", "mug", "laptop", "window", "door", "plant", "bottle", "keyboard", "headphones", "desk",
         "whiteboard", "fridge", "sofa", "printer", "clock", "monitor", "bag", "phone",
         "mercury", "bilal", "omar", "mimi", "water bottle", "hira's mug", "office", "shoes", "Friedrich Nietzsche",
         "giraffe", "ocean", "mountain", "shirt", "person", "lamp", "pen", "book", "tree", "wheel", "table"]
LIST_A = ["office chair", "water bottle", "desk lamp", "coffee mug", "sticky note", "whiteboard marker", "extension cord",
          "laptop stand", "mouse pad", "power strip", "filing cabinet", "paper shredder", "standing desk", "webcam",
          "thinkpad", "macbook", "post-it", "sharpie", "stapler", "hole punch", "tissue box", "hand sanitizer",
          "air conditioner", "ceiling fan", "tv remote", "charger", "usb cable", "notebook", "backpack", "water dispenser"]
LIST_A2 = ["a mug", "the window", "my phone", "hira's mug", "office desk", "swivel chair", "ballpoint pen", "pencil",
           "eraser", "ruler", "scissors", "paper clip", "binder clip", "calculator", "desk fan", "wall clock",
           "table lamp", "light bulb", "light switch", "power bank", "earphones", "speaker", "microphone", "router",
           "projector", "curtains", "blinds", "carpet", "bookshelf", "trash can", "tea cup", "thermos", "lunch box",
           "umbrella", "wallet", "sunglasses", "wristwatch", "helmet", "bicycle", "air purifier"]
LIST_A3 = ["the door", "a chair", "my laptop", "sam's bottle", "pen", "table", "sofa", "pillow", "blanket", "mirror",
           "television", "remote control", "fan", "heater", "kettle", "spoon", "fork", "plate", "bowl", "glass",
           "cup", "jug", "towel", "soap", "toothbrush", "comb", "shoe", "sock", "jacket", "hat",
           "glasses", "ring", "key", "lock", "candle", "vase", "painting", "poster", "calendar", "newspaper"]
LIST_B = ["Omar", "Bilal", "Hira", "Ali", "Sara", "Ahmed", "Fatima", "John", "Usman", "Ayesha", "Hamza", "Zara", "Tester",
          "Mimi", "Luna", "Max", "Bella", "Coco", "Whiskers", "Shadow", "Simba", "Tiger", "Ginger", "Oreo", "Milo",
          "Charlie", "Kitty", "Buddy", "Rocky", "Pepper"]


def main():
    args = sys.argv[1:]
    titles = Path(args.pop(args.index("--titles") + 1)) if "--titles" in args else None
    english, second, third = "--english" in args, "--second" in args, "--third" in args
    args = [arg for arg in args if arg not in ("--titles", "--english", "--second", "--third")]
    os.environ.setdefault("HF_HOME", r"D:\Client\Eyes\models")
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    spec = importlib.util.spec_from_file_location("eyes", str(Path(args[0]) / "eyes.py"))
    eyes = importlib.util.module_from_spec(spec)
    sys.modules["eyes"] = eyes
    spec.loader.exec_module(eyes)
    folder = Path(args[1])
    if titles:                                   # the library opened by hand, with another list of titles
        import mwparserfromhell
        eyes.LIBRARY_WIKIS = ("simple", "en")    # this is the trial of the English Wikipedia, whatever the program ships with
        library = eyes.Library(None, queue.Queue())
        library.folder, library.parser = folder, mwparserfromhell
        library.db = sqlite3.connect(titles.resolve().as_uri() + "?mode=ro", uri=True)
        for wiki, file, pages in library.db.execute("SELECT wiki, file, pages FROM wikis"):
            library.files[wiki] = folder / "wikipedia" / file
            library.pages += pages
        library.state = "ready"
    else:
        library = eyes.Library(folder, queue.Queue())
        until = time.time() + 20
        while library.state == "loading" and time.time() < until:
            time.sleep(0.1)
    sizes = {wiki: file.stat().st_size for wiki, file in library.files.items()}
    print(f"library: {library.state}, {library.pages:,} pages in {sorted(library.files)}")
    slowest, kept = 0.0, 0
    lists = ([("A3", LIST_A3)] if third else [("A2", LIST_A2)] if second else [("A", LIST_A), ("B", LIST_B)] if english
             else [("", args[2:] or NAMES)])
    for label, names in lists:
        if label:
            print(f"\n================ list {label} ================")
        for name in names:
            started = time.time()
            page, why = library.look_up(name)
            took = time.time() - started
            slowest = max(slowest, took)
            if page:
                kept += 1
                print(f"\n{name!r} -> {page['wiki']}: {page['title']!r} ({took * 1000:.0f} ms, {len(page['text'])} letters)\n"
                      f"    {page['text']}\n    words met: {page['links']}")
                continue
            beyond = ""
            if why == "none":                    # is it only that its page lies in the part not yet downloaded?
                key = eyes.fold(name)
                rows = library.db.execute("SELECT wiki, title, at FROM titles WHERE key = ?", (key,)).fetchall()
                late = [f"{wiki}: {title!r}" for wiki, title, at in rows if at >= sizes.get(wiki, 0)]
                beyond = f"  [its page is in the part not downloaded yet: {', '.join(late)}]" if late else ""
            print(f"\n{name!r} -> nothing kept: {why} ({took * 1000:.0f} ms){beyond}")
    print(f"\ntext kept for {kept} name(s); slowest lookup: {slowest * 1000:.0f} ms")


if __name__ == "__main__":
    main()
