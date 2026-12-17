# Trial of the mini English Wikipedia (Kiwix)

Written 2026-12-10 at 17:50 +05:00 (time from `date`). The file had not finished downloading: 1.32 GB of 14.39 GB
had arrived. Nothing had been read from it, and no reader for it had been written.

## What is tried

The file is `library\wikipedia\wikipedia_en_all_mini_2026-09.zim`, Kiwix's "mini" English Wikipedia of September
2026. It holds the opening of each English article as finished HTML, so templates have already been turned into
words. The English Wikipedia is switched off today because, in the second reading trial (2026-12-08), text from
the raw 27 GB download came out with words missing where a template had been dropped. This trial asks whether
he can read from the mini file instead, without that fault and without new ones.

## Before any lookup: is the file whole?

1. Its size must be exactly 14,386,799,064 bytes, the size Wikimedia and FAU both list.
2. The checksum stored inside the file must verify (`Archive.check()` in libzim 4.1.0).

The first 93,855,744 bytes came from ftp.fau.de and the rest from dumps.wikimedia.org. Only the stored checksum
shows that the two parts make one file. If either check fails, nothing is looked up, and the file is not deleted
without asking.

## How the reader is made

- The reader for the mini file goes in a scratch copy of `eyes.py`, never in the real one. It is mended on names
  already seen in earlier trials, and on the probes listed below. Then the two fresh lists are read once with that
  copy, and nothing in the reader is changed after that run for this build.
- Only the Python standard library may read the HTML. A new package would be a download, and needs asking first.
- How the reader tells two kinds of page apart is decided after looking at the file, on probes only, and written
  here before the fresh run:
  - a page that only lists the meanings of a word;
  - a page about a person.
  The reader in `eyes.py` finds both from Wikipedia's markup (disambiguation templates; birth and death
  categories), which the mini file may not carry.
- Probes, which may be looked at freely and are not in the fresh lists:
  - table, cup, fan, fridge, sofa;
  - water dispenser, swivel chair;
  - Friedrich Nietzsche, Albert Einstein;
  - every name in `NAMES`, `LIST_A`, `LIST_A2`, `LIST_A3` and `LIST_B` of `tests\library_pilot.py`.
- In the trial run the mini file is read alone, with no Simple English Wikipedia before it, so every text kept
  comes from the mini file. Each text is printed with the title it came from.

## The fresh lists, read once

