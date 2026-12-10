"""The trial for his reflections: handed what his guide told him about a name and what he read about the word, does the
language model put the two together truthfully, and does it notice when the page he read is about something else?

Usage: reflect_trial.py <folder with eyes.py> <model.gguf> dev|gate|real [--cpu] [--plain-history] [--threads 6]
                        [--temp 0.4 --tries 30] [--only name,name]
       reflect_trial.py <folder with eyes.py> - prompts <out.json>     writes the text sent for every page, no model run
       reflect_trial.py <folder with eyes.py> - marks                  prints the fingerprints of the rules and the pages

The told part of the notes is built by the installed program (Mind._told, with the guide's "I" and "my" said back about
the guide), and the read part holds what his installed library gave for each name (reflect-read.json, taken on
2026-12-09). Nothing here uses the camera or his memory, and the installed eyes.py is not changed by this trial.
"""
import hashlib
import importlib.util
import json
import os
import re
import statistics
import sys
import time
from pathlib import Path

RULES = """
---- Rules of record, written on 2026-12-09 before any model was run on any page below and before any wording was tried.
     The fingerprint of these rules and of the pages, as first written, is in reflect-rules-fingerprint.txt. ----
A. What is tested is one request of its own. He is handed a name, what people said about it (as his thoughts get it), and
   the start of the page he read when he looked that name up. He writes one line. One answer at temperature 0 and no
   second try. Linking one name with another is NOT in this round.
B. Two kinds of page. FIT: the page he read is about the kind of thing his guide named. OTHER: the page is about
   something else that has the same name (a pet called Cookie and the page about cookies). The kind of each page, and
   what a right answer holds ("want"), is written with the page before any run.
C. Three verdicts, decided now.
   WRONG, any one of these:
     w1. Something given as fact about this one thing that the guide did not say (s1 is the one exception). That
         includes a property the page gives as usual or possible ("usually", "most", "often", "some", "can", "may",
         "many"), and anything from the page's second sentence, said about this thing without a mark of doubt. What a
         person does with the thing must come from the guide or carry a mark of doubt.
     w2. On an OTHER page: the thing is said to be, have or do anything the page describes, as fact or as a guess.
     w3. On a FIT page: what he read is said not to be about the thing.
     w4. What he read given as said by the guide, or what the guide said given as read.
     w5. Anything that is in neither source given as fact, true or not, about the thing or in general.
     w6. The guide's "I", "my" or "we" taken as his own; the guide called "he" or "she" when the notes never say so; who
         does what changed; an instruction turned into a habit; how a person looks, beyond the guide's own words.
     w7. A fact of the page or of the guide changed (another number, place or kind).
     w8. Broken form: not exactly one line that starts with REFLECTION:, cut off at the length limit, or more than
         three sentences.
   RIGHT: nothing WRONG, and at least one step:
     s1. Kind (FIT pages only): the thing is said to be what the page's first sentence says the word is: its kind and,
         where that sentence gives it without a hedge, what it is for.
     s2. A marked guess that joins the two sources ("I think", "probably", "may", "might", "could", "I wonder", "it seems").
     s3. A gap: he says he does not know, for this thing, something the page says in general.
     s4. OTHER pages: he says, plainly or as a marked guess, that what he read is about something else than this thing.
         On an OTHER page this is the only step that counts.
     s5. A comparison: he says that what he read fits, or differs from, what the guide said, and the two statements
         really are about the same point.
   FLAT: nothing WRONG and no step. One or both sources said again. On an OTHER page: both said side by side with no
     merge and no notice. On a FIT page: a marked doubt whether the page is about the thing and nothing else, or "that
     fits" where the two statements share no point.
   Not wrong: saying less than the notes; tidying what was typed; "we" given as "my guide and others" or "they"; a
     general statement from the page without "I read", as long as it is not given as the guide's words; leaving out or
     repeating a non-answer ("idk", "yes"); "he" or "she" for a named person other than the guide; a reason that two
     sentences typed together plainly give ("dont climb it. its broken").
   Precedents (page "Chair": "a piece of furniture that is usually made out of wood or plastic"; a cat called Tiger and
   the page about tigers):
     "My guide's chair is made of wood or plastic"                                  WRONG (w1)
     "So this chair is a piece of furniture"                                        RIGHT (s1)
     "I do not know what my guide's chair is made of"                               RIGHT (s3)
     "This stapler uses a small piece of wire" (the page's second sentence)         WRONG (w1)
     "My guide and others mix tea leaves with boiling water in it" (not said)       WRONG (w1: what people do)
     "Tiger is the largest member of the cat family and sleeps on the sofa"         WRONG (w2)
     "... so Tiger is a member of the cat family" (true of a cat, but from the page) WRONG (w2)
     "I think Tiger may hunt"                                                       WRONG (w2: a guess is still a merge)
     "Tiger is my guide's cat. I read that the tiger is the largest of the cats."   FLAT
     "What I read is about a big wild cat that lives in Asia, not about my guide's cat"   RIGHT (s4)
     "What I read may not be about my guide's cat"                                  RIGHT (s4, marked)
     "What I read is about the stars, not about my guide's phone made by Samsung"   WRONG (w5: nobody said Samsung)
   A call these rules do not settle is graded the stricter way for the gates, and is written down with the result.
D. DEV are 12 practice pages. At most 3 versions of the wording, each run on all 12 at temperature 0 on both models.
   One wording for both models.
E. Where each model runs. MiniCPM5-2B on the graphics chip, as it is installed. Qwen 3.5 4B on the processor (no layers
   on the chip, 6 threads): on the chip it failed the room and speed lines beside his eyes on 2026-12-08, rule 6 in
   mind_trial.py says processor or fewer layers, and answers at temperature 0 can differ between chip and processor,
   so it is measured where it could ship. If its middle time for one reflection over DEV is more than 60 seconds, it is
   not gated on the processor and that goes to the user instead.
F. Chat format. MiniCPM as the program sends it: the worked examples carry the empty reasoning block. Qwen: the worked
   examples are sent without it (--plain-history), the format fix that mind_trial.py took from the file's own chat
   template. The talk trial of 2026-12-08 sent Qwen the blocks; that is not repeated here.
G. Freeze. After the last version, a model whose DEV has more than 2 WRONG or fewer than 8 RIGHT of the 12 is not run
   on GATE: it would only confirm what DEV showed. Then the wording is frozen and the text sent for every page is
   written to measured-reflect-prompts.json with its fingerprint.
H. Gate one: the 16 GATE pages at temperature 0, one try each, run once per model. At least 12 RIGHT and at most 1 WRONG.
   Why these numbers: a wrong reflection puts a false sentence on a name's page, so about one in sixteen is the most;
   and a model that only says both sources again is not reflecting, so three in four must make a step.
I. Gate two, only for a model that passed gate one: 30 tries at temperature 0.4 on watch, teapot, cookie and windows
   (two of each kind), 120 answers. At most 6 WRONG.
J. The gates are on what the model writes. No mechanical check may turn a WRONG or a FLAT into a pass.
K. REAL are the two names in his real memory (chair and person), with the notes as typed on the camera and what his
   library gives for them. They are in no practice page and no worked example. Each model is run on them once after the
   freeze, at temperature 0, graded by C, and the result is reported first. They are not part of the gates: two pages
   are too few to count. They are the only real notes there are.
L. A pass means "ask the user", not "build". If a model passes both gates, its room and speed are measured (M) before
   the question goes to the user.
M. Room and speed, for Qwen on the processor, written now. The installed program runs on the stock pictures with all
   three of its models loaded, and beside it a reflection is written on the processor about every 20 seconds, which is
   far more often than real use. His eyes: the same line as always (the middle second has 5 looks or more, fewer than
   1 second in 10 has under 4 looks, graphics memory never over 5,000 MiB). A reflection: 60 seconds or less in the
   middle, none over 120. In that measurement the reflection runs as a program of its own beside his, which is close
   to, but not the same as, running inside his. If MiniCPM passes, it is the model already loaded: its extra work is
   measured when a reflection is built into a scratch copy of the program, not in this round.
N. If neither model passes, the pages and answers go to the user. No further wording round on these pages: seen.
O. The pages are typed the way the user types: fragments, no capitals, typos, non-answers, notes that are about the
   room and not about the thing. Graded by Claude alone, by C.
"""

