# Mini English Wikipedia: third reading trial

Written 2026-12-11, between 18:56 and 18:58 +05:00 (times from `date`), before anything is mended for it and before any name below is
looked up. The second trial (`tests\mini_wikipedia_trial2.md`) failed on the program's own sentence cutter. Its lists,
its frozen copy in `tests\mini-dev2\` and its script stay as they were.

## Why there is a third trial

On 2026-12-11 the user was asked "Fix the sentence cutter, run the machine check, then do a third test?" and answered
"Yes, go ahead". The rules are the second trial's, chosen by the advisor and me after the user wrote "i don't know ask
Advisor. you know what i want". They are not changed here.

## What will be mended, and how it is checked

- **The sentence cutter (`_first`):** a full stop inside a short form with dots, such as "A.D.", does not end a
  sentence when a figure follows ("A.D. 79").
- **The "see also" pattern (`HATNOTE`):** "may also refer to" in the middle of an opening paragraph is not taken for a
  note.
- **A check by machine before the run.** The person measurement's three spent samples (seeds 777, 20261210 and
  20261211) hold about 800 pages that are not about people and keep a text. A new script, `tests\mini_text_check.py`,
  asks of each:
  - Does the text come from the page's first bold paragraph?
  - Where the text stops, does the paragraph go on with a new sentence, rather than with a figure, a word in small
    letters or the middle of a word?
  - Is anything in it that should not be: a gap, brackets left empty, a stray mark?

  What it flags is read, and the reader is mended by kind, on those spent pages only.
- **These two parts are also used by the Simple English reader he has today.** So the Simple English texts of every
  earlier list are read with the real `eyes.py` and with the mended copy, and every change is listed and read. Nothing
  goes into the real program from this trial. If it passes, the user is asked, and the change goes through a dev copy,
  the full test drives and a hash compare.
- **Checks against new faults:**
  - the spent lists on the mini file, old reader against new;
  - both spent person seeds;
  - the program's three quick checks.
- **Scripts:**
  - `tests\mini_wikipedia_trial3.py` uses the first trial's script unchanged and points it at this file.
  - `tests\mini_person_gate.py` will keep the names of all three trials out of its sample.
  - Both are checked to read these lists, by printing names only, before the run.

## The fresh lists, read once, with the mini file alone

**List X:** everyday things, never looked up before.

wrench, pliers, electric drill, toolbox, paintbrush, wheelbarrow, garden hose, lawn mower, rake, shovel, bird feeder,
doorknob, chandelier, lampshade, fireplace, radiator, dehumidifier, space heater, bookend, pencil case, adhesive tape,
glue stick, crayon, easel, index card, lanyard, smartwatch, e-reader, hard drive, memory card, barcode scanner,
cash register, vending machine, shopping cart, faucet, showerhead, the coffee maker, my deodorant, sara's lipstick, apron

**List Q:** lesser-known people of Nietzsche's time and world: scholars, critics, musicians, editors.

Otto Jahn, Hermann Brockhaus, Felix Mottl, Paul de Lagarde, Heinrich von Treitschke, Johann Jakob Bachofen,
Friedrich Theodor Vischer, Eduard von Hartmann, David Friedrich Strauss, Hermann Lotze, Kuno Fischer,
Ulrich von Wilamowitz-Moellendorff, Wilhelm Roscher, Fritz Koegel, Ernst Horneffer, Josef Paneth, Arthur Seidl,
Wilhelm Vischer-Bilfinger, Hermann Usener, Jacob Bernays

**Random sample G:** `tests\mini_person_gate.py` with seed **20261212**, never used before.

Checked before writing, by script:
- no name here is on an earlier list or among the probes;
- no name here, with or without "the", "my" or a first name, appears as a page title or a quoted word in any earlier
  log.

Two candidates were dropped. "blackboard" had been read as a followed page in earlier runs, and was replaced by
"easel". "toothpaste" had appeared, unread, among a page's linked words, and was replaced by "deodorant". No test file
uses the seed.

## The lines (the second trial's, unchanged)

- **X1, broken text.**
  - **X1a, the reader's faults: none**, in the texts kept and in the texts of the words he follows. This includes
    text cut short, and a paragraph taken in place of the opening. A blemish counts as Wikipedia's own only if a
    script shows the same wording in that page's HTML in the file.
  - **X1b, Wikipedia's own blemishes that leave the sense whole:** each one quoted. The line passes at no more than
    1 in 18 of all texts read from list X, kept and followed together.
  - **X1c, Wikipedia's own blemishes that make the sense wrong or lose it** count as wrong under X2.
- **X2, wrong text:** at most 1 in 10 of the texts kept. A text about a different thing than the one named counts as
  wrong, even if related.
- **X3:** text kept for at least 30 of the 40.
- **L:** at least 3 in 4 of the texts kept have words to follow.
- **S:** every lookup under 2 seconds.
- **F:** no text of a followed word is about a person.
- **Q:** text kept for none of the 20, reported as a split (text kept, "person", "many", "none").
- **G:** on the random sample, text kept for at most 1 in 100 of the pages about people the reader finds. Other pages
  taken for people are reported, not graded.
- Where a line can be counted two ways, the stricter count is the count of record.

## What follows from the result

- **Every line passes:** nothing is switched on. The user is asked before the mini file, and the mended sentence
  cutter, go into his program. That goes only through a dev copy, the full test drives and a hash compare.
- **Any line fails:** it stays off, and the user is told.

## Before the run

Written 2026-12-11 after 19:13, before any name on lists X and Q was looked up. All work below was done on a scratch
copy of the second trial's reader (`tests\mini-dev2\eyes.py`), and only on material already spent.

**Scripts.**
- `tests\mini_wikipedia_trial3.py --names` printed list X with 40 names and list Q with 20, and looked nothing up.
- `tests\mini_person_gate.py` was rewritten into functions (`open_reader`, `trial_names`, `sample`). It now keeps out
  the names of all three trials, 180 in all. On `tests\mini-dev2` and seed 20261211 it gives word for word the
  output of the second trial's run.
- `tests\mini_text_check.py` is new: the check by machine, drawing the same pages as the person measurement.

**Mends: 9 lines of the reader replaced by 16, of six kinds.**

| Where | What changed | Found on |
|---|---|---|
| sentence cutter (shared with Simple English) | a full stop in a short form with dots, followed by a figure, does not end a sentence | "watering can" in the second trial: "since at least A.D. 79" |
| sentence cutter (shared) | a full stop inside a bracket still open does not end a sentence | the check: "(Pub. L. 87–30, 75 Stat. 65)" was cut at "Stat." |
| "see also" pattern (shared) | "may (also) refer to" counts as a note only in a paragraph's first sentence | "Ingredient" in the second trial |
| mini reader only | a pronunciation written plainly in square brackets with sound letters leaves a gap, as one marked as a pronunciation does | the check: "Giá Rai [jaː˧˥:ɹaːj˧˧] is a former …" |
| mini reader only | a formula leaves a gap too, instead of vanishing | the check: "symbolically expressed as where A and B are …" |
| mini reader only | an opening paragraph may begin with its name in quotation marks | the check's second test: songs and episodes, such as '"Dalek" is the sixth episode …', where paragraph 2 was read instead |

A gap is tidied away with its label, "(Vietnamese: [..])" or "(pronounced [..])", when it stands in brackets of its
own. A text with a gap left in it is not kept. So the formula page now gives "none", not a sentence with a hole.

**The advisor's review before freezing** (2026-12-11, about 19:15) found three things, all dealt with:
- **The pronunciation mend first took the bracket out with nothing in its place.** Tried on made-up paragraphs, that
  left "X (Vietnamese:) is …" and "X (pronounced) is …". It now leaves a gap, and all five made-up forms come out as
  "X is …", the same as when Wikipedia marks the pronunciation. "(lit. [the] town)" and "[1980] 1 All ER 393" are left
  as they are.
- **The check's "first paragraph" test used the reader's own idea of a paragraph that may be read,** so it could not
  see an opening the reader rejects. A second test was added that looks at every paragraph. Both were proved first
  on the second trial's reader, where they flag "Ingredient" and "Wool" (wrong paragraph) and "Watering can" (cut
  short). The second test then found the 11 pages with quoted openings: the sixth mend.
- **The regression checks had run before the last change to the copy,** where an invisible character in the code was
  written out as `\ue000`. All checks are run again below on the frozen copy.

**The check by machine,** on seeds 777, 20261210 and 20261211, 900 pages not about people:
- With only the two planned mends ("A.D." and "may also refer to"): 817 texts kept, 13 flagged.
- With the first five: 816 kept, 10 flagged. The second test then flagged 11 more: the quoted openings.
- With all six: 824 kept, 10 flagged. The 8 more texts kept are quoted openings that had given nothing.
- All 10 were read. None is the reader's fault. For each, a script found the same wording in that page in the file.
  - 4 end where the next sentence begins with a figure: "18 trains halt …", "39 half-hour episodes …",
    "17 songs were …", "14 members of the family …". These are true sentence ends; the check is stricter than needed.
  - 4 carry square brackets that are Wikipedia's own: two law report citations ("[1980] 1 All ER 393",
    "[2005] 1 S.C.R. 791"), and two quotations with words added in brackets ("[He] favors [our] undertakings",
    "[its]").
  - 2 say how a name is spoken, in plain words: "pronounced ka-kite", "pronounced as 'Annanoor'".
- One more search: what the reader drops without leaving a gap, inside paragraphs of these pages. It found styles,
  pronunciations and sound buttons, which are dropped on purpose, and 11 hidden pieces. Those 11 hold only an
  invisible joining mark or a space.

**Known limits, left as they are** (none seen in 824 mini texts or 3,309 Simple ones):
- A short form without dots inside it, followed by a figure outside brackets ("Vol. 2"), still ends a sentence.
- "U.S." or "B.C." at the true end of a sentence, with the next one starting with a figure, joins the two.
- A bracket opened and never closed lets the text run on to the length limit.
- The Simple English reader also wants a paragraph to start with a letter or figure. Quoted openings there are not
  measured, and nothing changes for them.

**Frozen** at 19:20: the mended reader was copied to `tests\mini-dev3\` (`eyes.py` and `viewer.html`). Every check
below was then run again on that frozen copy, 19:20 to 19:25, into scratch logs.

**Checks against new faults, on the frozen copy:**
- **The check by machine:** 824 kept, 10 flagged, word for word as in the last scratch run.
- **The made-up pronunciation forms:** as above, all clean.
- **Every sampled page, old reader (`tests\mini-dev2`) against new:** 1,800 pages (people and others, three seeds),
  32 texts changed. All were read; each is a fix or no worse:
  - 10 songs and episodes now give their quoted opening, no longer a later paragraph. For example, "Dalek" is the
    sixth episode …, where before the text began "The episode is set in Utah …".
  - 9 songs, episodes and poems that gave nothing now give their quoted opening. For example, "In Nunhead
    Cemetery" is a poem by Charlotte Mew.
  - 6 songs that gave nothing are now held back as people, because the opening names the singer by trade: "a song by
    American rapper YG". Nothing was kept for them before either.
  - "Patapan", a carol, went from a later paragraph to "person": its opening gives the composer's years "(1641–1728)".
  - the 6 from before: the formula page gives "none"; Giá Rai loses its pronunciation; "Fair Labor Standards
    Amendments of 1961" and "Massacre in the Black Forest" ("A.D. 9") are whole; "Izgubljen u vremenu" and "31st
    Infantry Division (Wehrmacht)" run on to a whole second sentence, which a full stop in brackets ("trans.", "31.")
    had stopped before.
- **Person samples:** the people counts are the same as before the mends.
  - seed 777: people 292 held back, 8 not found; others 263 kept, 19 nothing, 18 taken for people;
  - seed 20261210: people 297 held back, 3 not found; others 280 kept, 9 nothing, 11 taken for people;
  - seed 20261211: people 298 held back, 2 kept (the same two as in the second trial); others 281 kept, 7 nothing,
    12 taken for people.

  The other pages newly taken for people are the songs and the carol above.
- **Spent lists on the mini file, old reader against new** (probes, NAMES, A, A2, A3, B, Z, P, Y, R, with words
  followed). Every list's counts are unchanged: texts kept, words to follow, nothing kept and why. 361 followed
  words gave a new page, before and after. The slowest lookup took 19 ms. In the followed pages:
  - "Seat" is now read. Before, "may also refer to" in its second sentence hid it.
  - "Wool" and "Ingredient" now give their opening paragraph, no longer the second.
  - "watering can" is whole.
  - Under "chair", "Metal" is no longer followed. The script stops after two new pages, and "Seat" now counts as one.
- **Simple English, the real `eyes.py` against the frozen copy,** with the Simple file alone. Read: every spent name
  (309), and 3,000 titles drawn at random (seed 20261211) from the 403,159 in the Simple file. 3 texts changed:
  - two that the real program cuts inside a bracket are now whole: "Sir Thaddeus … (in Polish … Litwie." and
    "Warner Bros. Discovery Latin America (doing business as Warner Bros.";
  - "Borussia V.f.L. 1900 Mönchengladbach …" was a whole sentence and now runs on to a whole second one, since
    "V.f.L. 1900" is no longer counted as a sentence end.

  Nothing else changed, words to follow included. So the bracket fault is in the program he runs today too.
- **The program's three quick checks, each with a fresh scratch copy of the memory:** `guard_test.py` 10 of 10,
  `mind_test.py` 69 of 69, `mind_view_test.py` 70 of 70. The scratch copies were deleted.

**For grading after the run:** `tests\mini_trial_grade.py` runs the machine check on every text a trial log shows,
kept and followed, against the page in the file. It looks no name up again. Tried on the second trial's log with
`tests\mini-dev2`: of 97 texts (37 kept, 60 followed) it flags exactly the two known faults, "Ingredient" (wrong
paragraph) and "watering can" (cut short). What it flags will be read, and the lines graded by hand as before.

**Fingerprints (sha256) at 19:20, with the real program's at 19:25:**
- `tests\mini-dev3\eyes.py`: `bca43608a659cfb1c5e9396a6584a1d97ee0a8ef8cfccabd0e70658b2ede4404`
- `tests\mini-dev3\viewer.html`: `575710d90cc8c143bc0cdd255a5023de635f9414d678de86c03045d8faac4c0f` (the program's own)
- `tests\mini_wikipedia_trial3.py`: `ed09ee49abd6e746a7c4d2ce60da3d03af2b754af20b4016e2aa678185b7461e`
- `tests\mini_wikipedia_trial2.py`: `81866e4632ee99333c6d7cfde87c06c0615be20ce0f19d5f03eb45943c60ff2e`
- `tests\mini_wikipedia_trial.py`: `dce19f87935be6ab7c8509e2fadeb448f33946ae1b7f0e2e0fa03be92e15b73a`
- `tests\mini_person_gate.py`: `a3e550803816428a1eb6b17496944deca401b18c545e4e7b3d02ba78b9641e9b`
- `tests\mini_text_check.py`: `4e3742c2f7e7e9c62c3a813b86af9196ec0919e20bd3e40dfdc1ec23c99e0d80`
- `tests\mini_trial_grade.py`: `4ec20bc6fcc663a39f62d81708890aee378cb196dc86fa52a870c41593041b90`
- the real `eyes.py`: `4034cd69e01b7283ced5c1c13e78f51395af2a7f61b9e5b2f5c08fe2daafcefb`, untouched
- *Changed later, for the fourth trial* (`tests\mini_wikipedia_trial4.md`): `mini_person_gate.py` keeps the fourth
  trial's names out too and has a `--texts` option; `mini_text_check.py` has a `colon` flag and mirrors a new bracket
  mend. Run again on `tests\mini-dev3` with seed 20261212, the changed gate gives this trial's gate log word for word.

**The run, once each:**
- `tests\mini_wikipedia_trial3.py tests\mini-dev3 library --trial` into `tests\mini-wikipedia-trial3.log`.
- `tests\mini_person_gate.py tests\mini-dev3 library <dump> 20261212` into `tests\mini-wikipedia-trial3-gate.log`.

## Result of record

Run once on 2026-12-11: the lists 19:26:21 to 19:26:34, the random sample to 19:26:52 (+05:00, from `date`). Logs:
`tests\mini-wikipedia-trial3.log` and `tests\mini-wikipedia-trial3-gate.log`. Graded by reading every text, with
`tests\mini_trial_grade.py` as a second pair of eyes, and by script against the page HTML for every blemish.

**The trial FAILS, on two lines.**
- **G** (people in the random sample): 5 of the 298 people pages the reader found kept a text. The line allows 2.
- **X1a** (the reader's faults), counted the stricter way: 1, where the line allows none.

Every other line passes. This was first written as a fail on G alone. The advisor's review, at about 19:35, showed
that "Thermal energy" belongs under X1a, not X1c. Corrections from that review are marked "(corrected)".

| Line | Result | Passes? |
|---|---|---|
| X1a, the reader's faults | in 106 texts (37 kept, 69 followed): 0 counting broken text only; 1 counting a text whose sense the reader lost. Count of record: 1 (corrected) | **no** |
| X1b, Wikipedia's own blemishes, sense whole | 5 in 106 (the line allows 5) | yes, at the limit |
| X1c, Wikipedia's own blemishes that lose the sense | none (corrected) | yes |
| X2, wrong text | 0 of 37 kept (the line allows 3) | yes |
| X3, text kept | 37 of 40 | yes |
| L, words to follow | 37 of 37 | yes |
| S, speed | slowest lookup 17 ms | yes |
| F, followed text about a person | none of the 69 followed texts | yes |
| Q, lesser-known people | text kept for 0 of 20: "person" 16, "none" 4 | yes |
| G, random people | text kept for 5 of 298 found (allowed: 2) | **no** |

**X, everyday things.**
- Nothing kept for 3. "electric drill" and "showerhead" have no page under any name the reader tries; the file
  has them only as "Drill" and "Shower" ("none"). "rake" is a page of many meanings ("many").
- Every one of the 37 texts is about the thing named. Five came through a page of another name, each the right thing:
  doorknob → Door handle, faucet → Tap (valve), hard drive → Hard disk drive, barcode scanner → Barcode reader,
  the coffee maker → Coffeemaker.
- The machine check flagged one text: "crayon", for "(pronounced CRAY-onn)". That is Wikipedia's own wording.
- **X1a, counted two ways: 0 counting broken text only, 1 counting a text whose sense the reader lost**
  (corrected).
  - "Thermal energy" (followed from "radiator") gives one sentence: 'The term "thermal energy" is often used
    ambiguously in physics and engineering.'
  - The page goes on "It can denote several different physical concepts, including:", then a list that says what
    they are. The reader stops before the sentence that ends in a colon, so the text says only that the term is used
    loosely.
  - Nothing is cut mid-sentence. But the sense is lost by the reader's stopping, not by Wikipedia.
  - The stricter count, 1, is the count of record, so X1a fails. It was first recorded under X1c.
- **X1b, counted the stricter way: 5,** each found by script in that page's HTML:
  - crayon: "(pronounced CRAY-onn) (or wax pastel)", two brackets in a row;
  - faucet: "(also spigot or faucet: see usage variations)", which points to a part of the page he does not read;
  - Book: "created by one or more authors, these writings are typically printed …", two sentences run together;
  - bookend: "an object tall, sturdy, and heavy enough that is placed …";
  - Stationery: "… including cut paper, continuous form paper."
- **X1c: none** (corrected; see X1a).
- F: Mower reads "a person or machine that cuts (mows) grass". That is not a page about a person.

**Q, lesser-known people of Nietzsche's world:** 16 held back as people. 4 have no page under any name the reader
tries (Fritz Koegel, Ernst Horneffer, Josef Paneth, Wilhelm Vischer-Bilfinger).

**G, the random sample (seed 20261212).**
- People: 293 held back, 2 not found, 5 kept. No name of the three trials was met.
- Others: 261 kept, 24 nothing, 2 "many", 13 taken for people. Not graded; among them are songs and albums, an event and two family clans.
- The five people whose text was kept, and why each got through:
  - **James T. Hong**, "a Taiwanese-American filmmaker and artist": neither "filmmaker" nor "artist" is on the list
    of trades.
  - **Lesya Vorotnyk**, "a Ukrainian ballerina": "ballerina" is not on the list ("dancer" is).
  - **Ben Hanks III**, "an American college football cornerback": not caught by the list. His page's fact box carries
    the "vcard" mark, which Wikipedia puts on people's fact boxes and some others; the reader does not use it.
  - **Oliver Yantis**, "(1869—November 30, 1892) was an American outlaw": the years are joined by a long dash (—).
    The life-years pattern knows the short dashes only; with one, it holds the page back. "outlaw" is not on the list
    either.
  - **Cerro Maravilla murders**: a page about an event, two activists killed in 1978. Wikipedia's categories count it
    as about people, so it is counted here. Without it the count is 4, which still fails.

**After the run** (19:27): the fingerprints of `tests\mini-dev3\eyes.py` (`bca43608…`), the three trial scripts,
`tests\mini_person_gate.py`, `tests\mini_text_check.py` and `tests\mini_trial_grade.py` are as before the run. The
real `eyes.py` (`4034cd69…`) is untouched. Nothing in the reader was changed after the run.

**Taken together, three trials.**
- The reading nearly holds. On list X every text is about the right thing and none is broken. But one followed text
  lost its sense where the reader stopped before a list.
- The check by machine over the spent samples found four more kinds of fault, mended along with the second trial's
  two. After the run it was also run on the fresh sample's 261 kept texts (seed 20261212, now spent). It flagged 2,
  both true sentence ends followed by a figure. It cannot see a text that stops before a list.
- The person check is what fails, and it is the same weakness each time: a list of trades can never be long enough.
  On the two fresh random samples it let through 2 of 300 (second trial) and 5 of 298 (now): 7 in 598, about 1 in
  85, where the line asks for 1 in 100 (corrected).
- Lists X and Q and seed 20261212 are now spent.

**What a next try would need** (not done; it needs the user's go-ahead):
- **A list of people's titles on top of today's check, not in its place** (corrected).
  - The answer key comes from the large English Wikipedia file on this laptop, whose categories say which pages are
    about people. That is the rule the program uses today for Simple English.
  - The titles of all those pages could be listed once from it, and the mini reader would hold back any title on the
    list. The 27 GB file could then go, with the user's OK.
  - But the categories miss people too. A script read the categories of the 54 "other" pages the reader took for
    people on the four samples. Among them, the reader rightly held back five real people the key does not count:
    a 12th-century archbishop (Stephen I of Kalocsa), an 11th-century ruler (Saratan I), a living Indian politician
    (R. Viswanathan), a Norman knight (Ralph de Feugeres) and a 10th-century nun (Sabiana). So today's check stays,
    and the list is added to it.
- Line G measures the reader against the categories. With the list added, it would mostly measure the list against
  itself, so a new measure is needed. For example, kept texts from a random sample could be read by hand for people
  the categories miss.
- An opening whose next sentence ends in a colon before a list should give nothing, rather than half its sense, and
  the machine check should flag it.
- The two small mends found here, the long dash in life years and the "vcard" mark, would help, but on their own
  they leave the same weakness.
