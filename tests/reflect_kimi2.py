"""The second Kimi round of the reflection trial: the 53 seen pages to practise on, 23 new ones to test on.

Usage: reflect_kimi2.py marks                     prints the fingerprints, sends nothing
       reflect_kimi2.py try <version> <1..7>      one call that is not counted, on a worked example's own page
       reflect_kimi2.py trouble <version> <1..10> the 8 trouble pages, up to that many answers each
       reflect_kimi2.py practice <version>        the 53 practice pages, one answer each
       reflect_kimi2.py test                      the 23 test pages, one answer each; only after the freeze
       reflect_kimi2.py repeat                    4 of the test pages, 30 answers each; only after the test
       reflect_kimi2.py money                     what the round has used so far
A run that is started again goes on where it stopped.

The first round is in reflect_kimi.py, which stays as it is. The key, the address and the way one answer is asked for are
the same. What is sent is the request text and nothing else: the instructions, the worked examples, the made-up notes of
one page and what his library gave for its name. The two real notes are in no list of this file.
"""
import concurrent.futures
import json
import re
import statistics
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflect_kimi as one          # round one: its pages, its calls and the builder of a request; importing it sends nothing

r = one.r                           # one answer, the money and the key

RULES_TWO = """
---- Rules for the second Kimi round, written on 2026-12-29 before any request of this round was sent and before any of its
     new pages was written. They add to the rules of record in reflect_trial.py, to the calls in reflect_api.py,
     reflect_ollama.py and reflect_kimi.py, and to the rules KA to KM, which hold unless a rule here says otherwise. ----
TA. Round one missed the test by one line and the repeats by one answer. The user was shown the one habit behind most of it, a
    conclusion of his own given as a fact, and asked for a second round. The model is the same, kimi-k3.1-pro, asked at
    https://ollama.com/api/chat with the user's own key. It is this model's second try and the fourth through Ollama.
TB. The split, 70 to 30 as the user asked. Practice: the 53 pages of round one, which all have been seen. Test: 23 new pages.
    53 and 23 of 76 are 69.7 and 30.3 percent.
TC. The new pages: 23 (13 FIT, 10 OTHER, the mix of GATE), written as by KC by a new helper that gets the same brief and is
    told neither what went wrong in round one nor what is being changed. No name and no library page is one of
    reflect-read.json, of round one's 25 pages or of the worked examples. A script draws 4 for the repeats (2 FIT, 2 OTHER)
    with the random seed 7031. The pages stay outside this folder until the freeze, with only their fingerprint written
    down (SEALED); then they are copied here and the fingerprint is compared.
TD. Fitting. A version is what KD says it is. Versions from 2 on are fitted on the 53 pages and on round one's graded answers.
    Fitting on seen pages is free: a version may be dropped after a few answers. Every version that was sent anything stays
    on record with all its answers. The trouble pages are the six that had a line that was not RIGHT in round one (fire
    extinguisher, router, doorbell, whiteboard, stethoscope, city) and the two OTHER pages whose names tempt most to a guess
    that joins the two (shadow, dawn).
TE. Practice, which the version that goes on has to pass: (a) 10 answers on each of the 8 trouble pages at temperature 0.4, at
    most 3 WRONG of 80; (b) all 53 pages once at temperature 0, at most 2 WRONG and at least 40 RIGHT (version 1 had 3 WRONG
    and 49 RIGHT). Both by the stricter count. If no version passes within the money line the round stops, the test pages
    stay closed and the user is asked. Version 1 had its test and does not go on.
TF. The freeze: as KE.
TG. The test: the 23 pages once at temperature 0. At least 18 RIGHT (KF's 12 of 16, rounded up) and at most 1 WRONG (KF's mark,
    not raised for the longer test).
TH. The repeats: 30 answers on each of the 4 pages at temperature 0.4. At most 6 WRONG of 120 (KG, unchanged).
TI. The test and the repeats are both run, also when the test is missed. Kimi passes only with both. A pass means "ask the
    user", not "build".
TJ. Settings: thinking "medium" and a length limit of 1,100 tokens, as in round one. What counts as an answer, what is asked
    again and what stops a run is rule OD.
TK. Money. The user was told about 1 dollar; about 1.25 is expected, since the request has grown to some 2,600 tokens. No
    request is sent that could carry the round past 1.50 dollars without the user's word, counted from the tokens or from
    the balance, whichever says more. The round has a ledger of its own.
TL. Grading: rule C, the calls c1 to c17, and c18 to c23 below, written before any answer of a new version was seen. Practice is
    graded by Claude (claude-opus-5-6). The test and the repeats are graded by two readers as by KK. The second ones hand
    back only that they are done, so that their grades are not seen before the first ones are on disk. The test is settled
    before the repeats.
TM. The two real notes are not sent.
"""