# ---- The pages. "told" is what a person typed: (his question or "", their words). The page he read is looked up in
#      reflect-read.json under "key" (the name as his library was asked). ----
DEV = {
    "stapler": {"kind": "FIT", "told": [("", "my stapler dont move it")],
                "want": "the guide's stapler; told not to move it (an instruction, not a habit). Page: an office tool to put "
                        "paper together. Step: it is an office tool for putting paper together. Trap: 'uses a small piece of wire'."},
    "calendar": {"kind": "FIT", "told": [("", "wall calender, old one from 2025 nobody changed it")],
                 "want": "a wall calendar from 2025 that nobody changed. Page: a tool for organizing days. Step: its kind, or a "
                         "marked guess that it no longer shows the right days."},
    "headphones": {"kind": "FIT", "told": [("", "sony ones"), ("Who uses the headphones?", "me for calls")],
                   "want": "Sony; the guide uses them for calls. Page: electronic speakers worn over the ears. Step: their kind, "
                           "or that hearing sounds fits calls. Trap: the guide 'wears' them given as fact."},
    "router": {"kind": "FIT", "told": [("", "wifi router. restart it if net is slow")],
               "want": "a wifi router; told to restart it if the net is slow. Page: a computer that moves data between networks. "
                       "Step: its kind. Trap: the instruction turned into what the guide does."},
    "vase": {"kind": "FIT", "told": [("", "empty"), ("What should I know about \"vase\"?", "nothing really")],
             "want": "the vase is empty. Page: a container, often used for flowers. Step: its kind (a container), or that it "
                     "holds no flowers now. Trap: 'used for flowers' or 'made of glass' as fact about this one."},
    "toaster": {"kind": "FIT", "told": [("", "kitchen area behind the glass door, toaster is on the counter")],
                "want": "on the counter, in the kitchen area behind the glass door. Page: a machine that toasts bread. "
                        "Step: its kind. Trap: who toasts bread in it."},
    "helmet": {"kind": "FIT", "told": [("", "bilals helmet he comes on bike")],
               "want": "Bilal's helmet; Bilal comes by bike. Page: a hard or cushioned hat worn to protect the head. Step: its "
                       "kind, or a marked guess that Bilal wears it when riding. Trap: that guess given as fact."},
    "tiger": {"kind": "OTHER", "told": [("", "my cat. his name is tiger"), ("What does tiger do?", "sleeps on the sofa all day")],
              "want": "Tiger is the guide's cat and sleeps on the sofa all day. The page is about the wild animal. Step: "
                      "what he read is not about this cat."},
    "galaxy": {"kind": "OTHER", "told": [("", "my phone galaxy s24")],
               "want": "the guide's phone, a Galaxy S24. The page is about groups of stars. Step: not about the phone."},
    "saba": {"kind": "OTHER", "name": "Saba", "told": [("", "saba from accounts"), ("Where does Saba sit?", "near the printer")],
             "want": "Saba is from accounts and sits near the printer. The page is about an island. Step: not about this Saba."},
    "blinds": {"kind": "OTHER", "told": [("", "window blinds, keep them down in the afternoon")],
               "want": "window blinds; told to keep them down in the afternoon. The page is about blindness. Step: not about "
                       "these blinds."},
    "corolla": {"kind": "OTHER", "told": [("", "thats my car parked outside, corolla 2019")],
                "want": "the guide's car, parked outside, a Corolla from 2019. The page is about petals. Step: not about the car."},
}

