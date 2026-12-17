# Bringing the reading fixes into his program

Written 2026-12-14, from 12:11 +05:00 (times from `date`), after the scratch copy was mended and before any text was
read with it.

## Why

The four mini English Wikipedia trials (`tests\mini_wikipedia_trial.md` to `tests\mini_wikipedia_trial4.md`) found
faults in parts of the reader that the Simple English Wikipedia he reads today also goes through. On 2026-12-14 the
user was asked "Bring the reading fixes into his real program next?" and answered "Yes, bring them in".

## What is mended, in a scratch copy of the real `eyes.py`

The real `eyes.py` is `4034cd69e01b7283ced5c1c13e78f51395af2a7f61b9e5b2f5c08fe2daafcefb`. The copy differs from it in
two places only, `HATNOTE` and `_first` (8 lines in place of 3). Nothing made for the mini file comes along.

1. **A sentence cut at a short form with dots before a figure:** "since at least A.D." (the page goes on "79 and has
   since …"). Mended in the second and third trials' copies and read there on some 4,000 texts.
2. **A full stop inside brackets ending the text:** "(Pub. L. 87–30, 75 Stat." Mended in the third trial's copy. The
   user was told of three faults; this fourth sits in the same function as the first and is known to be in the real
   reader (it mended two Simple English texts in the third trial's comparison), so it comes along and the user is told.
3. **An opening taken for a "see also" note because it says "may also refer to"** after its first sentence. Mended in
   the third trial's copy: the words count as a note only in the paragraph's first sentence.
4. **New: a sentence cut at "no." before a figure:** "It is no." (the page goes on "406 in the collection"). Found in
   the fourth trial's sample and mended nowhere yet. The rule taken is the narrowest: the word "no" in small letters,
   a full stop, and a figure next. "no" is not added to the list of short forms, which would join every sentence
   ending in the word "no" to the next one.
   - Known cost: "The answer is no. 40 people left." would now run on as one sentence.
   - "Vol.", "op.", "pp." and the like before a figure stay a known limit unless the search below shows them cutting
     a text he reads.

## What must be seen, written before looking

- **The third trial's names** (309 spent names and 3,000 random Simple titles, seed 20261211, with
  `diff_simple.py` as it was), real program against the copy: the same three changed texts the third trial recorded
  ("Sir Thaddeus …", "Warner Bros. Discovery Latin America …", "Borussia V.f.L. 1900 Mönchengladbach …"), and beyond
  them only texts where "no." stands before a figure. Anything else is a slip in the port.
- **A search for the rare cases.** A script read all 286,945 Simple English pages (12:07) and wrote down every page
  whose first 3,000 letters hold a short word, a full stop and then a figure: 24,559 places. Most are inside
  footnotes, which he never reads. Every such page is looked up with the real program and with the copy, and every
  text that changes is read. A change must be one of the four kinds above and must be better than before, or no
  worse. If the "no." rule joins sentences wrongly, it is narrowed or dropped.
- **The same for "may refer to":** every page whose opening holds "may refer to" or "may also refer to" is looked up
  with both, and every change read. Pages that only list meanings must still give nothing.
- **Four new checks** in the first-sentences part of `tests\mind_view_test.py`, one for each fault. Each must fail on
  the real program and pass on the copy.
- **Then the copy is frozen** and gets the four quick checks and the three long runs (`library_drive.py`,
  `mind_people.py`, `mind_drive.py`), each with its own scratch memory and the network blocked. If a run's expected
  text changes, the reason is read before anything is touched.
- **Only then** is the copy put in place unchanged, its fingerprint compared, and the four quick checks run again on
  the installed program.
- **His memory is not rewritten.** What he has already read stays as it was read. Whether any name he already knows
  would read differently now is checked on a scratch copy of his memory and told to the user.

## What was seen

### First pass, 12:11 to 12:20 (the copy with the four mends exactly as listed above)

- **The third trial's names** (3,309): 3 changed, the same three texts as in the third trial. No "no." case among them.
- **The four new checks:** on the real program 70 of 74 (the four new ones fail, as they must); on the copy 74 of 74.
- **"may refer to":** 1,930 pages hold the words in their opening. 88 give a text with the copy; 16 changed, every one
  read. In all 16 the real program reads a later paragraph in place of the opening, or nothing, and the copy reads the
  true opening ("Missile" began "For example, cruise missiles have carried …"; it now begins "In military
  terminology, a missile is a guided air weapon …"). No page that only lists meanings became readable.
- **Short word, full stop, figure:** 24,559 places on 18,961 pages. 11,789 of those pages give a text; 62 changed,
  every one read (5 of them are "may refer to" pages from the list above).
  - 55 are better: whole where they were cut, or reading on to a second whole sentence where they stopped after one.
  - 4 run on to the length limit and end in "…", because Wikipedia itself never closes a bracket there ("A∴A∴",
    "Kinderszenen", "Clave Única …", "Romanization of Greek"). Nothing is lost; the text is longer. This was a known
    limit of the bracket rule.
  - 2 are no better and no worse: "Habituation" (a source note set in the page's own text, cut before and after) and
    "Tenpō calendar" (the page's own unclosed bracket and doubled full stop; one more sentence is read).
  - 1 goes from a broken piece to nothing: "Valley Forge National Historical Park" read "… Park (est." and now gives
    nothing, because its first whole sentence has a measure left out of it and a sentence with a gap is not kept.
  - "no." alone changed 2 texts in all of Simple English: "British Rail Class 89" ("Only one unit was built, no.")
    and "Symphony No. 33 (Haydn)" ("… same time as Symphony no."). Both are whole now. It joined no two sentences
    wrongly.
- **What is still cut** (texts of the copy that end at a short word the page follows with a figure, found by script
  and read): "Vol."/"vol." 4 texts ("… her album Oral Fixation Vol."), "Op." 2 ("The Op."), "Nos." 1, "Pt." 1,
  "Bros." 3 ("Super Mario Bros." before "2" or "3"), "Sept."/"Oct." 2, "AD." 1.

### A widening, written at 12:23 before it was tried

The rule written above said that "Vol.", "op." and the like stay a known limit "unless the search shows them cutting
a text he reads". The search shows them: 8 texts end at "Vol.", "Op.", "Nos." or "Pt.", against 2 for "no." itself.
These are the same kind of word as "no.": short forms that exist only to stand before a number (number, numbers,
volume, opus, part). So the "no." rule is widened to that family and no further: **"no", "nos", "vol", "vols", "op",
"pt" or "pts", in small or capital letters, with a full stop and a figure next, does not end a sentence.**

- Left as known limits, measured above: months ("Sept. 15"), "Bros. 2", and "AD. 97" written without its dots.
- The first-pass copy is kept aside. The widened copy is compared with it on all 18,961 pages and every change is
  read; each must be one of the 8 texts above or the same kind, and better than before. Then the comparisons and
  checks above are run again on the widened copy. If the widening joins sentences wrongly it is dropped and the
  first-pass copy goes on.

### The widening tried, 12:23 to 12:40

- **First-pass copy against the widened copy, all 18,961 pages:** 112 texts changed, every one read.
  - 7 of the 8 texts that ended at "Vol.", "Op.", "Nos." or "Pt." are whole now ("… her album Oral Fixation Vol. 2.").
  - The 8th, "Mazurkas, Op. 30 (Chopin)", goes from "The Op." to nothing: its only sentence trails off into a list,
    and what trails off into a list is not kept.
  - 104 read on to a second whole sentence where they stopped after one. They are almost all pages on pieces of
    music ("Symphony No. 9 in D minor, Op. 125, is a symphony …"): the full stop of "Op." had been counted as the end
    of a first sentence, so he stopped after the true first one.
  - 1 more text of the widened copy gives nothing (the mazurkas), so 11,788 of the pages give a text.
  - No two sentences were joined wrongly. The widening stays.
- **The new check now also tries "Vol. 2".** `tests\mind_view_test.py`: real program 70 of 74 (the four new checks
  fail), first-pass copy 73 of 74 (the check with "Vol." fails), widened copy 74 of 74.
- **Real program against the widened copy, run again:**
  - the third trial's 3,309 names: 5 changed. The same three as before, and "Slade Alive Vol. 2" and "Piano Sonata
    No. 15 (Beethoven)", which read on to a second sentence;
  - the 1,930 "may refer to" pages: 16 changed, word for word the first pass;
  - the 18,961 pages: 174 changed. A script compared them with the two lists already read: they are those 62 and
    those 112, word for word, with none in both and none besides.
- **Still cut, left as known limits:** 13 texts of the copy end at "Bros." (9, of which some are true sentence ends:
  "… first appeared in Super Mario Bros."), "Sept." or "Oct." (2), "AD." (1), or inside a footnote that leaked into
  the text (1, "Sachin (princely state)").
- **Seen on the way and not touched** (other faults, in the real program and in the copy alike): "New Super Mario
  Bros. Wii" gives a "For the sequel …, see …" note as its text; "Sachin (princely state)" shows a piece of a
  footnote; "Lakitu" and "Tenpō calendar" start without their name ("is a recurring …").
- **His own memory** (a scratch copy of `things.json`, deleted after): it holds 14 names and nothing he has read.
  Those names and the words their pages lead on to, two steps out, are 130 look-ups; 121 give a text; none differs
  between the real program and the copy.

## The copy is frozen (12:40)

- `eyes.py` of the copy: `45dfd86c7a414a5a0313e1ef4cea46fd32a9aa49947126be8184a76cbb4ea0f2`. It differs from the real
  program in three places and no others: `HATNOTE` (2 lines for 1), a new line `NUMBERED`, and `_first` (6 lines
  for 2).
- `viewer.html` of the copy is the program's own: `575710d90cc8c143bc0cdd255a5023de635f9414d678de86c03045d8faac4c0f`.
- `tests\mind_view_test.py` with the four new checks: sha256 written under "What the runs showed" below.
- From here the copy is not edited. It gets the four quick checks and the three long runs; if all pass it is put in
  place unchanged and its fingerprint compared. If one fails, the reason is read first and nothing is put in place.

## What the runs showed

All on the frozen copy (`45dfd86c…`), no other python running, each with its own scratch memory, deleted after.

- **The four quick checks, 12:40:** `guard_test.py` 10 of 10; `tell_test.py` all pass; `mind_test.py` 69 of 69 (the
  wording sent to the language model is unchanged, byte for byte); `mind_view_test.py` 74 of 74
  (`57f266a7da5e2548631c5209c8e25921787e1bdb75b0151276dd8ba9072e7c67`).
- **`library_drive.py`, 12:41 to 12:44:** 27 of 27. No expected text changed: the page on cars and the page on
  vehicles read as before. No outgoing connection was tried.
- **`mind_people.py`, 12:44 to 12:47:** 8 of 8. Read as text only: his thought "Omar is my guide's brother. He skis
  every winter." and his question "Does Omar have a favorite ski spot?" say what he was told and nothing else; no
  description of a person was passed on; the name was not looked up. No outgoing connection was tried.
- **`mind_drive.py`, 12:47 to 12:53:** 39 of 39. With all three models loaded and his library open he looked 6 times
  a second in the middle (lowest 4, highest 9); 0 of 165 seconds fell under 4 looks; the graphics chip was at 3,905
  MiB at most. The lines are 5 or more in the middle, fewer than 1 second in 10 under 4, and at most 5,000 MiB. The
  car's page read as before ("Automobile", then "Vehicle" and "Wheel"). No outgoing connection was tried.

## Put in place (12:53)

- No python was running. The old program (`4034cd69…`) is the one in git's last commit; a copy is also in the
  scratch folder.
- The frozen copy was copied over `eyes.py`. The installed file is
  `45dfd86c7a414a5a0313e1ef4cea46fd32a9aa49947126be8184a76cbb4ea0f2`, byte for byte the frozen copy. `viewer.html`
  was not touched (`575710d9…`).
- **The four quick checks on the installed program, 12:54:** 10 of 10, all pass, 69 of 69, 74 of 74.
- His real memory was not written to: its three files still carry their time of 8 December. Every test ran on a
  scratch memory, and every scratch memory was deleted.
- Nothing is committed.

## In short, as it stood at 12:55 (overtaken: the last part of this file, "In short", has the counts of record)

- Mended in the program: a short form with dots before a figure ("A.D. 79"); a full stop inside brackets; "may also
  refer to" after an opening's first sentence; and "no.", "nos.", "vol.", "vols.", "op.", "pt.", "pts." before a
  figure.
- Of every Simple English page that could show one of these (18,961 with a short word, a full stop and a figure;
  1,930 with "may refer to"; 5 pages are in both), 185 texts changed and all were read:
  - 177 are better: whole where they were cut, the true opening where a later paragraph or nothing was read, or
    reading on to a second whole sentence where he had stopped after one (104 of the 177 are pages that name a work
    by "Op.", "Vol." or the like and now read on);
  - 4 run on to the length limit where Wikipedia never closes a bracket;
  - 2 are no better and no worse;
  - 2 go from a meaningless piece ("… Park (est.", "The Op.") to nothing.
- Known limits left: a month before a figure ("On Sept."), "Bros." before a figure, "AD." without dots, an unclosed
  bracket, and two sentences joined when the first ends in the word "no." and the next begins with a figure.

## A gap in the search, found after the program was put in place (13:00)

The advisor read the work and pointed out that "every Simple English page that could show one of these" is not what
the search did. It is right:

- **Dotted forms were never picked for themselves.** The search wanted a short word that does not follow a dot, so
  "A.D. 79", "B.C. 15" and "F.C. 1894" only came in when the same page also held something like "p. 12".
- **A full stop inside brackets was picked only when a figure followed it.** The "Warner Bros. Discovery" kind came
  from the random sample alone: 2 in 3,000. At that rate some 200 changed texts in the whole Simple English
  Wikipedia were never read.
- **Only the first 3,000 letters of a page's markup were searched** (2,500 for "may refer to"). A page with a long
  box of facts at the top has its opening after that.

So the counts above are true of the pages the search picked, not of all pages. The program that was put in place
passed every check that was set, and stays in place while this is measured.

**What is done about it, written before it is run.** Every Simple English article (not only the picked ones) is
looked up with the old program (`4034cd69…`, kept in the scratch folder) and with the installed one (`45dfd86c…`),
and every text that differs is read.

- The 185 texts already read must come out again, word for word.
- Every other change must be one of these kinds:
  1. better: whole where it was cut, the true opening where a later paragraph or nothing was read, or reading on to
     a second whole sentence;
  2. running on to the length limit where Wikipedia never closes a bracket (the known limit);
  3. two true sentences read as one, where the first ends in a dotted form, a decimal figure or "no." and the next
     begins with a figure (a known limit from the third trial; nothing is lost);
  4. a meaningless piece that becomes nothing.
- **What would be a fault:** a text that was whole and made sense with the old program, and with the new one is
  nothing, or has lost its sense. Each such text is counted and quoted. If there are any, the mend that causes them
  is mended again in a new copy with its own checks and long runs; the installed file is not patched by hand.
- The script also lists every text of the installed program that ends at a short form ("Sept.", "Bros.", "Vol." and
  the like), so the known limits get counts from all pages and not only from the picked ones.

### The full pass, 13:01 to 13:14

All 286,945 Simple English articles, the old program against the installed one, in four parts side by side.

- The old program gives a text for 190,426 pages, the installed one for 190,427. **332 texts differ.**
- **The 185 already read came out again, word for word.** 147 are new, and all 147 were read:
  - 117 are better: 116 read on to a second whole sentence or are whole where they were cut (most had a full stop
    inside brackets in their first sentence: "The Vulgate (lat. Vulgata) is a translation of the Christian Bible."
    now goes on "St. Jerome did most of the work."), and "New Haven, Connecticut" gives its true opening where it
    gave a line about a trial from further down the page. Some of the 116 are pages where Wikipedia never closes a
    bracket and the paragraph is short, so the whole paragraph is read ("Zuniceratops").
  - 24 end in "…" at the length limit of 320 letters. Some only because their second sentence is long. Most because
    Wikipedia opens a bracket and never closes it, so every full stop after it counts as inside brackets and he
    reads on through sentence after sentence: "Metallurgy", "Emoji", "Derry", "Bluebuck", "Treaty of Rome".
  - 1 is no better and no worse: "2023 Turkey–Syria earthquake" (a cut piece before, a shorter cut piece now).
  - 5 go to nothing. Four were cut pieces: "Sidrapong Hydroelectric Power Station (a.k.a.", "Furth im Wald (in
    Czech Brod nad Lesy, resp.", "This page has the List of caudillos of Panama A caudillo (diminutive of caput
    "head".", and "The 1939 Erzincan earthquake hit the city of Erzincan in eastern Turkey on 27 December at
    1:57:23 a.m. local time (11:57:23 p.m.". In three of them the true first sentence has words left out where the
    page uses a template (a measure, twice; the scale of the earthquake's strength), and a sentence with a gap is
    not kept. In the fourth, the list of caudillos, the sentence never ends and runs into the list. The old program
    kept the piece only because it cut in the wrong place.
    The Erzincan piece did say what happened, where and when: a close call, counted with the faults below.
  - **The fifth is a fault by the rule written above:** "Eltmann" read "Eltmann is a town of 5256 residents (in
    Haßberge, Lower Franconia, in Bavaria, Germany." That was whole and made sense. Wikipedia never closes the
    bracket, so the installed program reads on to the end of the paragraph, meets a measure left out, and keeps
    nothing.
- **Count of record: 2 texts lost** (Eltmann; and Erzincan counted the strict way), 1 without the close call, in
  190,426. No text lost its sense. No two sentences were found joined wrongly among the 332 (corrected below, at
  13:52: two texts hold three sentences).
- So the earlier lines "every page that could show one of these", "4 pages" with an unclosed bracket and "about a
  dozen" were too small: they were true of the picked pages only.

### A second build, written at 13:17 before it is made

The rule written before the full pass says a fault of this kind is mended in a new copy with its own checks and
long runs. The cause of "Eltmann", and of the texts that run on to the length limit, is one thing: a bracket that
Wikipedia never closes.

- **The mend:** a full stop inside brackets does not end the sentence **only if that bracket is closed further on
  in the paragraph.** Where it is never closed, the full stop ends the sentence as it did in the old program.
- **What must be seen:**
  1. a new check in `tests\mind_view_test.py` for an unclosed bracket, which fails on the installed program and
     passes on the new copy;
  2. the new copy against the installed program on all 286,945 articles: every change read. Each must be a page
     with a bracket that is never closed, going back to what the old program gave, or to something no worse;
     "Eltmann" must give its sentence again;
  3. the old program against the new copy on all articles, for the counts of record;
  4. the four quick checks and the three long runs on the new copy, frozen first; then put in place unchanged, its
     fingerprint compared, and the quick checks again.
- Not mended by this: a true first sentence with a measure left out of it still gives nothing ("Furth im Wald",
  "Valley Forge", the Erzincan earthquake). That is an older rule of his reading, not one of these mends.

### The second build measured, 13:17 to 13:52

- **The new check:** `tests\mind_view_test.py` now has 75 checks. Old program 71 of 75 (the four mend checks fail;
  the unclosed-bracket check passes, as the old program never had the fault). Installed first build 74 of 75 (the
  unclosed-bracket check fails). Second build 75 of 75.
- **The old program against the second build, all 286,945 articles (13:18 to 13:34): 284 texts differ.** A script
  set this beside the first build's pass:
  - all 284 are changes the first build made too, word for word. Every one had been read;
  - 48 texts the first build changed are back to what the old program gave: the pages where Wikipedia never closes a
    bracket ("Eltmann", "Metallurgy", "Emoji", "Derry", "Middle finger", "Zuniceratops", "A∴A∴", "Kinderszenen" …).
    All 48 were read, the old text beside the first build's: in every one the old text leaves a bracket open
    ("The middle finger (also called the long finger or the tall finger is the third finger …"), and what the first
    build added was the sentences after it. In 44 Wikipedia never closes the bracket; in 4 it closes it with another
    sign, which he does not count as closing (a wide "）" in "Hanasaka Jiisan" and "Kishiwada Danjiri Festival", a
    "}" in "Dumbarton" and "Tainui, New Zealand"). Of the 48, the first build ran 26 on to the length limit, read 21
    on for a sentence or more within it, and gave nothing for 1 ("Eltmann");
  - the second build changes no text the first build left alone, and gives no text a third wording.
- **The 284 by kind:**
  - 276 are better: 8 give their opening where nothing was read; 9 give their true opening where a later paragraph
    was read; 252 are whole where they were cut or read on to a second whole sentence; 7 more do the same and then
    meet the length limit of 320 letters in a long second sentence (brackets all closed);
  - 2 are no better and no worse ("Habituation", "2023 Turkey–Syria earthquake");
  - 6 go from a cut piece to nothing. In 4 the true first sentence has words left out where the page uses a
    template ("Valley Forge …", "Sidrapong …", "Furth im Wald", "1939 Erzincan earthquake"); in 2 it never ends and
    runs into a list ("Mazurkas, Op. 30", "List of caudillos of Panama"). He keeps neither kind of sentence, and
    that is an older rule.
- **Count of record for the second build: 1 text lost counted the strict way** (the Erzincan piece, a close call:
  it was cut inside a bracket but said what happened), **none without the close call.** "Eltmann" gives its
  sentence again. No text lost its sense.
- **Sentences joined (checked by script at 13:52, after reading had missed one).** A script counted the sentences in
  each of the 278 changed texts that are kept (those that end in "…" too), and listed every short form with dots that stands before a figure
  outside brackets (13 places: "V.f.L. 1900", "F.C. 1894", "A.D. 500", "N.W. 5th", "Years... 100" …).
  - **None of the mends joins two sentences.** All 13 places are inside one sentence.
  - **Two texts hold three sentences where two are meant**, through an older rule of his reading that the mends
    uncovered: a single letter or figure before a full stop does not end a sentence (made for "J. Smith"). "Bologna
    F.C. 1909 is an Italian professional football club from Bologna, Italy. It currently plays in Serie A. The club's
    home stadium is Stadio Renato Dall'Ara, which has a capacity of 38,000." and "Hips Don't Lie is a 2006 Latin pop
    hit song … It came out in her album Oral Fixation Vol. 2. The song has Latin style drums and Wyclef's rap." Both
    texts are whole and true to their pages; they are one sentence longer. The earlier lines in this file that say
    no joins were seen are corrected by this.
  - Where a bracket holds whole sentences and is closed, he reads to its close ("Mitigating factor", "Hydrazoic
    acid", "Angst"). That is the bracket mend working as written; those texts are longer and whole.
- The old program gives a text for 190,426 pages, the second build for 190,428.
- **Known limits: one kind counted, on all pages.** The script noted every text that stops where the page goes on
  with a figure (288). Read by the word before the stop: 8 are cut at a short form ("Super Mario Bros." before "2"
  or "3", 5 texts; "On Sept."; "on Oct."; "around AD."), 1 is a piece of a footnote ("Sachin (princely state)"), and
  the rest are true sentence ends ("… east of Moose Jaw. 16,750 people live there."). A short form before a word
  ("Warner Bros. Discovery" outside brackets) is also cut and was not counted.

## The second build is frozen (13:35)

- `eyes.py` of the second build: `c15f6faf883049b252b3ee2e3df0ae385936c96b816b2d846836ac8ed6190730`. It differs from
  the installed first build in one place, the bracket rule in `_first` (8 lines for 2), and from the old program in
  three: `HATNOTE`, the new line `NUMBERED`, and `_first`.
- `viewer.html` is the program's own (`575710d9…`).
- `tests\mind_view_test.py` with 75 checks: `3222d659be00acd380ac540963503bb483a310afedbb46b076dd2dfe8ffa22fb`.
- From here the second build is not edited. Four quick checks, three long runs; if all pass it is put in place
  unchanged and its fingerprint compared.

## What the second build's runs showed

All on the frozen second build (`c15f6faf…`), no other python running, each with its own scratch memory, deleted
after.

- **The four quick checks, 13:35:** `guard_test.py` 10 of 10; `tell_test.py` all pass; `mind_test.py` 69 of 69 (the
  wording sent to the language model is unchanged, byte for byte); `mind_view_test.py` 75 of 75.
- **`library_drive.py`, 13:35 to 13:38:** 27 of 27. The pages on cars and on vehicles read as before. No outgoing
  connection was tried.
- **`mind_people.py`, 13:38 to 13:40:** 8 of 8. Read as text only: his thought "Omar is my guide's brother. He skis
  every winter." and his question "Does Omar have a favorite ski spot?" say what he was told and nothing else; no
  description of a person was passed on; the name was not looked up. No outgoing connection was tried.
- **`mind_drive.py`, 13:41 to 13:47:** 39 of 39. He looked, thought, read about cars and wrote his reflection as
  before. Looks per second with all three models loaded, over 166 seconds: lowest 2, middle 6, highest 9; 1 of the
  166 seconds had under 4 looks (the line is fewer than 1 in 10); graphics memory peaked at 3,951 MiB (the line is
  5,000). The first build's run had lowest 4, none of 165 seconds under 4, and 3,905 MiB; the run was not repeated
  for a better figure. No outgoing connection was tried.

## The second build put in place (13:52)

- No python running. `eyes.py` before: `45dfd86c…` (the first build, kept in the scratch folder). The frozen second
  build was copied over it. `eyes.py` after:
  `c15f6faf883049b252b3ee2e3df0ae385936c96b816b2d846836ac8ed6190730`, byte for byte the frozen copy. `viewer.html`
  is untouched (`575710d9…`).
- Against the last commit, `eyes.py` differs in three places: `HATNOTE`, the new line `NUMBERED`, and `_first`
  (15 lines added, 3 removed).
- The four quick checks on the program in place, 13:52 to 13:53: 10 of 10; all pass; 69 of 69; 75 of 75.
- His memory files still carry their times of 8 December 15:29: nothing was read into his memory while either build
  was in place. Every scratch memory is deleted. Nothing is committed.
- The first build was in place from 12:53 to 13:52. At each check in that hour no python was running, and his
  memory files kept their times of 8 December.

## In short

- **In the program now** (`c15f6faf…`): a short form with dots before a figure does not end a sentence ("A.D. 79");
  nor does a full stop inside brackets that are closed further on; "may also refer to" marks a note only in a
  paragraph's first sentence; and "no.", "nos.", "vol.", "vols.", "op.", "pt.", "pts." before a figure do not end a
  sentence. Three faults were named when the work was agreed. The bracket rule and the relatives of "no." were added
  on the way, each measured first.
- **Checked on every one of the 286,945 Simple English articles**, the old program against the one in place:
  the old gives a text for 190,426 pages, the new for 190,428, and **284 texts differ. All were read.**
  - 276 are better: 8 give their opening where nothing was read; 9 give their true opening where a later paragraph
    was read; 259 are whole where they were cut, or read on to a second whole sentence where he stopped after one
    (7 of these then meet the length limit in a long second sentence);
  - 2 are no better and no worse ("Habituation", "2023 Turkey–Syria earthquake");
  - 6 go from a cut piece to nothing: in 4 the true first sentence has words left out where the page uses a
    template, in 2 it never ends and runs into a list. One of the six pieces did say something ("The 1939 Erzincan earthquake hit the city of Erzincan in eastern Turkey on 27
    December at 1:57:23 a.m. local time (11:57:23 p.m."): **1 text lost counted the strict way, none without that
    close call.**
- **Two builds were needed.** The first (`45dfd86c…`, in place 12:53 to 13:52) had passed every check on the pages
  picked for it. The pass over every article then showed that where Wikipedia never closes a bracket it read on to
  the length limit (26 texts) and lost one whole text ("Eltmann"). The second build counts a full stop as inside
  brackets only if the bracket is closed further on; those 48 texts are back as they were.
- **Known limits left:** a month before a figure ("On Sept."), "Bros." before a figure or a word, and "AD." without
  dots still end a text too soon (8 texts stop at one of these before a figure); a first sentence with words left
  out where the page uses a template, or one that runs into a list, gives nothing; a single letter or figure before a full stop does not end a sentence, so two texts
  now hold three sentences; and a first sentence that ends in the word "no." before a sentence that begins with a
  figure would be joined to it (none was seen).