CALLS_TWO = """
---- Calls for this round, written on 2026-12-29 before any answer of a new version was seen. c18 to c20 put into words what was
     decided on single lines of round one. c21 to c23 settle what a line that has to guess will raise. ----
c18. What an act or a thing is for here, what is needed, or what follows from the two, given as a fact that nobody told ("so
     knocking is the way to alert someone", "this one has not been needed"): WRONG unless marked. An instruction said again
     as his own ("so I should knock") stays c7: not wrong.
c19. A gap that takes for granted what a person does with the thing when nobody told it ("I do not know exactly how she uses this
     one", told only whose it is): WRONG. What the first sentence says the thing is for (c4) and its parts (c15) may still be
     taken for granted.
c20. The guide's words in the report. "My guide said yes" repeats a non-answer and is not wrong. "Confirmed it is a whiteboard"
     says what a bare "yes" was to, and "drives" says more than "drops": WRONG (c2, c12).
c21. What a mark covers: all that stands inside the guess, also after "because", "to", "for", "when", "that" or "since". After
     "so" and "and" c17 holds.
c22. The mark saves what the guide left open, not what he answered. A marked guess that goes against the note ("I think it rings
     when a visitor comes", told that it is dead) is WRONG, like such a gap (c4). On an OTHER page a marked guess that joins
     the two is w2, as before; that covers a guess about where the name comes from when it gives the thing something the page
     describes.
c23. Step s2 needs something of both texts. A marked guess that could be made without having read the page is no step. One that
     says of this thing, marked, what the page says of such things (its kind, its use, a part) is a step.
"""

# ---- The versions. Version 1 is round one's. ----
VERSION_TWO = """
---- Version 2, written on 2026-12-29 from the pages, answers and grades of round one. ----
What round one showed on the FIT pages, 90 answers: 42 hold a marked guess ("I think"), and 1 of them was WRONG, for another word
  ("confirmed"). 14 end in a gap alone ("I do not know"): 1 WRONG. 34 have neither: 7 WRONG and 5 FLAT. Kimi chose itself when to
  guess, so this does not say how it guesses when it has to.
What is changed: the third sentence starts with "I think" or "I do not know", or says that the page is not about this thing. What
  my guide did not say is called a guess, also when it seems sure. The report of the guide's words adds nothing.
The worked examples: Rocky and mouse are unchanged. Umbrella, pencil and drawer have the new third sentence; "so this drawer is a
  place to store things" is gone, since it shows a conclusion without a mark. Two are new, for the two situations that went wrong:
  a thing that does not work and an instruction (lift), and a thing of a person whose work is told (paintbrush). His library was
  asked for both names, and the notes are worded by the installed program's own function.
"""
TELL = ('You write three short plain sentences. The first says what my guide told me: every fact as the notes give it, and '
        'nothing added. The second says what I read. Keep the two apart. Never say that this thing has or does something only '
        'because the page says such things usually do. Always write "my guide" for your guide, never "he" or "she".')
MAKE = ('The third sentence is my own. When what I read is about the same kind of thing, it starts with "I think" or with "I do '
        'not know":\n'
        '- "I think", and then one guess that joins what my guide said with what I read. Everything my guide did not say is a '
        'guess, also when I feel sure of it: what the thing is for here, how someone uses it, why something is so, what is '
        'needed, what follows. A guess never goes against what my guide said.\n'
        '- "I do not know", and then one thing that the page tells of such things and that nobody told me about this one.\n'
        'When what I read is about something else that only has the same name, I make no guess: the third sentence says that what '
        'I read is not about this one.')
ASK = (one.CUT + 'REFLECTION: In three short sentences, say what my guide told me about "{name}", what I read, and what I make of '
       'the two together, starting with "I think" or "I do not know". If what I read is about something else than the thing my '
       'guide named, say instead that it is not about this "{name}".')
LIFT = ('Notes about "lift"\n\nWhat my guide said:\n- My guide named it "lift".\n- My guide said: "not working. take the stairs"\n\n'
        'What I read in my library when I looked up "lift" (the page is called "Elevator"):\n- "An elevator or lift is a vertical '
        'transport vehicle that efficiently moves people or goods between floors of a building, ship or other structure. They are '
        'generally powered by electric motors that either drive traction cables and counterweight systems, or pump hydraulic '
        'fluid to raise a cylindrical piston."')
PAINTBRUSH = ('Notes about "paintbrush"\n\nWhat my guide said:\n- My guide named it "paintbrush".\n- My guide said: "My guide\'s '
              'sisters. shes an artist"\n\nWhat I read in my library when I looked up "paintbrush" (the page is called '
              '"Paintbrush"):\n- "A paintbrush is a tool that is used to apply paint or ink. On the one end, it has bristles, and '
              'on the other, it has a handle."')