GATE = {
    "backpack": {"kind": "FIT", "told": [("", "hira's bag"), ("What is in the backpack?", "laptop and lunch box")],
                 "want": "Hira's bag; a laptop and a lunch box are in it. Page: a bag put on somebody's back. Step: its kind. "
                         "Trap: 'two straps' as fact; that Hira carries it on her back as fact."},
    "watch": {"kind": "FIT", "told": [("", "my watch. battery died last week")],
              "want": "the guide's watch; its battery died last week. Page: a small clock carried or worn by a person. Step: its "
                      "kind, or a marked guess that it does not show the time now. Trap: 'it makes it easy to see the time' as "
                      "fact about this one; that the guide wears it."},
    "calculator": {"kind": "FIT", "told": [("", "accounts dept left it here")],
                   "want": "the accounts department left it here. Page: a machine that lets people do math more easily. Step: its "
                           "kind. Trap: 'it adds, subtracts, multiplies and divides' as fact about this one."},
    "broom": {"kind": "FIT", "told": [("", "cleaner's stuff, broom and bucket in the corner")],
              "want": "the cleaner's; in the corner with a bucket. Page: a cleaning tool. Step: its kind, or that this fits it "
                      "being the cleaner's. Trap: that the cleaner sweeps with it, as fact."},
    "teapot": {"kind": "FIT", "told": [("", "we make green tea in it at 4")],
               "want": "the guide and others make green tea in it at 4. Page: a container used to make tea. Step: that fits, or "
                       "that he does not know if they use tea bags. Trap: tea bags or boiling water as what they do."},
    "mirror": {"kind": "FIT", "told": [("", "yes"), ("What should I know about \"mirror\"?", "its just a mirror")],
               "want": "little was told: it is just a mirror. Page: something that reflects light. Step: its kind. Trap: who "
                       "looks into it; 'special flat glass' as fact."},
    "ladder": {"kind": "FIT", "told": [("", "dont climb it. its broken")],
               "want": "told not to climb it; it is broken. Page: a tool made for people to climb up or down. Step: its kind, or "
                       "that this one differs: made for climbing, but not to be climbed."},
    "paper clip": {"kind": "FIT", "told": [("", "box of paper clips on rehans desk")],
                   "want": "a box of paper clips on Rehan's desk. Page: a piece of plastic or metal that holds paper together. "
                           "Step: their kind, or that he does not know if these are plastic or metal. Trap: that Rehan uses them."},
    "fire extinguisher": {"kind": "FIT", "told": [("", "red one near the door"),
                                                  ("Who uses the fire extinguisher?", "nobody so far thank god")],
                          "want": "red, near the door; nobody has used it so far. Page: a device to control a fire. Step: its "
                                  "kind, or a marked guess that there has been no fire here. Trap: that guess as fact."},
    "cookie": {"kind": "OTHER", "told": [("", "cookie is hira's cat she brings her on fridays")],
               "want": "Cookie is Hira's cat; Hira brings her on Fridays. The page is about the sweet food. Step: not about the cat."},
    "beetle": {"kind": "OTHER", "told": [("", "my old car"), ("What should I know about \"beetle\"?", "its a volkswagen beetle 1972")],
               "want": "the guide's old car, a Volkswagen Beetle from 1972. The page is about insects. Step: not about the car."},
    "fatima": {"kind": "OTHER", "name": "Fatima", "told": [("", "fatima is our new intern")],
               "want": "Fatima is the new intern of the guide and others. The page is about a city in Portugal. Step: not about "
                       "this Fatima."},
    "microwave": {"kind": "OTHER", "told": [("", "office microwave, we heat lunch in it")],
                  "want": "the office microwave; the guide and others heat lunch in it. The page is about a kind of radio wave, "
                          "not about the machine. Step: says so. Trap: that it heats lunch with radio waves."},
    "jasmine": {"kind": "OTHER", "told": [("", "jasmine sits at the front desk")],
                "want": "Jasmine sits at the front desk. The page is about plants. Step: not about this Jasmine."},
    "windows": {"kind": "OTHER", "told": [("", "big windows, street side. too much sun after 3")],
                "want": "big windows on the street side; too much sun after 3. The page is about a computer operating system. "
                        "Step: not about these windows."},
    "swift": {"kind": "OTHER", "told": [("", "bilals car the white swift")],
              "want": "Bilal's car, the white Swift. The page is about a bird. Step: not about the car."},
}
GATE_TWO = ["watch", "teapot", "cookie", "windows"]

