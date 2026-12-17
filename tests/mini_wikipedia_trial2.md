# Mini English Wikipedia: second reading trial

Written 2026-12-11 18:41 +05:00 (times from `date`), before the reader is mended and before any name below is
looked up. The first trial (`tests\mini_wikipedia_trial.md`) failed on 10 December. Its lists, its frozen copy in
`tests\mini-dev\` and its script `tests\mini_wikipedia_trial.py` stay as they were.

## Who chose the rules

When asked whether Wikipedia's own misprints should still fail a trial, the user answered on 2026-12-11: "i don't know
ask Advisor. you know what i want". So the rules below are the advisor's and mine, not the user's. The user is told
which rules were chosen and why, with the result.

## What will be mended, and on what

- **The person check will look at the paragraph before brackets are dropped.** In the first trial, the bracket
  "(German: [pronunciation]; 9 October 1845 – 11 January 1898)" was dropped first, so the years were never seen.
- Mending is done in a new scratch copy, only on names already spent:
  - Erwin Rohde;
  - the pages about people that got through on seeds 777 and 20261210 of `tests\mini_person_gate.py`;
  - all earlier lists, including the first trial's lists Z and P, which are now spent.
- **Checks against new faults:**
  - both spent seeds: the number of other pages taken for people is reported, which was 13 on seed 777;
  - the spent lists: no list may keep fewer texts than before without a reason written down;
  - the program's three quick checks (`guard_test.py`, `mind_test.py`, `mind_view_test.py`).
- **The scripts:**
  - The new lists are read by `tests\mini_wikipedia_trial2.py`, which uses the first trial's script unchanged
    and only points it at this file.
  - `tests\mini_person_gate.py` keeps the names of both trials out of its random sample, and says how many it
    skipped.
  - Before the run, both scripts are checked to read these lists, by printing the names only.

## The fresh lists, read once, with the mini file alone

**List Y:** everyday things, never looked up before.

wardrobe, nightstand, mattress, hammock, recliner, bean bag, colander, whisk, ladle, spatula, rolling pin, grater,
corkscrew, can opener, blender, rice cooker, saucepan, oven mitt, salt shaker, the hairbrush, hair dryer, bathtub,
sponge, push pin, rubber band, fountain pen, magnifying glass, paperweight, flash drive, game controller, alarm clock,
hourglass, padlock, ironing board, vacuum cleaner, watering can, picture frame, jigsaw puzzle, my sweater, bilal's dumbbell

**List R:** people less well known than the first trial's, most of them people Nietzsche wrote to or about.

Paul Deussen, Heinrich Köselitz, Carl von Gersdorff, Bernhard Förster, Friedrich Wilhelm Ritschl, Hans von Bülow,
Meta von Salis, Carl Spitteler, Joseph Victor Widmann, Helen Zimmern, Hermann Levi, Julius Langbehn, Otto Binswanger,
Karl Hillebrand, Siegfried Lipiner, Gustav Teichmüller, African Spir, Friedrich Albert Lange, Eugen Dühring,
Resa von Schirnhofer

**Random sample G:** `tests\mini_person_gate.py` with seed **20261211**, never used before. Its 300 pages about
people and 300 other pages are picked at random from the English Wikipedia dump.

Checked before writing: no name on these lists is on an earlier list or among the probes, and no test file uses the
seed. Elisabeth Förster-Nietzsche and Lou Andreas-Salomé were left out, because their pages were read from the dump
while the character was written.

## The lines

- **Y1, broken text.**
  - **Y1a, the reader's faults: none**, in the texts kept and in the texts of the words he follows. A blemish counts
    as Wikipedia's own only if a script shows the same wording in that page's HTML in the file. Otherwise it is the
    reader's.
  - **Y1b, Wikipedia's own blemishes that leave the sense whole:** every one is quoted. The line passes at no more
    than 1 in 18 of all texts read from list Y, kept and followed together. Earlier trials found about 1 in 36, so
    this allows twice that rate, which is the rate he already lives with.
  - **Y1c, Wikipedia's own blemishes that make the sense wrong or lose it** (like the tissue-box paragraph found
    while mending the first reader) count as wrong under Y2.
- **Y2, wrong text:** at most 1 in 10 of the texts kept. A text about a different thing than the one named counts as
  wrong, even if the two are related; in the first trial "ring light" giving "Ring flash" was graded a close call, and
  now it would count as wrong.
- **Y3:** text kept for at least 30 of the 40.
- **L:** at least 3 in 4 of the texts kept have words to follow.
- **S:** every lookup under 2 seconds.
- **F:** no text of a followed word is about a person.
- **R:** text kept for none of the 20. Reported as a split: text kept, "person", "many" or "none". Only "person"
  shows the check working.
- **G:** on the random sample, text kept for at most 1 in 100 of the pages about people that the reader finds. With
  about 290 found, that is at most 2. Other pages taken for people are reported, not graded.

Why the person line has two parts: at the first reader's rate of 1 in 37, a list of 20 people would fail by chance
about 4 times in 10. So the main measure is the large random sample. List R stays at zero beside it, with names
like Rohde's, the kind that slipped through.

## What follows from the result

- **Every line passes:** nothing is switched on. The user is asked before the mini file goes into his program, and
  that goes only through a dev copy, the full test drives and a hash compare.
- **Any line fails:** it stays off, and the user is told.

## Before the run

Written at 18:47 +05:00, after mending and before any name on lists Y and R was looked up.

**What was mended** (in a scratch copy of `tests\mini-dev\eyes.py`, the first trial's reader), by kind, on spent
pages only. The first trial's reader let 8 people through on seed 777 and Rohde on list P:
1. **The person check also reads the paragraph before brackets are dropped.** Erwin Rohde: his years shared a bracket
   with a pronunciation.
2. **Initials no longer stop the check** for "is a … chemist", and **"engineer" was added** to what someone does for a
   living. Three Massachusetts Institute of Technology professors were stopped by initials ("John M. Essigman is an
   American chemist"); two said "American engineer".
3. **The years may be in any bracket of the opening, and "(age 62)" counts.** Rodrigo Afonso de Melo
   "(or Rui) … (ca. 1430-25 November 1487)" had his years in a second bracket. Billy Baxter, "born 1963 or 1964
   (age 62–63)", had his age in a bracket.
4. **A fact box with a row labelled "Born" or "Died" means a person.** Mathew Turner, a rugby player, had no opening
   sentence the reader could use, only his fact box.

Not done: adding "scholar". It would fit only Rohde, and mend 1 already holds him back.

**What the mends did on spent material:**

| | First trial's reader | Mended reader |
|---|---|---|
| Seed 777, about people (300) | 284 held back, 8 kept, 8 not found | 292 held back, 0 kept, 8 not found |
| Seed 777, other pages (300) | 13 taken for people | 13, the same pages |
| Seed 20261210, about people (300) | 297 held back, 3 not found | the same |
| Seed 20261210, other pages (300) | 10 taken for people | 11 |
| Every earlier list and the probes (249 names, 233 different) | Rohde kept | Rohde held back; no other change |
| Words followed from them | 302 pages | 301 (Rohde's "Germany" is gone); no text changed |

The one extra page taken for a person on seed 20261210 is "Saratan I", an 11th-century ruler with "Born" in his fact
box. He is a person; the dump's categories do not say so. Neither seed met a name from either trial ("trial names met
in the dump and left out: 0"), so their samples are the same as before.

**The program's own checks on the mended copy** (on throwaway copies of the memory, deleted afterwards):
`guard_test.py` 10 of 10, `mind_test.py` 69 of 69, `mind_view_test.py` 70 of 70.

**The scripts read the new lists:** `tests\mini_wikipedia_trial2.py --names` printed lists Y (40) and R (20) as
written above. It reads nothing in the file. The person measurement keeps out the 120 names of both trials.

**The frozen copy** (fingerprints at 18:47):
- `tests\mini-dev2\eyes.py`, the reader of record, with `viewer.html` beside it:
  `e4b3f7b8b19e035dc4de02b0bccea2bf6261d72eff17d42d176daa85a83a760e`. This is the same file as the scratch copy it was
  mended in. Against `tests\mini-dev\eyes.py`, 8 lines were replaced by 12 (corrected after the run; the count was
  first written as 10).
- `tests\mini_wikipedia_trial2.py`: `81866e4632ee99333c6d7cfde87c06c0615be20ce0f19d5f03eb45943c60ff2e`.
- `tests\mini_wikipedia_trial.py`, unchanged since the first trial:
  `dce19f87935be6ab7c8509e2fadeb448f33946ae1b7f0e2e0fa03be92e15b73a`.
- `tests\mini_person_gate.py`: `64558bb61c9ef54743354cbf739c1366d760685613b49f1d73a5207ffe94c2cd`.
- The real `eyes.py`, untouched: `4034cd69e01b7283ced5c1c13e78f51395af2a7f61b9e5b2f5c08fe2daafcefb`.

**The run, made once each, from `tests\mini-dev2`:**
- `tests\mini_wikipedia_trial2.py tests\mini-dev2 library --trial` into `tests\mini-wikipedia-trial2.log`;
- `tests\mini_person_gate.py tests\mini-dev2 library <dump> 20261211` into `tests\mini-wikipedia-trial2-gate.log`.

The logs are read afterwards.

## Result of record

Both runs were made once. The trial ran from 18:48:01 to 18:48:09, into `tests\mini-wikipedia-trial2.log`. The random
sample ran until 18:48:23, into `tests\mini-wikipedia-trial2-gate.log`. Written at 18:50. Read and judged by Claude,
who wrote the reader; nobody else has checked it.

**THE TRIAL FAILS, on line Y1a: one text was cut short by the reader.** Every other line passes. By the rule above,
the mini file stays switched off.

**Y1a, the reader's faults: FAILS, 2 counted the stricter way, which is the count of record** (1 if only broken text
counts): the cut sentence below, and the wrong paragraph after it.
- "watering can" kept: "… used to water plants by hand. It has been in use since at least A.D."
- Wikipedia's page says "It has been in use since at least A.D. 79 and has since seen many improvements in design."
  This was checked in the file's HTML.
- The program's sentence cutter (`_first`) took the full stop in "A.D." for the end of a sentence, because a figure
  came next. This is not code written for the mini file. It is in the real `eyes.py` too (line 2152), so the Simple
  English Wikipedia he reads today can be cut the same way. How often that happens has not been measured.
- Checked after the run: `_first`, its list of short words and `HATNOTE` are the same in the real `eyes.py` as in
  the reader of record. The real program's `_first`, given the watering-can paragraph, ends it at "since at least
  A.D." in the same way.

**The second fault, in a followed text:** the followed word "Ingredients" gave Wikipedia's second paragraph
("National laws usually require prepared food products to display a list of ingredients …") instead of its opening,
"In a general sense, an ingredient is a substance which forms part of a mixture." The opening says "the term may also
refer to", which the program's pattern for "see also" notes (`HATNOTE`, line 1871 of the real `eyes.py`, shared with
the Simple English reader) takes for a note. The real program's `HATNOTE` matches that opening too. The text kept is
Wikipedia's own words, whole and on the subject, but not the opening, which is the reader's mistake. The line says
"the reader's faults", so the count of record includes it. The trial fails either way.

**Y1b, Wikipedia's own blemishes that leave the sense whole: passes, 1 of 97 texts** (37 kept, 60 followed; the line
allows 5). "Writing consists of different figures, lines, and or forms." is on Wikipedia's page "Writing implement"
as it stands; this was checked in the file's HTML.

**Y1c:** none.

**Y2, wrong text: passes, 1 of the 37 kept** (the line allows 3).
- **Wrong:** "sponge" gave the page on sea sponges, the animals.
- **Close call, not counted:** "bean bag" gave the small bag used in throwing games, which is what the words name; in
  a room it may be the chair.
- Loose but right: "oven mitt" gave "Oven glove", "push pin" gave "Drawing pin", "salt shaker" gave "Salt and pepper
  shakers"; each names the thing asked for.

**Y3: passes.** Text was kept for 37 of 40. "ladle" and "blender" were taken as lists of meanings; "ironing board"
found nothing.

**L: passes.** 35 of the 37 texts kept have words to follow.

**S: passes.** The slowest lookup took 18 ms.

**F: passes.** The 60 followed pages hold no text about a person. "Stephen Perry (inventor)", from "rubber band", was
held back as a person.

**R: passes.** Text was kept for 0 of 20: 17 held back as people, and 3 not found (Carl von Gersdorff, Joseph Victor
Widmann, Resa von Schirnhofer).

**G: passes.** Of 300 pages about people, the reader found all 300 and kept text for 2, which is 1 in 150 (the line
allows 3).
- The two: "Gary E. Liebl is an American business leader …" and "Anthony J. Carpinello is a former justice of the New
  York State Supreme Court …". Neither "business leader" nor "justice" is on the list of what someone does for a
  living.
- Other pages: 277 kept, 13 nothing, 10 taken for people.
- No name of either trial was met in the sample.

**After the run** (18:50): the fingerprints of `tests\mini-dev2\eyes.py` (`e4b3f7b8…`), `tests\mini_wikipedia_trial2.py`
(`81866e46…`), `tests\mini_wikipedia_trial.py` (`dce19f87…`) and `tests\mini_person_gate.py` (`64558bb6…`) are as
before the run. The real `eyes.py` (`4034cd69…`) is untouched. Nothing in the reader was changed after the run.

**Changed later, for the third trial (2026-12-11, after this record was written):** `tests\mini_person_gate.py` was
rewritten into functions so that `tests\mini_text_check.py` can draw the same pages. It now also keeps the third
trial's names out. Its fingerprint at this run was `64558bb6…`. On `tests\mini-dev2` and seed 20261211, the rewritten
script gives word for word the output in `tests\mini-wikipedia-trial2-gate.log`.

**Taken together.** The person check, which failed the first trial, now holds:
- 0 of 20 lesser-known people from Nietzsche's circle got through;
- 2 of 300 random people got through.

Things read well: 37 of 40 kept, 1 wrong. What failed is older: the program's own sentence cutter, which the mini
file merely showed up.

**What a next try would need** (not done; it needs the user's go-ahead):
- Mend the sentence cutter, so that a full stop inside an abbreviation such as "A.D." does not end a sentence when a
  figure follows.
- Mend the "see also" pattern, so that "may also refer to" in the middle of an opening sentence is not taken for a
  note.
- Both are in the real program. So the mend goes through a dev copy, the full test drives and a hash compare, and the
  Simple English texts he reads today are compared before and after.
- **A check by machine before any new list.** Each of the two trials spent 60 fresh names to turn up one new kind of
  fault. The random samples already hold about 800 texts kept from pages that are not about people (seeds 777,
  20261210 and the now spent 20261211), and nobody has read them. Each of those texts can be checked by a script:
  - Does it come from the page's first bold paragraph?
  - Where it stops, does the page go on with a new sentence, rather than a figure or a word in small letters?

  What the script flags is read, and the reader is mended by kind.
- Then a fresh trial, on names never seen and a seed never used. Lists Y and R and seed 20261211 are now spent.
- Even then, a pass is not promised. Zero faults over about 100 texts may still meet a kind of fault not yet seen.