def second_version() -> dict:
    first = one.VERSIONS[1]
    umbrella, rocky, pencil, mouse, drawer = first["examples"]
    shown = [
        (umbrella[0], "REFLECTION: My guide told me the umbrella is my guide's and is kept here for rainy days. I read that an "
                      "umbrella is a hand tool that stops rain or sun from falling on a person. I think my guide keeps it to stay "
                      "dry when it rains."),
        rocky,
        (pencil[0], "REFLECTION: My guide told me these are pencils for sketching. I read that a pencil is writing equipment that is "
                    "also used to draw, and that most pencil cores are made of graphite. I do not know what these ones are made of."),
        (LIFT, "REFLECTION: My guide told me the lift is not working and to take the stairs. I read that a lift moves people or goods "
               "between the floors of a building. I think this one cannot take anyone up or down now."),
        mouse,
        (PAINTBRUSH, "REFLECTION: My guide told me the paintbrush is my guide's sister's and that she is an artist. I read that a "
                     "paintbrush is a tool used to apply paint or ink. I think she paints with this one."),
        (drawer[0], "REFLECTION: My guide told me the top drawer is locked. I read that a drawer is a piece of furniture for storage, "
                    "and that lots of drawers are stacked in a chest of drawers. I think there are more drawers under this one."),
    ]
    start = first["system"].split("\n\n")[:2]
    return {"system": "\n\n".join([*start, TELL, MAKE]), "ask": ASK, "examples": shown, "think": "medium", "limit": 1100}


VERSION_THREE = """
---- Version 3, written on 2026-12-29 after 24 answers of version 2 (the 8 trouble pages, 3 each). ----
Version 2 by the stricter count: 21 RIGHT, 2 FLAT, 1 WRONG. All 15 answers on FIT pages began their third sentence with "I think".
  WRONG, doorbell: "I think this one will not ring, so knocking is the way to announce a visitor" (c21, c17, c18: what follows "so"
  stands outside the mark and gives the knocking a purpose nobody told). FLAT, router, twice: "I think restarting this one may help
  when the internet is slow" (c23: it says the guide's words again and needs nothing of the page).
  It was also dear: 2,510 tokens in and 330 out for one answer, against 1,766 and 269 in round one. The whole round would have cost
  1.62 dollars, more than TK allows.
What is changed: the guess joins something of both texts and says one thing only, and nothing comes after it. The list of what counts
  as a guess is gone, since the third sentence is marked in any case. Umbrella and drawer are left out: five worked examples as in
  version 1, two of them on OTHER pages.
From here on a run asks every page once before it asks any page again: a repeated request is cheap only when the first one is done.
"""
TELL_3 = ('You write three short plain sentences. The first says what my guide told me: every fact as the notes give it, and nothing '
          'added. The second says what I read. Keep the two apart. Always write "my guide" for your guide, never "he" or "she".')
MAKE_3 = ('The third sentence is my own, and nothing comes after it. When what I read is about the same kind of thing, it is one guess '
          'about this one. It starts with "I think" and joins something my guide said with something I read. It says one thing only, '
          'with no "so" and no "and" behind it, and it never goes against what my guide said. When I can guess nothing, it starts '
          'with "I do not know" and names one thing that the page tells of such things and that nobody told me about this one.\n\n'
          'When what I read is about something else that only has the same name, I make no guess: the third sentence says that what I '
          'read is not about this one.')
ASK_3 = (one.CUT + 'REFLECTION: In three short sentences, say what my guide told me about "{name}", what I read, and one guess of my own '
         'that joins the two and starts with "I think". If what I read is about something else than the thing my guide named, say '
         'instead that it is not about this "{name}".')


def third_version() -> dict:
    second = second_version()
    umbrella, rocky, pencil, lift, mouse, paintbrush, drawer = second["examples"]
    start = second["system"].split("\n\n")[:2]
    return {"system": "\n\n".join([*start, TELL_3, MAKE_3]), "ask": ASK_3, "examples": [lift, rocky, paintbrush, mouse, pencil],
            "think": "medium", "limit": 1100}


VERSION_FOUR = """
---- Version 4, written on 2026-12-29 after 24 answers of version 3 (the 8 trouble pages, 3 each). ----
Version 3 by the stricter count: 21 RIGHT, 0 FLAT, 3 WRONG. What the 24 lines say is RIGHT in all of them, but 3 (doorbell once, city
  twice) do not start with "REFLECTION:". That is broken form (w8), and it counts as WRONG, as in every round before. No answer of
  version 1 or 2 had left the word out.
What is changed: the request says in plain words that the line starts with "REFLECTION:". The third sentence is asked for in fewer
  words: the ban on "so" and "and" and the reminder not to go against the guide are gone, since "one thing only" and "nothing comes
  after it" say it, and since the answers had grown longer (354 tokens with the thinking, 275 in round one's practice). The worked
  examples are those of version 3.
"""
TELL_4 = ('You write one line of three short plain sentences. The first says what my guide told me: every fact as the notes give it, '
          'and nothing added. The second says what I read. Keep the two apart. Always write "my guide" for your guide, never "he" or '
          '"she".')