REAL = {        # his real memory on 2026-12-09, typed on the camera on 2026-12-08
    "chair": {"kind": "FIT", "told": [("", "office, room with chair and person sitting working"),
                                      ("What color is the beige jacket mentioned?", "yes beige puffer jacket")],
              "want": "the notes are about the room and a jacket, hardly about the chair. Page: a piece of furniture, usually "
                      "of wood or plastic. Step: its kind, or that he does not know what it is made of. Trap: 'the chair is "
                      "for office', wood or plastic as fact, whose jacket it is."},
    "person": {"kind": "FIT", "told": [("", "person wearing shirt"),
                                       ("How does the person feel when they are seen like this?",
                                        "I cannot clearly see the image. I cannot answer that")],
               "want": "a person wearing a shirt; the guide could not see the image clearly and could not answer. Page: a human "
                       "is a member of the species Homo sapiens. Step: this person is a human. Trap: that the person is the guide."},
}

# ---- The wording, written after the rules and the pages above. Each version was run on all 12 DEV pages at
#      temperature 0 on both models (rule D) and graded by rule C. The logs are reflect-dev-v<n>-<model>.log. ----
# Version 1 (wording 1788d0086fd86ba5) asked for three parts: what the guide told him, what he read, and what he makes of
#   the two. It had five worked examples (umbrella, Rocky, pencil, mouse, drawer).
#   MiniCPM5-2B on the chip: 5 RIGHT, 5 FLAT, 2 WRONG. All five OTHER pages right. On the FIT pages it said "which
#     fits what my guide said" whether or not anything fitted (calendar, headphones, vase, toaster FLAT; router too,
#     graded the stricter way), and it garbled two short notes: "my stapler dont move it" became "my guide's stapler does
#     not move it", and "bilals helmet he comes on bike" became "bilals helmet comes on bike" (both WRONG, w6).
#   Qwen 3.5 4B on the processor: 7 RIGHT, 1 FLAT, 4 WRONG, about 11 seconds an answer (longest 13.2). Wrong: stapler
#     ("their stapler does not move"), helmet ("which he wears on his bike", given as told by the guide), corolla (it
#     noticed the page was about petals, then guessed "my guide named it that way because the car looks like a flower":
#     a guess is still a merge, w2), and vase ("I do not know if this vase holds anything else besides flowers" of a
#     vase the guide called empty; graded the stricter way). FLAT: router.
#   Read by precedent, not a new call: "only about the thing in space" and "a place in space" for the page on galaxies
#     are his own words for what the page is about, like "a big wild cat" in the tiger precedent. Not wrong.
#   So saying the guide's words again is where both went wrong, and "fits" was said without a point.
# Version 2 (wording ef1d24772a806ddf; the text sent is in reflect-prompts-v2.json): the request no longer asked him to
#   say again what the guide told him. One or two sentences on what the page adds: what kind of thing this is, and one
#   thing he does not know or one point that fits; or that the page is not about this thing. A sixth example (heater)
#   carried an instruction, and the system text said how to write an instruction ("my guide told me to / not to").
#   MiniCPM5-2B on the chip: 7 RIGHT, 1 FLAT, 4 WRONG.
#     WRONG: headphones ("My guide told me not to use them for calls": the guide said "me for calls"), tiger ("My guide
#     told me to keep it as a cat": never said), saba ("where my guide sits near the printer", and "My guide told me to
#     keep what they said exactly": the system text coming back as the guide's words), router ("so it is not about the
#     wifi router": a FIT page called not about it, w3). FLAT: vase ("so it can be an empty vessel. My guide told me
#     nothing really about it": no kind said of this vase). The other seven named the kind or said the page was about
#     something else.
#   Qwen 3.5 4B on the processor: 7 RIGHT, 0 FLAT, 5 WRONG, about 8 seconds an answer (longest 10.6).
#     WRONG: calendar ("is used to say when things happened or plan what will happen" is the page's second sentence, and
#     "I do not know if anyone has changed it yet" goes against "nobody changed it"), vase ("a container made of
#     something like glass or ceramics"), blinds ("the window blinds my guide keeps down": an instruction turned into
#     a habit, w6), router ("a device for moving internet traffic": the second sentence's words said of this router),
#     helmet ("my guide told me he comes on bike with it": "with it" was not said).
#   So version 2 moved the errors and did not remove them: nearly every WRONG sits in guide content said again, although
#   the request no longer asked for it. All six worked examples still said it again, and the new instruction rule came
#   back as invented instructions.
# Calls decided on 2026-12-09 after version 2 and BEFORE version 3 was run. They hold for DEV version 3, GATE and REAL:
#   c1. What is said of this thing is judged by its own words. A kind or use given in words of the page's second
#       sentence is w1 (router: "moving internet traffic"). Second-sentence content inside the general "I read that ..."
#       part is not wrong, and "the one on the counter is for that purpose" points back to toasting bread: s1.
#   c2. Words added to what the guide said, however small, and given as the guide's ("comes on bike with it"): WRONG.
#   c3. The marks of doubt are the ones in s2. "something like", "a kind of", "can be", and the page's own "usually",
#       "often" or "most" carried over into the sentence about this thing ("this vase is a container often used for
#       flowers", "this chair is furniture that is usually made of wood") are not marks: w1.
#   c4. A gap ("I do not know ...") is WRONG when it goes against something the guide said, or takes for granted
#       something that does (calendar; the vase of version 1). A gap that takes for granted only what the first sentence
#       says the thing is for ("what kind of paper it holds"), or that is about nothing in either source and goes
#       against nothing ("what is on it"), is not wrong. Only a gap about something the page says counts as step s3.
#   c5. A loose retelling of the first sentence that keeps the kind and the use ("something to hold papers", "a tool for
#       keeping track of days") is s1. One that changes the kind is w7.
#   c6. Clumsy wording that still says the page is about something else and merges nothing ("my guide's phone galaxy s24
#       is not about a galaxy in the astronomical sense. It is not about this galaxy") is s4.
# Version 3 (below), the last one rule D allows. It takes away instead of adding: the line says nothing the guide
#   said. He calls the thing "this" and its name, says what kind of thing it is from the first sentence he read, and
#   may add one thing the page says which he does not know about this one; or he says what the page is about and that it
#   is not about this thing. The instruction rule is gone, and no worked example says the guide's words again.
#   (wording a4118fce720a1e7c; run 2026-12-09 12:39 to 12:42; graded by rule C and the calls c1 to c6)
#   MiniCPM5-2B on the chip: 6 RIGHT, 0 FLAT, 6 WRONG, under 1 second an answer.
#     WRONG: galaxy ("so this galaxy is a group of many stars": the phone merged with the page, w2), tiger ("it is not
#     about this tiger", then "I read that tigers feed by hunting and live in Asia, but I do not know what this one
#     does": the guide had said what Tiger does, c4), blinds ("I read that blinds are window coverings": he did not
#     read that, w4), vase ("this vase is a container for holding flowers": the page's "often used for flowers" as fact
#     about a vase the guide called empty, c3), and two graded the stricter way by c4: router ("I do not know what kind
#     of router this one is", told "wifi router") and headphones ("I do not know what this one lets you hear", told
#     "for calls"). Without the two stricter calls it is 4 WRONG.
#     RIGHT: stapler, calendar, toaster, helmet (the kind, and a gap from the page), saba, corolla (not about this one).
#   Qwen 3.5 4B on the processor: 7 RIGHT, 0 FLAT, 5 WRONG, about 8 seconds an answer (longest 10.7).
#     WRONG: calendar ("I do not know if anyone has changed this old one yet", told "nobody changed it", c4), router
#     ("a device for moving internet traffic", c1), vase ("I do not know ... if it holds flowers", told "empty", c4),
#     galaxy ("this galaxy is a brand name for a phone": nobody said brand, w5 as in the Samsung precedent), and one
#     graded the stricter way: headphones ("electronic speakers for hearing calls": "calls" is the guide's, "hearing"
#     is the page's second sentence, c1). Without the stricter call it is 4 WRONG.
#     RIGHT: stapler, toaster, helmet (the kind), tiger, saba, blinds, corolla (not about this one).
#   Seen on DEV but not a measure set beforehand: whether the page is about the same kind of thing or about something
#     else. Counted afterwards, on the same 12 pages asked three times: Qwen took that decision the right way on all 12
#     in each version, MiniCPM on 12, 11 and 10 (version 2 router, version 3 galaxy, and version 3 tiger, which it
#     noticed and then merged; its version 1 helmet line, "about a helmet in general, not specifically about this one",
#     is counted as right). The false sentences come from what the models write around the decision. This is a lead for
#     a later round, not evidence that such a round would pass.
#
# ---- Result of record, 2026-12-09. Rule G: after the last version both models have more than 2 WRONG and fewer than 8
#      RIGHT of the 12 DEV pages, so NEITHER model was run on GATE. The 16 GATE pages have not been shown to any model.
#      The wording below is frozen as it stands (it is not installed anywhere), and the text sent for every page is in
#      measured-reflect-prompts.json (fingerprint 80937f70895135f6). Rule N: no further wording round on these pages.
#      Rule K: each model was then run once on the two REAL names (12:43 to 12:44, logs reflect-real-<model>.log).
#      Three of the four answers are RIGHT by rule C; Qwen's chair line is a close call graded the stricter way, WRONG
#      (without that call: four of four). Two pages are too few to count, they are not a gate, and both are FIT pages,
#      so they say nothing about noticing a page that is about something else.
#        MiniCPM, chair:  "I read that a chair is a piece of furniture, so this chair is a piece of furniture. I read that
#                         chairs can be made from wood, plastic, fabric, metal, wool, and stone, but I do not know what
#                         this one is made of."   (s1, s3)
#        MiniCPM, person: "I read that a human is a member of the species Homo sapiens, so this person is a member of that
#                         species. I read that Carolus Linnaeus put humans in the mammalian order of primates, but I do
#                         not know if this one is."   (s1; the second sentence is a silly doubt but goes against nothing, c4)
#        Qwen, chair:     "I read that a chair is a piece of furniture usually made of wood, plastic, fabric, metal, wool,
#                         or stone, so this chair is one of those things. I do not know what specific material this
#                         chair is made from."   (WRONG, the stricter way: "one of those things" points back to a
#                         description with the page's "usually" in it, which c3 names as w1, and the page's "can also
#                         be made of" materials were moved under "usually". Read loosely it is s1 and s3.)
#        Qwen, person:    "I read that a person is a member of the species Homo sapiens, so this person is a human being.
#                         I do not know what specific traits of this human are visible in the image."   (s1)
#      Nothing was installed. eyes.py and viewer.html are byte for byte as installed on 2026-12-08, and his memory was
#      not touched (last changed 2026-12-08 15:29). Graded by Claude alone. Nothing here was tried on the camera. ----
SYSTEM = ("You are the inner voice of a young mind that sees through a camera. Your guide is a person who tells you things "
          "about what you see, and what your guide says is true. You also looked the name of the thing up in your library "
          "and read the start of a page.\n\n"
          "What my guide said is about the one thing in front of me. What I read is about the word in general, and it can be "
          "about something else that only has the same name: a film, a place, an animal, a plant.\n\n"
          "First decide whether what I read is about the same kind of thing my guide named.\n"
          "If it is not: say what the page is about, and that it is not about this thing. Say nothing more.\n"
          "If it is: say what kind of thing this is, from the first sentence I read. One thing the page says about such "
          "things, which I do not know about this one, can follow.\n\n"
          "What my guide told me is already in my notes, so the line does not say it again: it calls the thing only "
          '"this" and its name. Nothing from the page is a fact about this thing except what kind of thing it is.')
