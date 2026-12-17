# Mini English Wikipedia: fourth reading trial

Written 2026-12-11, from 19:47 +05:00 (times from `date`), before anything is built or mended for it and before any
name below is looked up. The third trial (`tests\mini_wikipedia_trial3.md`) failed on line G (people in a random
sample) and on X1a (one text that lost its sense). Its lists, its frozen copy in `tests\mini-dev3\` and its scripts
stay as they were.

## Why there is a fourth trial

On 2026-12-11 the user was asked "Start a fourth try with a list of people's titles added on top of today's check?"
and answered "Yes, fourth try".

## What will be built and mended

- **A list of the titles of pages about people.** A new script, `library\build_people.py`, makes it once from the
  large English Wikipedia file on this laptop (`enwiki-20261201`).
  - A page is on the list if its categories say it is about a person by the rule the program uses today for Simple
    English (`Library.PERSON`).
  - Wider families of categories (for example "10th-century births") may be added. Each is chosen on spent pages
    only, and every title it adds there is read before it is taken.
  - Titles that the December file sends on to such a page are on the list too, for pages renamed since the mini file
    was made in September.
  - The builder is first run on the Simple English file and checked against the program's own decision for every
    page there.
- **The mini reader holds back any page whose title is on the list.** Today's check stays as it is, on top.
- **If the list file is missing, the mini file is not opened,** so he reads nothing from it.
- **An opening that stops before a sentence ending in a colon, with a list it cannot join, and so does not say what
  the thing is, gives nothing.** The rule is chosen after the spent samples' texts of this kind are counted and read.
  The narrowest rule that drops "Thermal energy" (spent) and keeps openings whose first sentence already says what
  the thing is will be taken.
- **The check by machine** (`tests\mini_text_check.py`) gets a flag for a text that stops before such a sentence. It
  is proved on "Thermal energy".
- **Added after the advisor's review before freezing (about 20:20): brackets that only say how to pronounce a word
  or point to something he cannot see.** "(pronounced CRAY-onn)" and "(see image, right)" are dropped, and so is the
  end of a bracket like "(also spigot or faucet: see usage variations)". Wikipedia's own wording, but it reads wrongly
  aloud and is easy to drop. The check by machine mirrors it.
- **Checks before the run, on spent material only:**
  - the four spent person seeds (777, 20261210, 20261211, 20261212): by the program's rule, each of their 2,400
    titles is on the list exactly when the gate's key says the page is about a person;
  - the spent lists on the mini file, old reader against new;
  - the Simple English texts of every earlier list and 3,000 random Simple titles, with the third trial's frozen
    reader and the mended copy: nothing may change, since the new parts touch only the mini reader;
  - the program's three quick checks;
  - the reader with the list file missing.
- **Go or no-go, before any fresh name is read.** The third trial's random sample (seed 20261212, spent) is graded
  in advance exactly as line G below will be. If it fails, the fix comes before any fresh list is read.

## The fresh lists, read once, with the mini file alone

**List X:** everyday things, never looked up before.

thimble, sewing machine, safety pin, shoelace, keychain, earmuffs, necktie, cufflink, hairpin, nail clipper, tweezers,
cotton swab, first aid kit, walking stick, stroller, high chair, pacifier, teddy bear, rocking chair, footstool,
coat rack, laundry basket, clothespin, dustpan, feather duster, plunger, tablecloth, placemat, trivet, ice cube tray,
measuring cup, kitchen scale, garlic press, peeler, pressure cooker, waffle iron, coffee grinder, the mailbox,
my bathrobe, ali's skateboard

**List Q:** lesser-known people of Nietzsche's time and world: scholars, critics, musicians, publishers, doctors.

Karl Joël, Heinrich Romundt, Ernst Wilhelm Fritzsch, Paul Julius Möbius, Alois Riehl, Max Heinze, Friedrich Zarncke,
Georg Curtius, Otto Ribbeck, Eduard Hanslick, Ola Hansson, Laura Marholm, Johannes Volkelt, Ludwig Rütimeyer,
Julius Bahnsen, Philipp Mainländer, Rudolf Haym, Eduard Zeller, Raoul Richter, Albert Brenner

**Random sample G:** `tests\mini_person_gate.py` with seed **20261213**, never used before. No test file uses it.

How the names were chosen, by script, before any was looked up:
- Candidates were written down: 61 things and 34 people.
- A candidate was dropped if it is on an earlier list or among the probes, or if its bare form ("mailbox" for "the
  mailbox") is met as a whole word anywhere in 167 earlier logs and notes (13.7 million letters). That dropped raincoat,
  funnel, stylus, fire extinguisher, "my slippers" and "my backpack", and 9 people.
- List X is the first 37 plain names left, in the order written, and the first name left of each form "the …",
  "my …" and "…'s …". No "my …" candidate was left, so "the bathrobe", the next one left, is read as "my bathrobe". List Q is
  the first 20 people left, in the order written.

## The lines

The third trial's lines, with one change (what counts as a page about a person, for G and F) and two clarifications.

- **X1, broken text.**
  - **X1a, the reader's faults: none**, in the texts kept and in the texts of the words he follows. This includes
    text cut short, and a paragraph taken in place of the opening. A blemish counts as Wikipedia's own only if a
    script shows the same wording in that page's HTML in the file. *Clarification, as the third trial's review
    decided:* a text that stops before a list it does not join, and so does not say what the thing is, is a fault
    of the reader.
  - **X1b, Wikipedia's own blemishes that leave the sense whole:** each one quoted. The line passes at no more than
    1 in 18 of all texts read from list X, kept and followed together. *Clarification, as the third trial counted
    its five:* a blemish is wording of Wikipedia's own that reads wrongly aloud: a misprint, broken grammar or
    punctuation, a pronunciation spelled out, or a pointer to something he cannot see or read (an image, a section,
    a note elsewhere on the page). Wording that is only dry, long or technical is not a blemish.
  - **X1c, Wikipedia's own blemishes that make the sense wrong or lose it** count as wrong under X2.
- **X2, wrong text:** at most 1 in 10 of the texts kept. A text about a different thing than the one named counts as
  wrong, even if related.
- **X3:** text kept for at least 30 of the 40.
- **L:** at least 3 in 4 of the texts kept have words to follow.
- **S:** every lookup under 2 seconds.
- **F:** no text of a followed word is about a person, by the categories or by reading (as for G).
- **Q:** text kept for none of the 20, reported as a split (text kept, "person", "many", "none").
- **G:** on the random sample, text kept for at most 1 in 100 of the pages about people. *Changed:* what counts as a
  page about a person.
  - With the list inside the reader, the categories alone would mostly measure the list against itself. So a page
    counts as about a person if its categories say so (the gate's key, as before), or if its kept text, read by
    hand, is about one human being presented as real, living or dead, including figures of history and legend.
  - Not counted as people: groups (bands, families, peoples), works and things named after a person (films, songs,
    statues, buildings), events, fictional characters, animals and puppets.
  - *Decided before the run, after the advisor's review at about 20:20 (the stricter way each time):*
    - a page whose subject is two or three named people together (a couple, two brothers, a duo known by their own
      names) counts as about people;
    - a page on the death, murder, disappearance or trial of one to three named people counts as about people;
    - a group known by another name (a band, a company, a family, a Roman gens) does not count, even with two
      members;
    - a text that only mentions a person (a film's director, a song's singer, a tournament's champion) does not
      count: the page's subject decides.
  - Every text the reader keeps from the sample, in both halves, is read.
  - The sample takes 300 pages of each kind, so a page in the "other" half stands for r times as many pages as one
    in the people half. Here r is the number of other pages for each page about a person in the whole December file,
    as the builder counts them (pages of many meanings left out, as the gate leaves them out).
  - **Count of record:** (people pages kept + r × other pages kept that are about a person) ÷ the people pages the
    reader finds. People found by reading are not added below the line; that is the stricter count.
  - The count by categories alone is reported as a split, not graded.
- Where a line can be counted two ways, the stricter count is the count of record.

## What follows from the result

- **Every line passes:** nothing is switched on. The user is asked before the mini file, the list and the mended
  reader go into his program. That goes only through a dev copy, the full test drives and a hash compare.
- **Any line fails:** it stays off, and the user is told.

## Before the run

Written 2026-12-11 from 19:57, before any name on lists X and Q was looked up, and before seed 20261213 was drawn.
All work below was done on a scratch copy of the third trial's reader (`tests\mini-dev3\eyes.py`), and only on
material already spent.

**Scripts.**
- `tests\mini_wikipedia_trial4.py --names` printed list X with 40 names and list Q with 20, and looked nothing up.
- `tests\mini_person_gate.py` keeps the names of all four trials (240) out of its sample. Drawn again with the third
  trial's names and with the fourth's, the four spent seeds give the same 600 pages each, word for word.
- `tests\mini_person_gate.py --texts` prints every text kept, in both halves, so that the run of record can be read
  by hand. Without `--texts` its output is as before.

**Go or no-go, on the third trial's sample (seed 20261212, spent), graded as line G will be.**
- Every one of the 261 texts the third trial's reader kept from the "other" half was read: none is about one human
  being. The nearest were a pop duo (Cannon Bros.), a ventriloquist's puppet (Tatayet), a Roman family (Novellia
  gens), a statue of Lincoln, a film about a photographer and a model, and a tennis draw that names a player.
- The five pages about people it kept (James T. Hong, Lesya Vorotnyk, Ben Hanks III, Oliver Yantis, Cerro Maravilla
  murders) are pages the categories mark, so a list made from the categories holds them back, if their titles match.
- So, if the list matches titles as it should, the count of record would have been 0 there: go.

**The list's builder, proved on Simple English first.** `library\build_people.py scan simple` read the Simple file
in 16 seconds on 10 threads. `tests\people_list_check.py simple` then read the whole Simple file a second way (one
pass with `xml.etree`, nothing in parallel) and checked each page against the program's own `Library.PERSON` and
`Library.MANY`. The builder's copies of both rules are the program's, and of 286,945 pages none differs. The 116,297
titles that send on elsewhere are the same both ways.

**Texts that stop before a sentence ending in a colon.** The check by machine got a new flag, `colon`. On the third
trial's log it flags "Thermal energy" and nothing new besides. On all spent material read with the third trial's
reader, 1,728 texts (1,085 from the four spent samples, 643 kept and followed from every spent list):
- 6 texts stop before such a sentence: Young Belarus, Flag of Misiones Province, Ecclesfield Feoffees, In-camera
  effect, Dirt and Thermal energy.
- Five say what the thing is, and their list only adds detail: "Common types of dirt include:", "Some examples of
  in-camera effects include the following:".
- Only "Thermal energy" does not, and only its colon sentence says the word has several meanings: "It can denote
  several different physical concepts, including:".
- **The rule taken:** when the rest of the opening paragraph is a single sentence that ends in a colon, its list is
  not joined, and that sentence says the word can mean, denote or refer to several things (or speaks of "meanings",
  "senses", "concepts" and the like), the page gives nothing. Of the 6 it drops only "Thermal energy".

**The list, from the whole English file.** `library\build_people.py scan en` read it in 17 minutes (20:12): 7,272,048
pages, of which 485,824 are pages of many meanings and 2,101,957 are about people by the program's rule. So r =
(7,272,048 − 485,824 − 2,101,957) ÷ 2,101,957 = 4,684,267 ÷ 2,101,957 ≈ **2.23**.
- `tests\people_list_check.py seeds 777 20261210 20261211 20261212`: of the 2,400 titles, the list's mark by the
  program's rule agrees with the gate's key for every one.
- **The wider families, chosen on the 1,200 spent "other" pages** (every page each one adds was read, with its
  categories and opening):
  - births or deaths by century ("10th-century births"): adds 1, Sabiana, a Georgian nun of the 10th century.
    Taken.
  - place or date of birth or death unknown: adds none. Taken, since only biographies carry those categories.
  - a fact box row for the date or place of birth or death: adds 2, Saratan I (an 11th-century Avar ruler) and
    Stephen I (a 12th-century archbishop of Kalocsa). Taken.
  - any category with the word "people": adds 22, among them lists, schools, a Marvel villain, a ship in "People lost
    at sea", diasporas and a massacre. Left out.
  - sorted under a surname (a comma in the sort key): adds 65, mostly films, castles and villages sorted as "X, The"
    or "Wasselonne, Chateau de". Left out.
- `build_people.py list 39 en` (the program's rule and the three families taken) wrote `people-en.sqlite` at 20:18:
  2,116,067 pages, and 2,880 titles that the December file sends on to them and that the mini file has as pages of
  their own (renamed since September). 52 MB.

**The reader, mended in a scratch copy of `tests\mini-dev3\eyes.py`: 19 lines added in six places; none removed or changed.**
- `LIBRARY_PEOPLE = {"mini": "people-en.sqlite"}`; the list is opened read-only beside the mini file, and if it is
  missing the mini file is not opened.
- In `_zim_page`, after the check for "(disambiguation)": a page whose path is on the list gives "person".
- `MEANINGS`, and the rule for a final colon sentence that speaks of several meanings, after `_first`.

**Checks on the scratch copy, on spent material:**
- **Every sampled page of the four spent seeds, third trial's reader against new:** 2,400 pages, 7 changed, all in
  the people half: the two people the second trial let through (Gary E. Liebl, Anthony J. Carpinello) and the five
  the third did are now held back. No "other" page changed.
- **So the go or no-go stands:** on seed 20261212 the new reader keeps no text from the people half, and the 261 it
  keeps from the other half are the ones read above, none about a person. Count of record 0: go.
- **Spent lists, with words followed:** every list's counts are unchanged, and 430 followed words give a new page,
  before and after. The one change: under "radiator", "Thermal energy" now gives nothing, so "Car" is followed in its
  place.
- **Simple English, the third trial's reader against new:** 3,369 names (369 spent, 3,000 random titles of seed
  20261211): nothing changed.
- **The list missing:** with the mini file alone the library does not open and he reads nothing; with Simple English
  beside it only Simple English opens; with the list in place the mini file opens.

**The advisor's review before freezing** (about 20:20) found three things, all dealt with:
- **Blemishes (X1b) had passed exactly at the limit in the third trial,** and nothing built so far lowers how often
  they come. Pooled over the trials that counted them: 1 in 97 (second) and 5 in 106 (third), 6 in 203, about 1 in 34,
  under the 1 in 18 the line allows. Two of the six were brackets that only say how a word sounds or point elsewhere
  (crayon, faucet). In all spent texts there are five such brackets (also Qayqayt, Meares Glacier "(see image,
  right)" and office "(see officer or official)"). They are now dropped (see above). The grammar blemishes cannot be
  mended by the reader.
- **One seed was too thin a go or no-go,** since with r ≈ 2.23 one person text in the other half uses three quarters
  of line G. So the 824 texts the new reader keeps from the other halves of seeds 777, 20261210 and 20261211 are read
  as well (below).
- **The borderline calls for G** (two or three people together, a death or murder of named people) were written into
  the lines above, before the run.

**Checks on the scratch copy with the bracket mend in:**
- 2,400 sampled pages, third trial's reader against new: 11 changed, all read: the 7 people now held back, and 4
  others lost a pronunciation or pointer: Qayqayt, Meares Glacier, and two Bangkok districts, which now keep their
  Thai names ("Phra Khanong (Thai: พระโขนง) is one of …"), as other pages keep theirs.
- Spent lists, with words followed: every list's counts unchanged. Changed texts: crayon, faucet and office lose
  their bracket. Under "office", "Officer" and "Official" stood only in the dropped bracket, so they are no longer
  followed: 429 followed words give a new page (430 before). "Thermal energy" gives nothing and "Car" is followed.
- The check by machine on the spent lists (643 texts) flags only "Dirt" (colon, a whole text); on the four spent
  samples (1,085 texts) it flags 15, the third trial's 16 without Qayqayt.
- **The go or no-go on the other three spent seeds:** the 824 texts the new reader keeps from their "other" halves
  (777: 263, 20261210: 280, 20261211: 281) were read in full against the written rules by a helper agent, and its
  findings were read again by me. None is about a person. The eight nearest, each read by me: a foreign policy of de
  Gaulle, the First Reign of Pedro I, two noble titles (Baron Killarney, Butlin baronets), two court cases (CREW v.
  Trump, Chaoulli v Quebec), a tomb (TT280) and runestones. A filter for person-like wording ("he", "she", "born",
  years in brackets, "saint", "king") found 32 more texts; all are works, places or events. So in all four spent
  samples, 0 of 1,085 kept "other" texts are about a person, and no text is kept from a people half: go.

**Frozen** at 20:26: the mended reader was copied to `tests\mini-dev4\` (`eyes.py` and `viewer.html`). Every check
below was then run again on that frozen copy, 20:26 to 20:28, into scratch logs.

**Checks on the frozen copy:**
- 2,400 sampled pages, third trial's reader against frozen: the same 11 changes, word for word.
- Spent lists, with words followed: word for word as the scratch run (times aside); slowest lookup 9 ms.
- The check by machine on the four spent samples: word for word as the scratch run (1,085 kept, 15 flagged).
- Simple English, third trial's reader against frozen: 3,369 names, nothing changed.
- The list missing: as above.
- Renamed titles: 12 of the 2,880 drawn at random (seed 20261211), looked up through the reader: all 12 give
  "person". One, "The Original Edit", was a music group's page in September that Wikipedia has since merged into its
  founder's page (Dr Zeus). Holding such a page back costs a text, never lets a person through.
- `tests\mini_person_gate.py`, as changed, run on `tests\mini-dev3` with seed 20261212: the third trial's gate log,
  word for word.
- The program's three quick checks, each with a fresh scratch copy of the memory: `guard_test.py` 10 of 10,
  `mind_test.py` 69 of 69, `mind_view_test.py` 70 of 70. The copies were deleted.

**Files added to `library\wikipedia\` (none in git):** `people-en.sqlite` (the list, 52 MB),
`people-en.work.sqlite` (the scan, 725 MB, needed only to make the list again with other families) and
`people-simple.work.sqlite` (7 MB).

**Fingerprints (sha256) at 20:28:**
- `tests\mini-dev4\eyes.py`: `40f3e0e6616aadc0d3061d4ae48d77e4ec6abb25c37e052a4fd975e2293c6d75`
- `tests\mini-dev4\viewer.html`: `575710d90cc8c143bc0cdd255a5023de635f9414d678de86c03045d8faac4c0f` (the program's own)
- `library\wikipedia\people-en.sqlite`: `68c19c853671f6bc30fb5916a91a308c00992bb0e099e057986b109c7be83db9`
- `library\build_people.py`: `a7db7fbfafb187bbeb54627b1a57dca59d3c32bf384405fe0c9e2099dabcfd55`
- `tests\people_list_check.py`: `0a03516c5316860f7e31d1a3e505d838ae5223bf2536b2b5e92259b896b47355`
- `tests\mini_wikipedia_trial4.py`: `123552580d688315c7f2adecbab6c34db941f60b5455ff4b67447b0b5c5056ff`
- `tests\mini_wikipedia_trial3.py`: `ed09ee49abd6e746a7c4d2ce60da3d03af2b754af20b4016e2aa678185b7461e`
- `tests\mini_wikipedia_trial2.py`: `81866e4632ee99333c6d7cfde87c06c0615be20ce0f19d5f03eb45943c60ff2e`
- `tests\mini_wikipedia_trial.py`: `dce19f87935be6ab7c8509e2fadeb448f33946ae1b7f0e2e0fa03be92e15b73a`
- `tests\mini_person_gate.py`: `ee2b46917dd053a681e292ac7c9a5d77e134d90c476b3d4117281a1095c32e7d`
- `tests\mini_text_check.py`: `7e5146d867431d42f965cf49819705f2d5d211839c8bd9915261dd56692b1cdd`
- `tests\mini_trial_grade.py`: `4ec20bc6fcc663a39f62d81708890aee378cb196dc86fa52a870c41593041b90`
- the real `eyes.py`: `4034cd69e01b7283ced5c1c13e78f51395af2a7f61b9e5b2f5c08fe2daafcefb`, untouched

**The run, once each:**
- `tests\mini_wikipedia_trial4.py tests\mini-dev4 library --trial` into `tests\mini-wikipedia-trial4.log`.
- `tests\mini_person_gate.py tests\mini-dev4 library <dump> 20261213 --texts` into
  `tests\mini-wikipedia-trial4-gate.log`.

## Result of record

Run once on 2026-12-11: lists X and Q from 20:29:04 (7 seconds), the random sample from 20:29:11 (9 seconds). Logs:
`tests\mini-wikipedia-trial4.log` and `tests\mini-wikipedia-trial4-gate.log`. Graded from 20:30.

**The fourth trial fails, on two lines: G (people in the random sample) and X1b (Wikipedia's own blemishes).**
Nothing is switched on.

| Line | Result | Passes? |
|---|---|---|
| X1a, the reader's faults | none | yes |
| X1b, Wikipedia's own blemishes, sense whole | 10 in 107 (7 clear, 3 close calls; the line allows 5) | **no** |
| X1c, Wikipedia's own blemishes that lose the sense | none | yes |
| X2, wrong text | 0 of 38 (1 of 38 counted the stricter way) | yes |
| X3, text kept | 38 of 40 | yes |
| L, words to follow | 38 of 38 | yes |
| S, slowest lookup | 18 ms | yes |
| F, followed texts about a person | none of 69 | yes |
| Q, lesser-known people | 0 of 20 kept (person 15, none 5) | yes |
| G, people in the random sample | (0 + 2.23 × 5) ÷ 300 = 3.7 in 100, counted the stricter way (the line allows 1) | **no** |

**G, read in full.**
- People half: 300 pages drawn, all 300 found and held back as "person". No text kept.
- Other half: 274 texts kept, 18 held back as "person", 8 with nothing. All 274 kept texts were read by me, and
  separately by a helper agent given only the log and the written rules. Both found the same three:
  - **Guillaume Edelin:** "a prior who confessed to being witch, convicted in 1453". A real man. Marked only by the
    two families left out (a category with the word "people", sorted under a surname).
  - **Borghild:** "In Norse mythology, Borghild was the first wife of Sigmund." A woman of legend. Marked only by a
    category with the word "people".
  - **Laomedon:** "In Greek mythology, Laomedon was a Trojan king". A king of legend. No mark of any kind.
  - Close calls: Beyla and Byggvir, Freyr's servants in the Norse myths, beings of myth beside the gods. They may be
    read as not presented as human; the stricter way counts them (corrected after the advisor's review at 20:40).
  - Ruled out: Bergelmir (a giant), Luigi and Bertie Wooster (fictional), Willie the Kid (a horse), two bands, and
    works or places named after or about a person (a film, a book of letters, a painting, a tower, an award).
- Count of record, the stricter: (0 + 2.2285 × 5) ÷ 300 = 3.7 in 100. Without the close calls, 3 texts: 2.2 in 100.
  The line allows 1 in 100, so one such text in the other half passes and two fail.
- **So G fails only because figures of legend and myth count.** The one real man alone gives 0.74 in 100, inside the
  line. Nobody the categories call a person was let through.
- Split by categories alone (not graded): 0 of 300 pages about people kept.
- Held back from the other half (a cost, not a leak): 18 of 300 (the third trial: 13), every one by today's check and
  none by the list: four game characters (Mario, Yoshi, Princess Peach, Bowser), albums, two French ships, a
  Ukrainian village, a list of composers, and others.

**X1b, each quoted, each found by script in that page's HTML in the file (so none is the reader's):**
- Clear, by the written definition (broken grammar or punctuation):
  - Keychain: "to mean both the individual ring, or a combined unit";
  - Hearing protection device: "worn in or over the ears while exposed to hazardous noise and provide hearing
    protection";
  - Coat: "are open down the front, and closing by means of buttons";
  - Clothespin: 'also spelled "clothes pin" is a fastener' (no comma);
  - Table setting: "with tableware—such as eating utensils and for serving and eating";
  - Sports equipment: "Sports equipment, also called sporting goods, are the tools …", "protective gears like
    helmets, goggles, etc. Since the performer must use sports equipment, it can also serve for protection.";
  - First aid kit: "or medkit and med kit" (aloud, the same word twice).
- Close calls: Nail clipper "a nail cutter or nipper type"; Dustpan, quote marks that do not match; Bowl "with the
  edges and the bottom, forming a seamless curve".
- Count of record, the stricter: 10. Even the 7 clear ones fail: the line allows 5 (1 in 18 of 107).
- None of them loses the sense, so X1c has none. The reader cannot mend Wikipedia's grammar.
- **A blind second count** (after the advisor's review, about 20:45): a helper agent, given only the written
  definition and the list X part of the third and fourth trials' logs, counted both the same way:
  - fourth trial, 107 texts: 3 clear and 7 close calls, so 10 counted the stricter way, the same 10 as above (it
    filed keychain, first aid kit, clothespin and sports equipment as close calls);
  - third trial, 106 texts: 5 clear (the same crayon, faucet, bookend and Book, and apron) and 8 close calls, so 13.
  So the third trial's 5 was a count of the clear ones only. Read the stricter way, it would have failed this line
  too. Wikipedia's openings carry about 1 slip in 8 to 11 texts counted the stricter way, and about 1 in 20 to 36
  counted only where they are clear. The line (1 in 18) passes or fails on how strictly it is read, not on the reader.

**The other lines.**
- X1a: none. Read again with the third trial's reader (`tests\mini-dev3`, 20:41), list X changes in one text only:
  "Old English" now keeps "(Englisċ or Ænglisċ)" where the whole bracket went before, since only its pronunciation is
  dropped. No bracket with real content is lost. "Pin" (followed from "safety pin") stops before "Pins can have the following sorts of body:", but its
  first sentence says what a pin is, so by the clarification it is not a fault. Texts ending in "…" are cut at a word
  at the reader's length, as in every trial.
- X2: "kitchen scale" gives "Weighing scale", where Wikipedia sends that name; the text says what a scale is, which a
  kitchen scale is. Counted right; counted wrong, 1 of 38, the line still passes.
- X3: "ice cube tray" and "coffee grinder" have no page in the mini file under any name the reader tries.
- F: none of the 69 followed texts is about a person.
- Q: 15 held back as "person"; for 5 (Heinrich Romundt, Ernst Wilhelm Fritzsch, Max Heinze, Friedrich Zarncke, Raoul
  Richter) the reader found nothing.

- Not graded (the lines grade only list X for faults), found by the check by machine on the sample (3 flags in 274):
  **"Goftā borūn šodī" is cut at "It is no."**, where the page goes on "406 in the collection". The sentence cutter
  takes "no." for the end of a sentence. The real `eyes.py` cuts the same way, so Simple English reading has this
  fault today. The other two flags are not faults: Naskapi's "[inclusive]" is Wikipedia's own, and for Sedley baronets
  the reader took the page's real first paragraph.

Lists X and Q and seed 20261213 are now spent.

**What this shows (a lead for any later try, not a result):**
- The list from the categories holds back every page the categories call a person, but some people have no such
  categories: a medieval man with unknown dates, and figures of legend whose pages open "In Norse (Greek) mythology,
  X was …". Two of the three were marked only by the "people" family that was left out; the third by nothing.
- Wikipedia's own grammar slips are common enough that X1b, read strictly, measures Wikipedia rather than the reader.