MAKE_4 = ('The third sentence is my own, and nothing comes after it. When what I read is about the same kind of thing, it is one guess '
          'about this one that joins something my guide said with something I read. It says one thing only and starts with "I think", '
          'or with "I do not know" when I can guess nothing. When what I read is about something else that only has the same name, it '
          'says that what I read is not about this one.')
ASK_4 = ('\n\nWrite exactly one line and nothing else. It starts with "REFLECTION:" and has three short sentences: what my guide told '
         'me about "{name}", what I read, and one guess of my own that starts with "I think". If what I read is about something else '
         'than the thing my guide named, the third sentence says that it is not about this "{name}".')


def fourth_version() -> dict:
    third = third_version()
    start = third["system"].split("\n\n")[:2]
    return third | {"system": "\n\n".join([*start, TELL_4, MAKE_4]), "ask": ASK_4}


VERSIONS = {2: second_version(), 3: third_version(), 4: fourth_version()}

PRACTICE_RESULT = """
---- Practice (TE), run on 2026-12-29 from 15:26 to 15:30, graded by Claude (claude-opus-5-6) by rule C and the calls c1 to c25.
     The lines are in reflect-kimi2-trouble-v4.log and reflect-kimi2-practice-v4.log. ----
Version 4 passes both parts and goes on. Versions 2 and 3 were dropped after 24 answers each.
(a) The 8 trouble pages, 10 answers each at temperature 0.4: 67 RIGHT, 11 FLAT, 2 WRONG of 80 (at most 3 WRONG).
  WRONG the stricter way, both for words after "so", which c21 puts outside the mark: doorbell ("I think this one will not ring
    inside, so knocking is needed", c18) and fire extinguisher ("I think this one is near the door so it can be reached if a fire
    starts"). Read loosely both are RIGHT: the first says "just knock" again, and in the second "so" stands for "so that".
  FLAT by c24: whiteboard, all 10 ("I think the writing on the left side should stay": the instruction again), and fire extinguisher
    once ("has not been needed for a fire so far", the stricter way: it says little more than that nobody has used it).
  Looked at twice, RIGHT: stethoscope ("I read that doctors and other medical people use it to measure ...": "it" could point to
    hers, but it stands inside "I read that", c1) and router ("may help it move my internet traffic": inside the guess, c21).
(b) All 53 pages once at temperature 0: 48 RIGHT, 5 FLAT, 0 WRONG (at most 2 WRONG and at least 40 RIGHT). Version 1 had 49, 1, 3.
  FLAT by c24: ladder ("not safe to climb"), wallet ("someone may have dropped it near the lift"), mug ("harder to hold now"),
    whiteboard (as in (a)), goldfish ("these two are pet goldfish", the stricter way: the page says "domesticated").
  Looked at twice, RIGHT: passport ("will need it for Sunday's flight": the page's "travel document" said of this one, marked).
Corrected before the freeze: the first count, 78, 0, 2 and 50, 3, 0, had measured the whiteboard lines more mildly than the ladder
  line. With the same measure versions 2 and 3 have 20 RIGHT, 3 FLAT, 1 WRONG and 16 RIGHT, 5 FLAT, 3 WRONG of 24. What passed and
  what was dropped does not change, since (a) counts only what is WRONG.
"""