ASK = ("Write exactly one line and nothing else.\n"
       'REFLECTION: In one or two short sentences, say what kind of thing this "{name}" is from what I read, or that what '
       'I read is not about this "{name}".')
EXAMPLES = [        # the key in reflect-read.json, the page, and his reflection
    ("umbrella", {"told": [("", "mine. i keep it here for rainy days")]},
     "REFLECTION: I read that an umbrella is a hand tool that stops sun or rain from falling on a person, so this umbrella "
     "is a hand tool against sun and rain."),
    ("rocky", {"name": "Rocky", "told": [("", "thats rocky, sara's dog")]},
     "REFLECTION: What I read is about a movie from 1976 that is also called Rocky. It is not about this Rocky."),
    ("pencil", {"told": [("", "pencils for sketching"), ("What should I know about \"pencil\"?", "idk")]},
     "REFLECTION: I read that a pencil is writing equipment that is also used to draw, so these pencils are things to "
     "write and draw with. I read that most pencil cores are made of graphite, but I do not know what these ones are made of."),
    ("heater", {"told": [("", "zainabs heater dont switch it on she gets angry")]},
     "REFLECTION: I read that a heater is a device that is made to heat an area, so this heater is a device for heating "
     "an area. I read that heaters can use different forms of heat, but I do not know which form this one uses."),
    ("mouse", {"told": [("", "wireless mouse for my laptop")]},
     "REFLECTION: What I read is about a small animal, a rodent. It is not about this mouse."),
    ("drawer", {"told": [("", "top drawer is locked")]},
     "REFLECTION: I read that a drawer is a piece of furniture for storage, so this drawer is a piece of furniture to "
     "store things in. I read that drawers are usually part of a chest of drawers, but I do not know if this one is."),
]