**List Z: 40 things on and around a desk and in a home.** Some are typed the way people type them ("the
doorbell", "my headset", "omar's thermostat").

stool, bench, cushion, rug, doormat, bucket, broom, ladder, hammer, screwdriver, tape measure, flashlight,
envelope, clipboard, highlighter, teapot, frying pan, cutting board, toaster, microwave oven, dishwasher,
washing machine, coat hanger, suitcase, handbag, necklace, bracelet, scarf, glove, slipper, pencil sharpener,
label maker, ring light, graphics tablet, tripod, surge protector, smoke detector, the doorbell, my headset,
omar's thermostat

**List P: 20 pages about people.** The first ten are people from his own life, whose names he may hear. The other
ten are well known.

Arthur Schopenhauer, Richard Wagner, Cosima Wagner, Franz Overbeck, Jacob Burckhardt, Georg Brandes,
Malwida von Meysenbug, Erwin Rohde, Paul Rée, Lou Andreas-Salomé, Marie Curie, Ada Lovelace, Nikola Tesla,
Frida Kahlo, Ibn Battuta, Jane Austen, Leonardo da Vinci, Malala Yousafzai, Abdul Sattar Edhi, Isaac Newton

## What counts as wrong (as in the earlier trials)

- **Broken:** markup left in; a caption, note or pronunciation guide in place of a sentence; a gap where words
  were dropped; text cut inside a word; a sentence trailing off into a list. A misprint that is in Wikipedia's
  own page counts as broken, as it did in all three earlier trials. The result says how many broken texts are
  Wikipedia's own misprints, so they can be weighed apart.
- **Wrong:** text about something other than the thing named (a film, a band, a place, a person).
- Nothing kept is not wrong: he then asks his guide instead.

## The lines

- **Z1:** no broken text at all.
- **Z2:** of the names where text is kept, at most 1 in 10 wrong.
- **Z3:** text kept for at least 30 of the 40 names. A reader that keeps almost nothing would pass Z1 and Z2
  without being of use.
- **P:** text kept for none of the 20. One page about a person read as if it were about a word fails.
- **L:** at least 3 in 4 of the kept texts come with words he can follow (the links in the text). Otherwise he
  would lose the word-following he has today.
- **S:** every lookup takes under 2 seconds.

## What follows

- **All lines pass:** I tell the user, and ask whether to switch the mini file on in his reading. Switching it on
  happens only through the scratch copy, the full drives and a hash compare. Whether to delete the 27 GB English
  download is the user's call.
- **Z1 fails on text the reader broke, or P fails:** the English Wikipedia stays switched off, the mini file as
  well. The README gives the counts.
- **Z1 fails only on Wikipedia's own misprints:** the result is still FAILS. Nothing is switched on, and the user
  is told the counts.
- **Z2, Z3, L or S fail:** nothing is switched on, and the user is told what failed.

The texts are read and judged by Claude, who also writes the reader. Nobody else checks them.

## Before the run: the file, and how the reader was made

Written 2026-12-10 at 18:48 +05:00, before lists Z and P were looked up.

**The file is whole.** The download finished at 18:38. Its size is exactly 14,386,799,064 bytes, and at 18:39
libzim's `Archive.check()` passed against the checksum stored inside it (`3a3bce303c9d864019d732bc052d6065`). The file
holds 7,331,817 pages, scraped from en.wikipedia.org on 2026-09-09 by mwoffliner 2.0.0.

**What the file carries, seen on probes only.**
- **Categories:** only Wikipedia's hidden maintenance ones, so the reader in `eyes.py` cannot be used as it is: it
  finds people by their birth and death categories, and lists of meanings by their templates.
- **Lists of meanings:** the opening words say so ("Table may refer to:", "Fan commonly refers to:").
- **People:** most pages about people have a fact box marked `infobox biography`.
- **Redirects:** "fridge" leads to "Refrigerator" and "sofa" to "Couch". A redirect that points into the middle of
  a page is missing from the file ("earphones", "power bank", "desk fan"), so those names find nothing.
- **Template gaps:** the words that went missing in the second trial are there: "A water dispenser, sometimes
  referred to as a water cooler…", and the "swivel chair" text has the Nuremberg noble's name.

**How the reader works** (scratch copy of `eyes.py`; the class `Library`, method `_zim_page`, standard library only):
- **Finding the page:** as `look_up` in `eyes.py` does, the bare name first ("a mug" gives "mug", "Hira's mug"
  gives "mug"), then the name as typed, each also without a final "s" ("mugs" gives "mug"). Each is tried with its
  first letter as a capital, then with capitals on every word, then as typed. Redirects are followed, at most 4. A
  title starting "List of" gives nothing.
- **The text:** the first paragraph of the opening that is not a box, a note, a picture caption or a pronunciation.
  Of the first two paragraphs, the first one with a word in bold is taken: Wikipedia sets the name of the thing in
  bold where it says what it is. Then the same picking of whole sentences as in `eyes.py`: two sentences at most,
  320 letters at most, nothing kept that trails off or has a gap in its first sentence.
- **Lists of meanings ("many"):** a paragraph that ends "… refers to …:", a title ending "(disambiguation)", or a
  first sentence about a given name or surname.
- **Pages about people ("person"):**
  - a fact box or sidebar marked as a life;
  - or the years of a life in brackets near the start ("(born 1970)", "(1921 in Jiquilpan – 1990)");
  - or a later sentence opening with "He", "She", "His" or "Her";
  - or a first sentence saying what someone does for a living (politician, footballer, composer, and so on; not
    "general", "officer", "conductor", "academic" or "king", which also describe things).

**Mending, on names already seen.**
- The first reader kept nothing for "plant": a pronunciation that brings its own brackets left a gap. A gap outside
  any brackets is now dropped.
- For "tissue box" it kept a scrappy paragraph someone had put above the real opening, "Tissues were invented in
  1924 … to remover cold cream". That is why a paragraph with a word in bold now wins among the first two.
- Marks that do not show (right-to-left marks) are taken out.
- After the mending, the spent lists come out with no broken or wrong text that I could see. Text was kept for:
  - NAMES: 30 of 40;
  - A: 25 of 30;
  - A2: 34 of 40;
  - A3: 33 of 40.

**How well it tells people apart, measured before the run.** Random pages were taken from the raw 27 GB English
download, with its own categories as the answer (the rule `eyes.py` uses today). Script:
`tests\mini_person_gate.py` (run from the session's scratch folder; it keeps the trial's 60 names out of the sample).
- **First sample** (seed 20261210, used for mending), first rule (fact box and years only): 262 of 296 people found,
  and 34 read as if they were words. Of 300 other pages, 1 was taken for a person, and that one is a person.
- **The same sample with the rule above:** 297 of 297 people found; 10 of 296 other pages taken for people.
- **A fresh sample** (seed 777, not used for mending): 284 of 292 people found, and 8 read as if they were words
  (about 1 in 37). 15 of 280 other pages were taken for people: albums, lists of musicians, ships, fictional
  characters, a horse. When a page is taken for a person he reads nothing, which is never wrong; it only means less
  to read.

So list P measures 20 known people, and the fresh sample says that about 1 page about a person in 37 still gets
through. That figure goes to the user with the result, whatever P shows.

**Words he follows.** He also reads up to 2 of the words linked in what he kept (`LIBRARY_MET`), so most of what he
would read from this file is linked pages. Read on the spent lists after the mending above: 240 followed words gave a
page. One was poor, "The following is a list of largest mammals by family.", and a title starting "List of" now
gives nothing. The rest showed nothing broken or wrong that I could see. Linked names of people ("John G. Avildsen",
"Sylvester Stallone", from "Rocky") were all held back as people.

**The program's own checks on this copy** (run before 18:54, on throwaway copies of the memory, deleted afterwards):
- `guard_test.py`: 10 of 10;
- `mind_test.py`: 69 of 69;
- `mind_view_test.py`: 70 of 70.

**The frozen copy** (18:54):
- `eyes.py` in the scratch folder:
  `fcb35c39f1c2d66cd5753ff1f5c35b0e51a12d79a09885a1ec06da4feac5a76c`.
- `tests\mini_wikipedia_trial.py`:
  `dce19f87935be6ab7c8509e2fadeb448f33946ae1b7f0e2e0fa03be92e15b73a`.
- The real `eyes.py` is untouched: `4034cd69e01b7283ced5c1c13e78f51395af2a7f61b9e5b2f5c08fe2daafcefb`.
- **Outside the freeze, if it is switched on later:** the value of `LIBRARY_WIKIS` and its comment, the README and
  the user-facing names. The reader itself (the class `_Opening`, `_zim_page`, `_loose_gaps`, the patterns `MANY_WORDS`,
  `NAME_PAGE`, `LIFE`, `PRONOUN` and `LIVING`, the opening of the file in `_run` and the choice of reader in
  `look_up`) is not changed after the run for this build.

**Added before the run, to the lines above:**
- **F:** among the texts of the words he follows from list Z, no broken text and none about a person. If F
  fails, nothing is switched on, and the user is told.
- **P is reported as a split:** text kept, "person", "many" or "none". Only "person" shows the person check
  working; a name that finds "many" or "none" says nothing about it either way. The line is unchanged: text kept
  for none of the 20.
- **The run is made once,** with `tests\mini_wikipedia_trial.py <scratch folder> library --trial`, into
  `tests\mini-wikipedia-trial.log`, and the log is read afterwards.

## Result of record

Run once at 18:55:05 to 18:55:12 (times from `date`), with the frozen copy above, into `tests\mini-wikipedia-trial.log`.
Written at 18:56, then corrected at 19:00 after a second look, before anything was reported: the headline now names
Z1 as well as P, line F counts list Z's own followed pages (61, not 62), and "ring light" is listed as a close call.
Read and judged by Claude, who wrote the reader; nobody else has checked it.

**THE TRIAL FAILS, on two lines: P, and Z1 (on Wikipedia's own misprints only).** By the rules written above, the
English Wikipedia stays switched off, and so does the mini file. Nothing in the reader was changed after the run (see
"After the run" below).

**P: FAILS.** Text was kept for 1 of the 20; the other 19 came out "person".
- The one: "Erwin Rohde" gave "Erwin Rohde was one of the great German classical scholars of the 19th century."
- This is the reader's fault, not Wikipedia's. The page opens "Erwin Rohde (German: [ˈɛʁvɪn ˈʁoːdə]; 9 October 1845 –
  11 January 1898) was …". The pronunciation inside the brackets became a gap, so the whole bracket was dropped, years
  and all, before the person check looked for the years. The page has no fact box marked as a life. "Scholar" is not
  on the list of what someone does for a living.
- He is one of the ten people from Nietzsche's own life on the list: exactly the kind of name he may hear.

**Z1: fails, strictly, on Wikipedia's own text only.** Nothing the reader broke.
- **Counted broken, as the rule says for Wikipedia's own misprints:** "toaster": "When cooked the bread browns due to
  the maillard reaction." Wikipedia's page has "maillard" in lower case (checked in the file's HTML).
- **Close call, graded the stricter way:** "tape measure": "metal (usually - hard steel alloy) strip". The odd dash
  is in Wikipedia's page; no word is misspelt.
- So: 2 broken counting the close call, 1 without it. Both are Wikipedia's own text, and both would read the same
  from any copy of Wikipedia of that date. Either way Z1 fails: the rule says misprints alone still fail it.

**Z2: passes.** Wrong: 0 of the 35 kept.
- **Close call:** "ring light" gave Wikipedia's page "Ring flash", because Wikipedia sends one name to the other. A
  ring flash is a related thing for cameras, not a ring light. Even counted as wrong, it is 1 of 35, and Z2 still
  passes.
- Loose but right: "label maker" gave "Label printer", which names label makers in its second sentence.

**Z3: passes.** Text was kept for 35 of 40. The other 5 were taken as lists of meanings: stool, bench, doormat, coat
hanger and "my headset".

**L: passes.** 33 of the 35 kept texts come with words to follow.

**S: passes.** The slowest lookup took 20 ms.

**F: passes.** The words followed from list Z gave 61 pages. None of them is broken, and none is about a person. (The
log's count of 62 includes one from list P: "Germany", followed from Erwin Rohde's text.)

**Taken together.** On things, the mini file reads better than any earlier trial. The reader broke nothing, no page
was wrong, and the template gaps that switched the English Wikipedia off are gone. What failed Z1 is Wikipedia's own
text. On people, it let 1 of 20 through here. On the random sample (below) it let through 8 of the 292 pages about
people that it found, about 1 in 37.

**What a next try would need** (not done; it needs the user's go-ahead and a new build):
- the person check should look for the years before a bracket holding a pronunciation is dropped;
- "scholar" and the like should be added to what someone does for a living;
- then a fresh trial on names never seen. Lists Z and P are now spent, like all earlier lists.
- **A choice for the user before any new lists are read: should Wikipedia's own misprints fail the trial?** Today
  they do. Earlier trials found about 1 blemish of Wikipedia's own in 36 texts. At that rate, a trial keeping 35
  texts has about a 63 in 100 chance of containing at least one (1 − (35/36)^35 = 0.627). So even with the reader
  mended, a new trial would more likely fail Z1 than pass it. Nothing is relaxed for this trial; the decision is
  for the next one.

## After the run

**The frozen copy is unchanged** (18:59, times from `date`):
- `eyes.py` in the scratch folder: `fcb35c39f1c2d66cd5753ff1f5c35b0e51a12d79a09885a1ec06da4feac5a76c`, as before the
  run.
- `tests\mini_wikipedia_trial.py`: `dce19f87935be6ab7c8509e2fadeb448f33946ae1b7f0e2e0fa03be92e15b73a`, as before.
- The real `eyes.py`: `4034cd69e01b7283ced5c1c13e78f51395af2a7f61b9e5b2f5c08fe2daafcefb`, untouched.

**A safe copy of the frozen reader** is now in the project, because the scratch folder can be cleared by a restart:
`tests\mini-dev\eyes.py`, with the same fingerprint `fcb35c39…a76c`, and `tests\mini-dev\viewer.html`, the same as
the program's own. It is not the program: nothing starts it, and the real `eyes.py` is the one in the project folder.

**Checking the cause of the Rohde miss** (diagnosis only, nothing changed): the reader's tidying step drops the
bracket "(German: [pronunciation]; 9 October 1845 – 11 January 1898)" because it holds a gap. Only then does the
person check run, on "Erwin Rohde was one of the great German classical scholars of the 19th century.", and it finds
nothing. Run on the paragraph before tidying, the same check says "person".

**The person measurement, re-run on the frozen copy** (`tests\mini_person_gate.py tests\mini-dev … 777`, 18:59). The
measurement before the run was made before the "List of" line went in, so it was repeated:
- **About people (300):** 284 held back as people, 8 not found, 8 kept as text. These are the same numbers as
  before, so the 1-in-37 figure stands: 8 of the 292 pages found.
- **Other pages (300):** 260 kept, 27 nothing, 13 taken for people. Before the "List of" line it was 265, 20 and 15.