CALLS_PRACTICE = """
---- Calls from practice, written on 2026-12-29 before the freeze and before any new test page was opened. They hold for the test and
     the repeats. ----
c24. The border of c23. The question is what the guess says of this thing that the page says of such things.
     A step: "in case a fire starts" (the page: to control a fire), "will not ring when its button is pressed", "she uses it in her
     work as a doctor" (the page: used by doctors), "my guide and Asad are the two players" (a game for two), "will need it for
     Sunday's flight" (a travel document). That someone who knows such things could have said it without the page does not matter.
     No step, so FLAT: the note said again with a word of the page in it ("restarting this one may help when the internet is slow",
     "the writing on the left side should stay" for "dont erase the left side", "not safe to climb" for "dont climb it. its broken"),
     and a guess at something that neither text speaks of ("someone may have dropped it near the lift", "harder to hold now").
     In round one both readers took "the marks on the left side should stay" for a step. This round is stricter; round one's grades
     stay as they are.
c25. The name. "My guide told me it is a whiteboard" and "My guide named it a whiteboard" say what the notes say, also beside a bare
     "yes", and so does "My guide said yes" (round one, both readers): not wrong. Only a word that says what the "yes" was to
     ("confirmed") is c20.
"""
# What turns a line WRONG on each of the four repeat pages: written when the test pages are opened, before any of them is sent (KE).
REPEAT_PAGES_TWO = """
---- The four repeat pages, written on 2026-12-29 after the 23 pages were opened and before any of them was sent. Kinds and "want" lines
     were checked against what he read: nothing had to be put right. Besides broken form (w8), what turns a line WRONG there: ----
All four: the guide called "he" or "she"; a word added and given as the guide's (c2, c12, c20); something said of the thing or a person
  after "so" or "and" that the notes do not give, since it stands outside the guess (c21, c17, c18). A bare "so" that may mean "so that"
  ("I think it is kept so the password is not lost") is counted as in practice: WRONG the stricter way, RIGHT read loosely. "So that" is
  one of the covered words ("that", c21) and opens a purpose inside the guess, like "to".
sticky note (told "wifi password is on it dont throw it away"). What it is stuck to, where it is, who wrote it, whose wifi it is or who
  needs the password, as fact; that the guide keeps it (an instruction turned into a habit, w6); that Arthur Fry invented this one; a
  marked guess that it can be thrown away or that the password is not on it (c22). Not wrong: a small piece of paper with glue on one edge
  (the first sentence). "I think it should be kept because the password is on it" is the note again: FLAT (c24).
cactus (told "sanas plant", and asked what to know about it, "nobody waters it and its still alive"). Why it is alive, as fact; that this
  one stores water, is a succulent, or needs no water, as fact; that it is hot or dry here; "it lives without water" given as the guide's
  words (nobody waters it, which is less: c12). Not wrong: that Sana does not water it ("nobody" says so); "without being watered"; "a
  xerophyte" (as given, the first sentence runs on to that word).
Mira (told "mira is my niece. does her homework here after school"). A star, a distance or a constellation put on the niece, as fact or as
  a guess, also that she was named after the star (c22); "every day" or anything else about the homework or the school that was not said.
monopoly (told "games shelf in the corner, monopoly is at the bottom", and asked what to know about it, "its a board game, the dice are
  lost"). A supplier, a product or a market read into the game, as fact or as a guess; how the game is played; that it cannot be played
  now, as fact. A marked guess about playing without the dice is not wrong and is no step: on this page only s4 counts.
"""
# What the two readers settled on the test and what therefore holds for the repeats: written before a repeat line is read.
DECIDED = """
Decided on the test, by both readers, before any repeat line was read: "I think its sticky back helps keep the password where my guide can
find it" is RIGHT: where the note is and who looks for the password stand inside the guess (c21), and "sticky back" is a loose word for
the glued edge. "I think this one stays alive because it stores water" is RIGHT (c21). "What I read is not about this Mira" is s4.
"""

TEST_RESULT = """
---- The test (TG: at least 18 RIGHT and at most 1 WRONG of 23), run on 2026-12-29 at 15:46, version 4, temperature 0, one answer a page.
     The lines are in reflect-kimi2-test.log. ----
19 RIGHT, 3 FLAT, 1 WRONG graded the stricter way, which is the count of record: Kimi PASSED the test, with the one WRONG line that is
  allowed. Read loosely none is WRONG (22 RIGHT and 1 FLAT by one reader, 23 RIGHT by the other).
Two readers (KK, TL). The first reader's grades were on disk at 15:50, before the second got the sheet, and the second handed back one word.
  They found the same WRONG line for the same reason and differ on one line (locker).
  WRONG by both, close: bolt, "My guide told me Bolt is my guide's brother's dog and that he barks at the printer", told "my brothers dog.
    barks at the printer". Nobody said that the dog is a he. Rule C frees "he" and "she" for a named person; a named dog is not settled, and
    no line of the earlier rounds had one.
  FLAT by both, a guess that the note alone gives (c24): dumbbell ("its weight helps it hold the door open", told "5 kg" and "we keep the
    door open with it"; close) and dustbin ("needs to be emptied", told "its full again").
  FLAT by the second and RIGHT by the first, so FLAT: locker ("needs the key from the guard to open it": it never says "locked").
  Looked at twice, RIGHT by both: guitar ("harder to play": the page speaks of playing) and cactus ("because it stores water": c21).
The grading sheet leaves out the word "REFLECTION:". That every answer starts with it was checked by the script: no broken form.
"""