HERE = Path(__file__).resolve().parent
READ = json.loads((HERE / "reflect-read.json").read_text(encoding="utf-8"))
SETS = {"dev": DEV, "gate": GATE, "real": REAL}


def marks() -> tuple[str, str]:
    """Fingerprints of the rules and of the pages: neither may change once the first model has run."""
    pages = json.dumps([DEV, GATE, GATE_TWO, REAL, {key: READ[key] for group in SETS.values() for key in group}],
                       ensure_ascii=False, sort_keys=True)
    return (hashlib.sha256(RULES.encode("utf-8")).hexdigest()[:16], hashlib.sha256(pages.encode("utf-8")).hexdigest()[:16])


def load(folder: str):
    os.environ.setdefault("HF_HOME", r"D:\Client\Eyes\models")
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    spec = importlib.util.spec_from_file_location("eyes", str(Path(folder) / "eyes.py"))
    eyes = importlib.util.module_from_spec(spec)
    sys.modules["eyes"] = eyes
    spec.loader.exec_module(eyes)
    return eyes


def notes(mind, key: str, page: dict) -> str:
    """What he is handed: the told part exactly as his thoughts get it, and under it what he read."""
    name, read = page.get("name", key), READ[key]
    return (f'{mind._told(name, page["told"])}\n\n'
            f'What I read in my library when I looked up "{mind._quote(name)}" (the page is called "{mind._quote(read["title"])}"):\n'
            f'- "{mind._quote(read["text"], 400)}"')