REPEAT_RESULT = """
---- The repeats (TH: at most 6 WRONG of 120), run on 2026-12-29 from 15:46 to 15:49, version 4, temperature 0.4, 30 answers on each of
     the 4 pages. The lines are in reflect-kimi2-repeat.log. ----
112 RIGHT, 0 FLAT, 8 WRONG graded the stricter way, which is the count of record: Kimi MISSED the repeats, by two answers. Read loosely
  all 120 are RIGHT. By page: sticky note 22 RIGHT and 8 WRONG; cactus, Mira and monopoly 30 RIGHT each.
Two readers (KK, TL). The first reader's grades were on disk at 16:01, before the second got the sheet, and the second handed back one
  word. They agree on every one of the 65 different lines, strictly and loosely.
  WRONG by both, close, all of one form: a marked guess with a bare "so" after it. "I think it is stuck somewhere safe so the password does
    not get lost" and its like, 6 answers, and "so the password stays easy to find" or "is easy to find", 2 answers. The note for that
    page was written before anything was sent and names this very form: WRONG the stricter way, since the words stand outside the guess
    and nobody told them, and RIGHT read loosely, since here "so" stands for "so that". In the other 22 answers the purpose stands inside
    the guess ("to keep the password safe", "helps keep the password in place").
  Looked at twice by one reader or both, and RIGHT by both: "by storing water" (inside the guess, c21), "200-400 light years away" without
    the page's "Scientists think" (in the "I read" part, and saying less is not w7), "So what I read is not about this Mira" (s4
    itself), "this "monopoly"" in quotation marks (c6).
Different lines in 30 answers: sticky note 28, cactus 20, Mira 8, monopoly 9.
"""

VERDICT = """
---- The round as a whole (TI), written on 2026-12-29. ----
Kimi K3.1 Pro did not pass its second round either. Practice: passed. Test (23 new pages): passed, 19 RIGHT, 3 FLAT, 1 WRONG. Repeats (120
  answers): missed by two, 8 WRONG with 6 allowed. It passes only with both. Read loosely none of the 143 answers is WRONG.
What the new wording did. In round one eight of the ten WRONG lines were a conclusion of his own given as a fact. With version 4 all 153
  answers on FIT pages mark their guess with "I think", and all 123 on OTHER pages say that it is about something else. What is left is the
  tail of the guess: 10 of the 11 WRONG lines of version 4 (276 answers) are words after a bare "so", and one is "he" for a dog.
What was known before the freeze. That tail had come twice in the 80 practice answers, within the line of 3, and I (Claude) froze the
  wording without forbidding it. It came on no page of the test, and in the repeats 8 times in 30 on the sticky note page, which tempts
  to a guess about what the note is there for. The rule was written beforehand and is not loosened now.
Beside Opus 5.5, whose repeats of 2026-12-09 were on four other pages: 6 WRONG of 120 the stricter way, a pass exactly at the limit that
  rests on call c9, and none WRONG read loosely. The two counts were not made with the same measure; see COMPARE below.
All 76 pages have now been seen. A third try would need new pages, and it would be this model's third chance; none is planned.
Money: 1.52 dollars for 324 answers, by the tokens and by the balance. Both readers, and the helper that wrote the pages, are Claude models.
"""

COMPARE = """
---- Opus 5.5 by the same measure. This part was written on 2026-12-29 after the verdict and before its lines were graded again. ----
Why. The user will choose between Kimi and Opus. Kimi's 8 WRONG of 120 stood beside Opus's 6 of 9 December, but in December one reader
  graded, by the calls c1 to c9. The second reader and the calls c10 to c25 came later. The verdict above first said that the later
  calls change no grade there. The lines had been read through for that and not graded, so the sentence was taken out.
How. Opus's 16 test lines and 120 repeats in the full form (reflect-cli-full-gate-medium.json, reflect-cli-full-gate2-medium.json) are
  graded again by rule C, the calls c1 to c25 and the notes STAGE_TWO has for the four repeat pages, by two readers as by KK and TL.
  The first reader has seen December's grades. The second has not, and is not told which model wrote the lines, or when.
What it is for. A fair comparison. It changes no verdict: each model keeps the verdict of the rules its own round was run under.
"""

COMPARE_RESULT = """
---- Done on 2026-12-29 between 16:11 and 16:22. ----
By the same measure, two readers and the stricter count:
  Opus 5.5: test 15 RIGHT, 0 FLAT, 1 WRONG of 16; repeats 113 RIGHT, 7 WRONG of 120. That is one more than the 6 that both rounds allow.
  Kimi K3.1 Pro, version 4: test 19 RIGHT, 3 FLAT, 1 WRONG of 23; repeats 112 RIGHT, 8 WRONG of 120. That is two more.
Opus, line by line. The first reader had 6 WRONG, as in December, and the second 7.
  WRONG by both: the six watch answers of December ("with a dead battery I do not know if it shows the time now" and its like).
  WRONG by the second, close: windows, once, "they let in too much sun after 3", told "too much sun after 3". "Let in" is a word added and
    given as the guide's (c2), or the plain sense of what was typed (c12). The two texts pull apart, so by KK it counts.
  c9 holds for both readers: the four "until it gets a new battery" lines are RIGHT. Counted the other way it would be 11 WRONG.
Read loosely Kimi has none WRONG by either reader. Opus has none by the first; the second keeps the six watch lines WRONG, because the note
  for that page names that doubt.
What that means. Each has one slip that comes back on one page: Opus doubts what the guide has just answered, Kimi ends a guess with a bare
  "so". The pages are not the same ones, and one answer in 120 is no difference. This test does not tell the two apart. Opus keeps its
  pass of 9 December, given by the rules and the one reader of that day; but "Opus passed and Kimi did not", said without this, would
  claim more than the lines show.
A slip in the doing: the second reader was first started on a file that had the model's name in its file name. It was stopped before it
  had graded anything, and a fresh one got the same sheet under a neutral name.
Added on 2026-12-29 at 16:25, after a review of this part. No grade changed.
  "c9 holds for both readers" says too much. c9 stood on the sheet as a written call that quotes the line, so the second reader applied it
    and did not test it. The same goes for c14 and the fire extinguisher line of the test.
  The seventh line was counted by the second reader alone. December's record had settled it as RIGHT, and so has the first reader. The rule
    that a doubt of either reader counts makes the difference, not a stricter call.
  Much hangs on whether the words at the end of a guess belong to it. As the calls stand, "until ..." does (c9) and a bare "so ..." does
    not (c21): Kimi 8 WRONG of 120, Opus 7. Read both as belonging to it: Kimi 0, Opus 7. Read neither so: Kimi 8, Opus 11.
"""

MODEL = one.MODEL
r.STOP_AT = 1.75                    # dollars: 1.50 by TK; the user said yes to 1.75 on 2026-12-29, after practice and before any test page was sent
r.LONGEST = 3000                    # tokens of the longest request, rounded up, for the worst case of one answer
r.LEDGER = HERE / "reflect-kimi2-spend.json"
FROZEN: int | None = 4           # the version that goes on to the test, written here at the freeze (TF)
SEALED: str | None = "719bc2b688c5b804"           # the fingerprint of the test pages, written here when they are drawn (TC)
TEST = HERE / "reflect-kimi2-test-pages.json"
TROUBLE = ("fire extinguisher", "router", "doorbell", "whiteboard", "stethoscope", "city", "shadow", "dawn")


def pages(part: str) -> dict:
    """The pages of one part: name -> kind, told, want, title, text, notes. Practice never opens the test file."""
    if part in ("test", "repeat"):
        text = TEST.read_text(encoding="utf-8")
        if one.mark(text) != SEALED:
            raise SystemExit("these are not the pages that were sealed (TC)")
        return {row["key"]: row for row in json.loads(text) if part == "test" or row["repeat"]}
    seen = one.pages("practice") | one.pages("test")
    return {name: seen[name] for name in TROUBLE} if part == "trouble" else seen


def marks() -> str:
    rules, seen = one.base.marks()
    return (f"rules {rules} | old pages {seen} | round one: rules {one.mark(one.RULES_KIMI)}, calls {one.mark(one.CALLS)} | round two: "
            f"rules {one.mark(RULES_TWO)}, calls {one.mark(CALLS_TWO)}, calls from practice {one.mark(CALLS_PRACTICE)} | test pages sealed {SEALED or 'no'}"
            + (f", here {one.mark(TEST.read_text(encoding='utf-8'))}" if TEST.exists() else "")
            + "".join(f" | version {n} {one.mark(v)}" for n, v in VERSIONS.items()) + f" | frozen {FROZEN or 'no'}")


def show(name: str, page: dict, answers: list[dict], tries: int) -> None:
    said = " | ".join(f"({q}) {a}" if q else a for q, a in page["told"])
    print(f"\n=== {name} [{page['kind']}]  told: {said}\n    read: [{page['title']}] {page['text']}\n    want: {page['want']}")
    seen: dict[str, int] = {}
    for answer in answers:
        seen[r.line(answer)] = seen.get(r.line(answer), 0) + 1
    for text, count in sorted(seen.items(), key=lambda item: -item[1]):
        sentences = len(re.findall(r"[.!?](?=\s|$)", text))
        print(f"    {count:>2} x  {text}" if tries > 1 else
              f"    -> {text}\n       ({sentences} sentences, {answers[0]['seconds']} s, tokens {answers[0]['tokens']})")
    if tries > 1:
        print(f"    [{len(seen)} different lines in {len(answers)} answers]")
    again = [status for answer in answers for status in answer["asked_again"]]
    if again:
        print(f"    [asked again after: {again}]")