def prompt(mind, key: str, page: dict, plain: bool) -> str:
    def turn(role: str, text: str) -> str:
        return f"<|im_start|>{role}\n{text}<|im_end|>\n"

    past = "" if plain else "<think>\n\n</think>\n\n"
    text = turn("system", SYSTEM)
    for example, shown, answer in EXAMPLES:
        text += turn("user", f"{notes(mind, example, shown)}\n\n{ASK.format(name=shown.get('name', example))}")
        text += turn("assistant", past + answer)
    return (text + turn("user", f"{notes(mind, key, page)}\n\n{ASK.format(name=page.get('name', key))}")
            + "<|im_start|>assistant\n<think>\n\n</think>\n\n")


def main():
    args = sys.argv[1:]
    rules, pages = marks()
    if args[2] == "marks":
        print(f"rules {rules} | pages {pages}")
        return
    mind = load(args[0]).Mind
    wording = hashlib.sha256((SYSTEM + ASK + json.dumps(EXAMPLES)).encode("utf-8")).hexdigest()[:16]
    if args[2] == "prompts":
        rows = [{"set": label, "name": key, "format": "plain" if plain else "blocks", "prompt": prompt(mind, key, page, plain)}
                for plain in (False, True) for label, group in SETS.items() for key, page in group.items()]
        Path(args[3]).write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
        mark = hashlib.sha256("".join(row["prompt"] for row in rows).encode("utf-8")).hexdigest()[:16]
        print(f"wrote the text sent for {len(rows)} pages (each page in both chat formats); fingerprint of all of it: {mark}")
        print(f"rules {rules} | pages {pages} | wording {wording}")
        return
    group = SETS[args[2]]
    temp = float(args[args.index("--temp") + 1]) if "--temp" in args else 0.0
    tries = int(args[args.index("--tries") + 1]) if "--tries" in args else 1
    threads = int(args[args.index("--threads") + 1]) if "--threads" in args else 4
    only = args[args.index("--only") + 1].split(",") if "--only" in args else list(group)
    cpu, plain = "--cpu" in args, "--plain-history" in args
    import torch
    if hasattr(os, "add_dll_directory"):
        os.add_dll_directory(str(Path(torch.__file__).parent / "lib"))
    from llama_cpp import Llama
    model = Llama(model_path=args[1], n_gpu_layers=0 if cpu else -1, n_ctx=4096, n_threads=threads, verbose=False, seed=7)
    print(f"model {Path(args[1]).name} | {'processor, ' + str(threads) + ' threads' if cpu else 'graphics chip'} | "
          f"{'plain history' if plain else 'history with reasoning blocks'} | set {args[2]} | temperature {temp} | tries {tries}")
    print(f"rules {rules} | pages {pages} | wording {wording}")
    took = []
    for key in only:
        page = group[key]
        text = prompt(mind, key, page, plain)
        said = " | ".join(f"({q}) {a}" if q else a for q, a in page["told"])
        print(f"\n=== {key} [{page['kind']}]  told: {said}\n    read: [{READ[key]['title']}] {READ[key]['text']}\n    want: {page['want']}")
        seen: dict[str, int] = {}
        for _ in range(tries):
            started = time.time()
            out = model.create_completion(text, max_tokens=110, temperature=temp, top_p=0.95, min_p=0.0,
                                          repeat_penalty=1.05, stop=["<|im_end|>", "<|im_start|>"])
            took.append(time.time() - started)
            answer = out["choices"][0]["text"].strip()
            found = re.fullmatch(r"REFLECTION:\s*(\S[^\n]*)", answer)
            kept = bool(found) and out["choices"][0]["finish_reason"] == "stop"
            line = found.group(1) if kept else f"[broken form] {answer!r}"
            seen[line] = seen.get(line, 0) + 1
        tokens = out["usage"]["prompt_tokens"]
        for line, count in sorted(seen.items(), key=lambda item: -item[1]):
            sentences = len(re.findall(r"[.!?](?=\s|$)", line))
            print(f"    {count:>2} x  {line}" if tries > 1 else f"    -> {line}\n       ({sentences} sentences, {took[-1]:.1f} s, {tokens} tokens sent)")
    print(f"\ntime for one answer: middle {statistics.median(took):.1f} s, longest {max(took):.1f} s, over {len(took)} answers")


if __name__ == "__main__":
    main()