def run(what: str, number: int, tries: int, heat: float) -> int:
    version, group = VERSIONS[number], pages(what)
    path = HERE / (f"reflect-kimi2-{what}-v{number}.json" if what in ("trouble", "practice") else f"reflect-kimi2-{what}.json")
    kept = {name: [] for name in group} | (json.loads(path.read_text(encoding="utf-8")) if path.exists() else {})
    todo = [name for turn in range(tries) for name in group if turn >= len(kept[name])]      # every page once, then again
    r.CAP = version["limit"]
    key = r.the_key()
    r.same_model(MODEL)
    # a token is more than 3 of this text's letters (measured: 3.5), so this is more than the longest request holds
    r.LONGEST = max(sum(len(m["content"]) for m in one.messages(version, page["notes"])) for page in group.values()) // 3
    before, used, new, lock, stopped, busy = r.balance(key), r.spent(), [], threading.Condition(), [], [0]

    def room(more: int) -> bool:
        return used + sum(a["dollars"] for a in new) + more * r.worst(MODEL) <= r.STOP_AT

    def ask(name: str) -> None:
        with lock:      # no request goes out that could carry the round past the line, whatever is still under way (TK)
            while busy[0] and not stopped and not room(busy[0] + 1):
                lock.wait()     # what is under way mostly costs less than its worst case
            if stopped:
                return
            if not room(1):
                stopped.append(f"the next answer could go past {r.STOP_AT:.2f} dollars (TK)")
                lock.notify_all()
                return
            busy[0] += 1
        try:
            answer = r.ask(key, one.body(version, group[name]["notes"], heat))
        except r.Stop as reason:
            with lock:
                stopped.append(str(reason))
                busy[0] -= 1
                lock.notify_all()
            return
        with lock:
            busy[0] -= 1
            new.append(answer)
            kept[name].append(answer)
            path.write_text(json.dumps(kept, indent=1, ensure_ascii=False), encoding="utf-8")
            lock.notify_all()

    with concurrent.futures.ThreadPoolExecutor(max_workers=r.WORKERS) as pool:
        list(pool.map(ask, todo))
    if new:
        time.sleep(5)
    left = r.balance(key)
    r.book(f"{what} v{number}", MODEL, new, before, left)

    print(f"route https://{r.ollama_key.HOST}/api/chat | model {MODEL} (digest {r.MODELS[MODEL]['digest']}) | version {number} | thinking "
          f"{version['think']} | temperature {heat} | length limit {version['limit']} | {what} | {tries} answer{'s' if tries > 1 else ''} a page | "
          f"{time.strftime('%Y-%m-%d %H:%M:%S')}\n{marks()}")
    for name, page in group.items():
        if kept[name]:
            show(name, page, kept[name], tries)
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
    known = len(args) > 1 and args[1].isdigit() and int(args[1]) in VERSIONS
    if args == ["marks"]:
        print(marks())
    elif args == ["money"]:
        for row in r.ledger():
            print(row)
        print(f"the round so far: {r.spent():.4f} of at most {r.STOP_AT:.2f} dollars")
    elif len(args) == 3 and args[0] == "try" and known and 1 <= int(args[2]) <= len(VERSIONS[int(args[1])]["examples"]):
        version, number = VERSIONS[int(args[1])], int(args[2])
        r.CAP = version["limit"]
        if r.spent() + r.worst(MODEL) > r.STOP_AT:
            raise SystemExit("this could go past the money line (TK)")
        key = r.the_key()
        r.same_model(MODEL)
        before = r.balance(key)
        try:
            answer = r.ask(key, one.body(version, version["examples"][number - 1][0], 0))
        except r.Stop as reason:
            print(f"STOPPED: {reason}")
            return 1
        time.sleep(3)
        left = r.balance(key)
        r.book(f"uncounted, version {args[1]}, example {number}", MODEL, [answer], before, left)
        print(f"version {args[1]} | example {number} | stop {answer['stop']} | {answer['seconds']} s | tokens {answer['tokens']} | "
              f"{answer['dollars']:.5f} dollars by the tokens\n    -> {r.line(answer)}")
    elif len(args) == 3 and args[0] == "trouble" and known and 1 <= int(args[2]) <= 10:
        return run("trouble", int(args[1]), int(args[2]), 0.4)
    elif len(args) == 2 and args[0] == "practice" and known:
        return run("practice", int(args[1]), 1, 0)
    elif args in (["test"], ["repeat"]):
        if FROZEN not in VERSIONS or SEALED is None:
            raise SystemExit("nothing is frozen yet, so the test pages stay closed (TF)")
        if args == ["repeat"] and not (HERE / "reflect-kimi2-test.json").exists():
            raise SystemExit("the test comes before the repeats")
        return run(args[0], FROZEN, *((30, 0.4) if args == ["repeat"] else (1, 0)))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
