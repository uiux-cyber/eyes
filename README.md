# Eyes

He looks through the laptop camera and tags what is **new** and what he has **seen before**.
When a thing stays or comes back, he asks what it is. A guide model on this laptop answers when it is sure,
and you correct it or answer the rest.
Once a thing has a name from you, he asks you about it and keeps your answers.
From what you tell him about a name he writes one short thought of his own.
With the days he learns what is usually in view, and says so when something is missing, has moved, or is there at an odd time.
He looks each name you give him up in a copy of Wikipedia kept on this laptop, and a tab called "His mind" shows
what goes on in him step by step.
Everything runs on this laptop and nothing is sent anywhere, with one exception, which is off until you switch it on:
his reflections. They are written online, and for them text goes to ollama.com (see "His reflections").

## Start

Double-click `start.bat`. It opens his eyes and shows what he sees at http://127.0.0.1:8765.
Press Ctrl+C in the black window to close his eyes and switch the camera off. Closing the window
also works, but he can lose the last 5 seconds of what he saw and the last minute of what his network learned (see
"What he expects"), and the diary gets no "closed his eyes" line. If his eyes are already open in another window, a
second start is refused and says so.

If another program (a backup, a virus scanner, an editor) has one of his memory files open just when he wants to write
it, he keeps looking, holds everything in mind and tries again every 5 seconds. When that goes on, the black window
says which file it is, and says so again once everything is written down. When he closes his eyes he keeps trying for
10 seconds; if the file is still shut, the black window says that not everything could be written down.

The guide model and his inner voice load in the background after his eyes open. Two chips at the top of the page say
"Guide model loading…" and "Inner voice loading…", and then "ready". The first start is the slowest, up to about a minute.

## What you see

- **Orange outline, "new"**: something he has not seen. He looks at it for 1.5 seconds (the ring fills), then keeps it.
- **Faint green outline, no tag**: something he has kept but that has not stayed long enough to ask about.
- **Green outline, "#7"**: something that stayed or came back, and has no name yet.
- **Green outline, outlined name**: only the guide model has said what this is.
- **Green outline, solid name**: a person has said what this is.
- **Side panel, tab "What he knows"**: what he can name, then "He wants to know" (his questions about the names you gave, then the things that have no name), then a closed list of the other things he has seen. A card lights up when its thing is in view.
- **Side panel, tab "His mind"**: what is going on in him right now and what led to it (see "His mind"). A dot on the tab means something new happened there while you were on the other tab.
- **"Reflections online"**: a chip at the top, there only while his reflections are switched on (see "His reflections"). Click it to see what goes out, or to switch them off.
- **Diary**: when he first saw each thing, when he saw it again, what the guide model named, what he was told, what he asked, whether you answered or skipped, what he thought, what he read, and what he noticed had changed.
- **Forget everything**: moves his memory into `memory\forgotten\<date>` and starts again from nothing.

## The guide model

He does not ask about everything. A thing earns the question "what is this?" when it has been in view
steadily for 6 seconds in all, or when he sees it again after it has been away.

The guide model (Florence-2-large) is shown the whole view and asked about that thing's place in it.

- **When it is at least 80% sure**, its answer becomes the thing's name. The name is drawn outlined and its card carries a "guide" mark, so you can tell its word from a person's.
- **When it is not sure**, its guess is kept as a guess. The thing goes under "He wants to know", and its card shows the guess.
- **Things it gives the same name become one**, the same as when you do it. Several parts of one cat end up under "cat".
- **It never changes a name a thing already has**, whether you gave it or it did.
- He asks it about one thing at most twice, a minute apart.

To run without it, open a terminal in this folder and start him with
`.venv\Scripts\python.exe eyes.py --open --no-guide`. Then every thing that lasts is a question for you.

## Being his guide

Click anything green in his view, or any card in the side panel.

- **Agree with the guide model.** Open a thing it named and press "Tell him". The name becomes a person's word and the "guide" mark goes.
- **Correct it.** Type the right name instead. If the name covers several parts, pick the part first: only that part moves.
- **Answer what it could not.** Open a card under "He wants to know". "Use “…”" takes the guide model's guess if it was right.
- **Give two things the same name** and he treats them as one, with one outline and one page. This is how you join the parts he sees separately, such as a face and a body.
- **Tell him more.** Anything you add is kept with your name and the time.

Each name gets a page in `memory\pages`, with its sections kept apart: what he was told (and by whom, with his
question when it was an answer), what the guide model said, what he has seen, what he wants to know, and what he thinks
(see "His thoughts").
The pages are plain text files, so a notes app such as Obsidian can open the `memory` folder and show them with their pictures.
The program rewrites these files, so change them from the viewer page, not by hand.

## His questions

He asks about a name only once a person has given it or agreed with it. Names that only the guide model has given get no questions.

- **With nothing but a name**, his first question is `What should I know about "car"?`. If his library has no page for the name, it is `My library has nothing about "zorblat". What is it?` instead. Both lines are fixed, not written by a model. He asks it once he has looked the name up (see "His library").
- **Once you have told him something**, a language model on this laptop (MiniCPM5-2B) reads that name's page and writes the next question.
- **To answer**, click the question under "He wants to know", type, and press "Answer". Your answer is kept on the name's page with his question, your name and the time, and he uses it for his next question.
- **"Skip this question"** drops it for good. He does not ask it again.
- **He does not nag.** He asks at most 4 questions about one name, ever, skipped ones included. At most 3 questions wait at a time, he leaves 45 seconds between two questions, and he asks only about things that are in view.
- **When something has changed** he can ask about that as well, also about a thing that is no longer in view. Those questions do not count towards the 4 (see "What he expects").
- **He can go quiet about a name.** If you skip his first question and have told him nothing else, or if three tries give him no question that differs enough from the earlier ones, he asks nothing more about it until you tell him something new.

Those numbers are settings near the top of `eyes.py`: `MIND_PER_NAME`, `MIND_OPEN_AT_ONCE` and `MIND_REST_SECONDS`.

What a person looks like is kept from the language model. When the guide model's guess for a thing is "person", or its
description of the thing uses a word such as "man", "woman" or "she", that description is not passed on. What you type yourself always is.

To run without his inner voice, start him with `.venv\Scripts\python.exe eyes.py --open --no-mind`. He then asks nothing
after "what is this?" and writes no thoughts. There is no switch for his thoughts alone: `--no-mind` stops his
questions too. A thought he has already written stays in the name's box and on its page.

## His thoughts

Once a person has told him something about a name, he writes one short thought about it. The same language model
writes it, in a request of its own.

- **Where you see it.** Click the name: its box shows "What he thinks" and when it was written. The diary gets a line "He thought about …", and the name's page keeps the thought under "What he thinks".
- **What it rests on.** The name and what people typed about it: your notes and your answers to his questions, the last 6 of them. Nothing he saw and nothing the guide model said reaches it.
- **When it is rewritten.** Each time you tell him something new about the name or answer one of his questions. Until the new thought is written the old one stays, marked "before the last thing he was told". A new name for the thing drops the thought.
- **No limits to wait for.** The thing need not be in view, and a name he may ask nothing more about still gets its thought. He leaves 5 seconds between two thoughts.
- **It is your words said back.** He restates what he was told in his own voice. From "its 10 minutes fast, nobody fixed it" he wrote "The clock is 10 minutes fast. Nobody fixed it.", and from "she does our social media" and "sits next to me" he wrote "Hira does my guide and others' social media. She sits next to my guide." He adds nothing and concludes nothing, so this is not yet understanding.

The setting for the 6 is `MIND_THOUGHT_ENTRIES` near the top of `eyes.py`, and the 5 seconds is `MIND_THOUGHT_REST`.

**How this was measured.** His thoughts were switched on only after passing a bar set before the run: 11 of 12 thoughts right on pages the model had not seen.

- **First wording, which asked for a thought and a question together:** 8 of 12 right. The wrong ones mixed up who is who: "Bilal is my guide's name" about a person called Bilal, a bottle that "is mine", "my desk" for the guide's desk. His questions still use this wording, and the thought it writes is thrown away.
- **A larger model, Qwen 3.5 4B, with that same wording:** at best 8 of 12. It took the guide's "we" and "our" as its own ("Bilal is our developer"), and it made things up from the list of what else was in view. Its file is kept apart in `models\qwen-trial` and the program does not use it.
- **A request for the thought alone, on the first model:** 12 of 12 right on 12 new pages written before the run. In 30 further tries on each of four of those pages, at a looser setting than the program uses, none of the 120 was wrong.

What made the difference was a change to the program more than to the wording. Before the language model sees what you
typed, the program itself swaps your "I", "my", "we" and "our" for "my guide", "my guide's" and "my guide and others".
The model then only turns the notes into plain sentences. The thought request also no longer shows it what he saw or what
the guide model said, so it has less to make things up from.

**On real notes it did worse.** Those 12 pages were written for the test, in whole sentences. After the bar was passed, he was
run once on a copy of his real memory, which held two names with notes typed during the first camera session: short
fragments, and one reply that was not an answer. By the same grading rules as the test, both thoughts were wrong:

- From "person wearing shirt" and the reply "I cannot clearly see the image. I cannot answer that" he wrote "The person wearing shirt is my guide. My guide cannot clearly see the image and cannot answer that." Nobody said the person is the guide.
- From "office, room with chair and person sitting working" and "yes beige puffer jacket" he wrote "The chair is for office, room with chair and person sitting working. My guide mentioned a beige puffer jacket." Nobody said what the chair is for.

So the bar says how he does with full sentences about a thing. It does not say how he does with fragments, and two thoughts are too few to count.

The thoughts were graded by Claude, who also wrote the wording, against rules written down before each run. Nobody else has checked the grades.
The pages, the rules and the results are in `tests\mind_trial.py`.

## His mind

The tab "His mind" in the side panel shows what happens inside him, in the order it happens. Nothing there is
written for show: each line is put down by the program at the moment it does the thing.

- **The box at the top** says what he is doing now: "Writing a thought about “car”…" with the seconds so far, or why he is quiet (his questions wait for you, or he rests between two questions).
- **"What he does not know yet"** lists the names he waits for your answer about, the names he has nothing but a name for, the names his library has too many meanings for, how many names only the guide model has given, and how many things he keeps seeing have no name. The program counts these from his memory. No language model writes them.
- **The lines below** are his steps:
  - "He was handed his notes about “car” to write a thought." Open "What he was handed" to see the exact notes the language model got.
  - "The language model wrote", with its words as they came, marked "usable" or "dropped" and why (not in the form asked for, cut off, mixed up who is who, or all but a question he asked before).
  - "He keeps a thought about “car”" or "He asks you about “car”", in green: this is what stays. For a question, only the QUESTION line is kept; the THOUGHT line the model writes above it is scratch work.
  - "He read about “car” in his library", with the text and the page it came from, and the words he met there and looked up.
  - In orange, what came to nothing: no usable question, a thought dropped because you told him more in the meantime, nothing in his library, too many meanings, a name he takes for someone's own.
- **It is not saved.** The tab holds the last 200 lines since he was started. What matters from it is kept elsewhere: thoughts, questions and what he read are on the name's page and in the diary. "Forget everything" empties the tab too.

## His reflections

A reflection is one line about a name that joins what you told him with what he read about it. The language model on
this laptop did not pass the test for it, so Kimi K3.1 Pro writes it, a large model that Ollama runs on its own
computers. That is why reflections are **off until you switch them on**. While they are off, nothing is sent anywhere.

**What you get.** Three short sentences under a name, headed "What he reflects": what you told him, what he read, and one
guess that starts with "I think", or that what he read is not about this one. From the tests, for a refrigerator with a
freezer part that does not close: *"I think this one may not keep food cold properly because its freezer part does not
close properly."*

**To switch them on:** open the tab "His mind" and click "See what would go out". The window lists every name that would
go, in order, with its exact text. Tick "Keep on this laptop" for a name that should stay here. Then click "Switch on".
The same window switches them off again. "Forget everything" switches them off too.

**What goes out, only while they are on.** Text, to ollama.com: the name, the last two things people told him about it
(an answer goes together with his question), the first lines of the page he read, and the instructions with five made-up
examples, which are the same every time. Never a picture, and never who told him. Ollama says that it does not keep what
is sent and does not train on it. That is its word; it cannot be checked from here.

- **Names of people go out if you typed them.** What you type about a thing goes with every name in it. The mark "Keep on this laptop" is the only guard. While reflections are on, you also find it under the boxes where you tell him something or answer him.
- He waits a minute after the last thing he was told about a name. Then the names go one at a time, at least a minute apart and at most 30 a day. In the tests no line cost more than one cent of your Ollama credit.
- Before each one he looks whether Ollama still has the very model that was tested. If not, he sends nothing and says so. When something else goes wrong, the tab says what it is and when he tries again.
- The window keeps a list of everything that went out, word for word (`memory\sent.jsonl`).

**A line can be wrong.** Kimi missed the last stage of its test by two answers, and a look at six lines through the finished
program missed its mark by one line (see "Written by Kimi" below). Every line is marked "Written online by Kimi K3.1 Pro",
and "Remove this line" takes it away. Nothing else in him reads these lines: no question, no thought, no answer.

To start him so that he never reflects online, whatever the switch says: `.venv\Scripts\python.exe eyes.py --open
--no-reflect`. Your Ollama key is in Windows' password store and in no file of this folder. `.venv\Scripts\python.exe
ollama_key.py` opens the small window for it, and `ollama_key.py remove` takes it out.

## What he expects

With the days he learns what is usually in view, and is surprised when something is different. For this he has a small
network of his own (`experience.py`). It is not a language model, and nothing from outside is in it: it starts empty and
grows a cell for each thing that lasts. Links between the cells, and from the time of day, say how strongly he expects
each thing when he sees the others.

- **What he notices.** A thing he expected is not there, a thing is not in its usual place, or a thing is there at a time when it never is. The diary gets a line, such as `He noticed: "chair" is not in its usual place`. About a thing a person has named he also asks: `"chair" is not in its usual place. Why was it moved?` These lines are fixed, not written by a model. When almost everything is different, as when the camera is turned, he says that in one line and asks nothing.
- **He does not nag.** He notices at most 3 things a day. His questions about them wait their turn with the others. If you skip two of them in a row about the same thing, he only writes it down from then on.
- **It takes days.** He expects nothing of a thing he has not seen on 3 different days, and it takes him about 6 days to know that a thing is always there. So in the first days you see nothing of it.
- **When he learns.** A little every minute, and the rest when he closes his eyes or a new day begins. Then he goes through moments from all the days he keeps, so that a new day does not wipe out the older ones.
- **People get no cell.** Neither does what is part of a person or worn by one, nor a thing for which the guide model has no word. Otherwise he would keep a record of who is in the room and when. A rare word for a person can slip through.
- **Where it is kept.** In `memory\network.npz`: which things were in view at which minute (at most 60 minutes of a day, for the last 60 days he had his eyes open), and the links. He writes it every minute. If another program has the file open when he starts, he leaves it as it is and tries again every minute. If it is damaged, it is put aside as `network.damaged.npz` and he starts afresh.

To run without it, start him with `.venv\Scripts\python.exe eyes.py --open --no-network`.

**How this was measured.** In 20 made-up rooms that nobody had looked at before, run once on 22 December 2026, with eight
pass marks written down first. He met all eight; a first version had met 5. He noticed 170 of 196 planted changes within
15 minutes and was wrongly surprised once in 43 hours of looking. A simple way that only counts how often each thing is
there noticed 108 and was wrong once in 41 hours. What this does not show:

- **A real day.** The rooms were made up. He has not yet lived through a day in front of the camera with it.
- **Harsher rooms,** in which he recognises things less steadily. There he noticed 78 in 100 and was wrong once in 22 hours, which misses two of the marks.
- **Short days.** With his eyes open for 45 to 90 minutes a day, in practice rooms, he noticed 66 in 100 changes, and only 24 in 100 of the things that were there at an odd time.
- **A lamp that stays off.** When a thing with hours of its own does not come at all on a day, he does not remark on it. That is the price of few false surprises.

The whole record is in `tests\growing-network\version-two\network_trial_2.md`.

## His library

His library is Wikipedia as plain text files on this laptop. He opens no connection to read it.

- **What is there.** The Simple English Wikipedia (403,159 pages, 0.4 GB) is what he reads. The whole English Wikipedia (27 GB, which Windows counts as about 25 GB) is downloaded too but switched off: see "The reading trials" below.
- **When he reads.** When a person gives a thing a name, or agrees with the guide model's name. He reads nothing about names that only the guide model has given. Names given before he had a library are read the next time he is started: on a copy of his memory as it stood on 8 December he read the page "Chair" for "chair" and the page "Human" for "person".
- **What he reads.** The page for that name, and from it the first two whole sentences of the first paragraph, at most 320 letters. Then he follows up to 2 of the words that those sentences link to, and reads their first sentences as well. He leaves 6 seconds between two lookups.
- **How he finds the page.** "a mug", "the window", "my phone" and "Hira's mug" are looked up as "mug", "window", "phone" and "mug". "mugs" is found under "mug". He follows Wikipedia's own pointers ("fridge" leads to "Refrigerator", "sofa" to "Couch").
- **When he reads nothing.**
  - The word has many meanings in Wikipedia ("table", "cup", "fan", "keyboard", "printer", "monitor"). He cannot choose, so he reads none. The mind tab lists these names.
  - The page is about a person.
  - There is no page. His first question then says so.
  - The first paragraph has no whole sentence to take.
- **Whose name it is.** A name for a person or an animal ("Omar", "Mimi") is not a word to look up: any page under it would be about someone or something else. He cannot know this himself, so he goes by the guide model's look at the thing. If it sees a person there ("person", "human face" and the like), or an animal ("cat", "dog" and the like), he takes the name for the thing's own name and reads nothing. The exception is when the name is the guide model's own word for the thing ("cat" for a cat), or another animal word ("kitten"). So that the guide model gets its look in first, a new name waits for it, 90 seconds at the most.
- **"This is not about it".** When the guide model saw neither, he reads whatever page carries the name: a cat called Tiger gets the page about tigers. Click the name: under "What he read about the word" there is a button "This is not about it". He then lets the page go, with the words he met there, says so in the mind tab and the diary, and does not look that name up again.
- **Where you see it.** In the mind tab, in the name's box under "What he read about the word", on the name's page in `memory\pages`, and in the diary.
- **What it does not touch.** What he reads is about the word, not about the thing in front of him, and it is kept apart from what he was told. No thought rests on it, and the language model is never shown it. This is checked in every full test run.

To give him the library on another computer, or again after deleting it: double-click `library\fetch_wikipedia.bat`
(the only part of this project that downloads; it asks before each of the two Wikipedias and skips files that are
already there and whole), then run
`.venv\Scripts\python.exe library\build_library.py`, which writes the list of titles he looks names up in.
To run without the library, start him with `--no-library`. The settings are near the top of `eyes.py`:
`LIBRARY_WIKIS`, `LIBRARY_WAIT`, `LIBRARY_REST`, `LIBRARY_LETTERS`, `LIBRARY_LINKS` and `LIBRARY_MET`.

**The reading trials.** How well he picks the first sentences was tried three times on 8 December 2026, each time on
names he had not read before, with the lines written down before the run: no broken text at all, and at most 1 kept
text in 10 about something other than the thing named. All three failed the first line.

- **First trial, 30 desk things, both Wikipedias:** text kept for 28. Broken: 4 (a note in place of the first sentence, twice; a sentence trailing off into a list; a sentence that lost its subject). Wrong: none.
- **Second trial, 40 things, both Wikipedias, after mending those:** text kept for 36. Broken: 4 names on 3 pages (words missing where the page uses a template, twice, one of them from the English Wikipedia; and a misprint that is in Wikipedia's own page for "mug", counted all the same). Wrong: 1 ("blinds" gave the page on blindness). Because broken text came from the English Wikipedia, it stays switched off, as written down before that run.
- **Third trial, 40 things, Simple English only, after mending the missing words:** text kept for 36. Broken: 1 ("candle": "a stick or circular shape Imade of wax", a misprint in Wikipedia's own page). Wrong: none. One was poor without being wrong: the page on kettles puts what a kettle is in a list, which he does not read, so he kept its next paragraph. Nothing in his reading was changed after this trial.
- **Names of people and animals, when the guide model saw neither:** of 30 such names he kept a page for 13: a cave for "Hira", a town for "Fatima", a letter of the Arabic alphabet for "Hamza", films for "Coco" and "Rocky", and the plain word for "Tiger", "Ginger", "Shadow", "Whiskers", "Oreo" and "Kitty". The other 17 gave nothing. With the guide model seeing a person or an animal there, none of the 30 is looked up (checked by the program's tests).

So about 1 in 36 of what he reads has a blemish that comes from Wikipedia itself, and a name for someone can pick up a
page about something else unless the guide model saw who it was. The texts were read and judged by Claude, who also
wrote the program. Nobody else has checked them. The lists, the rules and every result are in `tests\library_pilot.py`.

To switch the English Wikipedia on later: run `.venv\Scripts\python.exe library\build_library.py` again, which then
lists its titles too (the list grows from 33 MB to about 1.8 GB), and set `LIBRARY_WIKIS = ("simple", "en")` in
`eyes.py`. It has not passed a reading trial, so try it first with `tests\library_pilot.py`, on names he has not read
before.

**The mini English Wikipedia: tried four times (10 and 11 December 2026), failed each time, switched off.** Kiwix's "mini" English Wikipedia
(`library\wikipedia\wikipedia_en_all_mini_2026-09.zim`, 14.4 GB) holds the opening of every English page, already turned
into finished text by Wikipedia itself. The template gaps that switched the English Wikipedia off are not in it. The
file is whole: it has the exact size listed, and the checksum stored inside it passed. A reader for it was built in a
scratch copy of `eyes.py` and tried once on 60 names it had never read, with the rules written down first. All of it
is in `tests\mini_wikipedia_trial.md`.
- **Things (40 names): read well, but the line on broken text failed on Wikipedia's own misprints.** Text was kept
  for 35. None was wrong, and the reader broke none. Two blemishes are in Wikipedia's own pages: "the maillard
  reaction" in lower case, and an odd dash on the page on tape measures. The rule written before the trial counts
  those as failures too. The 61 pages reached by following linked words were all clean. Each lookup took 20 ms at
  most.
- **People (20 names): failed.** 19 were held back as people, but "Erwin Rohde", one of Nietzsche's friends, was read
  as if it were a word: "Erwin Rohde was one of the great German classical scholars of the 19th century." The fault
  is in the new reader: the bracket with his years also held a pronunciation, and was dropped before the years were
  looked for. On 300 random pages about people, it held back 284 and let 8 through: about 1 in 37 of the pages it found.
- The frozen reader of that first trial is kept in `tests\mini-dev\`. It is not the program, and nothing starts it.

**The second trial (11 December 2026): failed on one sentence cut short; everything else passed.**
- **The rules.** Asked whether Wikipedia's own misprints should fail a trial, you left it to the advisor and me. The
  rules chosen:
  - text the reader breaks fails the trial at zero;
  - Wikipedia's own blemishes are each quoted and allowed up to 1 text in 18, twice the rate he already reads;
  - people are judged on a fresh random sample of 300 (at most 1 in 100 may get through), with 20 lesser-known
    people beside it, who must all be held back.

  All of it is in `tests\mini_wikipedia_trial2.md`. The mended reader is kept in `tests\mini-dev2\`.
- **The person check now holds.** None of 20 people from Nietzsche's circle got through, and 2 of 300 random people
  did.
- **Things: 37 of 40 kept.** One was wrong: "sponge" gave the sea animal. There was one blemish of Wikipedia's own
  among 97 texts.
- **What failed is older than the mini file:** the program's own sentence cutter. "Watering can" came out as "It has
  been in use since at least A.D.", because the full stop in "A.D." was taken for the end of the sentence (Wikipedia
  goes on: "79 and has since seen many improvements"). A second old fault took the opening of the page on
  ingredients for a "see also" note, because it says "may also refer to". Both parts were in your `eyes.py` as well,
  so the Simple English Wikipedia he reads could show them too. Both were mended in the program on 14 December 2026
  (see "The reading fixes" below).
- **So nothing changed in what he reads:** the Simple English Wikipedia only. Your `eyes.py` was left untouched.

**The third trial (11 December 2026): failed on people in a random sample, and on one text that lost its sense.** Same rules, new names.
All of it is in `tests\mini_wikipedia_trial3.md`; the reader tried is kept in `tests\mini-dev3\`.
- **Before it, a check by machine.** `tests\mini_text_check.py` looked at about 820 texts already spent on earlier
  checks. It asks of each whether it is the page's opening, whether it stops at a true sentence end, and whether stray
  marks are left in it. Besides the two faults above, it found four more kinds, all mended in the trial copy:
  - a full stop inside brackets ending the text ("(Pub. L. 87–30, 75 Stat." …);
  - a pronunciation written out in square brackets;
  - a formula dropped without a trace ("symbolically expressed as where …");
  - openings that begin with a name in quotation marks, as songs and episodes do, which were skipped for a later
    paragraph.
- **Things: 37 of 40 kept, none wrong, none broken.** But one followed text lost its sense: "Thermal energy" says
  only that the term "is often used ambiguously", because the reader stopped before the list that says what it
  means. Counted the strict way, that fails the rule on the reader's own faults. Five blemishes are Wikipedia's own,
  exactly the most the rule allows.
- **People of Nietzsche's world: 0 of 20 got through.**
- **Failed: 5 of 298 random people got through, where at most 2 may.** A filmmaker, a ballerina, a football player,
  an outlaw whose years are written with a long dash, and a page about two activists' murders. The person check works
  from a list of trades, and no list is long enough: over the last two random samples it let through 7 of 598.
- **A next try would add a list of people's page titles.** It would be taken once from the categories of the large
  English Wikipedia file on the disk, the way the Simple English reader decides today. The list would sit on top of
  today's check, not replace it. The categories miss some people (an archbishop, a ruler, a politician, a knight and
  a nun among the pages checked) whom today's check does catch. That needs your go-ahead.

**The fourth trial (11 December 2026): failed on people of legend in a random sample, and on Wikipedia's own
grammar.** Same rules, new names, and one change: a page also counts as about a person if a careful read says so. All
of it is in `tests\mini_wikipedia_trial4.md`; the reader tried is kept in `tests\mini-dev4\`.
- **What was added.** A list of the titles of 2.1 million pages about people, taken once from the categories of the
  large English Wikipedia file (`library\build_people.py`, 17 minutes). The reader holds back every page on it, on top
  of today's check, and does not open the mini file at all if the list is missing. Also new: a text that stops before
  a list without saying what the thing is gives nothing, and brackets that only spell out how a word sounds or point
  at a picture are dropped.
- **Things: 38 of 40 kept, none wrong, no fault of the reader's.** But 10 of 107 texts carry Wikipedia's own grammar
  slips (7 of them clear, such as "worn in or over the ears … and provide hearing protection"), where the rule allows
  5. The reader cannot mend those. A second reader, counting blind, found the same 10, and 13 in the third trial's
  texts when read as strictly: this rule measures Wikipedia's writing more than the reader.
- **People of Nietzsche's world: 0 of 20 got through.**
- **Random sample: no page the categories call a person got through (0 of 300).** But a careful read of the 274
  other pages kept found a real medieval prior, two figures of legend (Borghild, wife of Sigmund; Laomedon, king of
  Troy) and two of Freyr's servants from the Norse myths. Their pages have no birth or death categories. Counted the
  strict way that is 3.7 in 100, where at most 1 may get through; the one real man alone would have passed.
- **Found on the way, and in your `eyes.py` at the time:** the sentence cutter took "no." in "It is no. 406" for
  the end of a sentence, so the Simple English Wikipedia he reads could show it too. Mended in the program on
  14 December 2026 (see "The reading fixes" below).
- **New files, kept out of git:** the list (52 MB) and the scan it was made from (725 MB, needed only to make the
  list again), in `library\wikipedia\`.

**The reading fixes, brought into the program (14 December 2026).** The mini English Wikipedia stays switched off.
But its four trials found faults in parts of the reader that the Simple English Wikipedia goes through too. Asked
"Bring the reading fixes into his real program next?", you said "Yes, bring them in". Four things are mended in
`eyes.py`, and nothing made for the mini file came along:

- **A short form with dots before a figure no longer ends a sentence.** "… in use since at least A.D. 79 and has
  since seen many improvements."
- **A full stop inside brackets no longer ends the text, where the bracket is closed further on.** "Warner Bros.
  Discovery Latin America (doing business as Warner Bros. Discovery Americas) is a company …" Where Wikipedia opens
  a bracket and never closes it, a full stop ends the sentence as it always did. This mend was not one of the three
  faults named to you when you said yes; it came from the same trials and was brought in with them.
- **"may also refer to" makes an opening a "see also" note only in its first sentence.** "Missile" used to begin
  "For example, cruise missiles have carried …", a later paragraph. It now begins "In military terminology, a
  missile is a guided air weapon …".
- **"no.", "Vol.", "Op." and "Pt." before a figure no longer end a sentence.** "It is no. 406 in the collection",
  "her album Oral Fixation Vol. 2". You were told of "no." only; a search of the pages showed its relatives cutting more
  texts than "no." itself, so the same rule covers them. It also means pages on pieces of music ("Symphony No. 9 in
  D minor, Op. 125, is a symphony …") now go on to a second sentence, where he used to stop after the first.

How it was checked:

- **Every Simple English article was read both ways.** All 286,945, with the program as it was and with the
  program as it is now. The old one gives a text for 190,426 pages, the new one for 190,428.
- **284 texts differ, and all 284 were read.**
  - 276 are better: 8 give their opening where nothing was read, 9 give their true opening where a later paragraph
    was read, and 259 are whole where they were cut or go on to a second whole sentence.
  - 2 are no better and no worse.
  - 6 go from a cut piece to nothing ("… Park (est.", "The Op.", "Furth im Wald (in Czech Brod nad Lesy, resp.").
    In 4 of them the true first sentence has words left out where the page uses a template, and in 2 it never ends
    and runs into a list; he keeps neither kind of sentence, by older rules. One of the six pieces did say
    something: "The 1939 Erzincan earthquake hit the city of Erzincan in eastern Turkey on 27
    December at 1:57:23 a.m. local time (11:57:23 p.m.". So 1 text is lost counted the strict way, none without
    that close call.
- **It took two builds, and the first was in your program for an hour.** The first build was checked on the pages
  picked as likely to show a change (185 texts changed, all read), passed every test and was put in place at 12:53.
  A pass over every article, run afterwards, showed what the picked pages had missed: where Wikipedia opens a
  bracket and never closes it, the first build read on past its two sentences: to the length limit in 26 texts
  ("Metallurgy" and "Emoji" among them), by a sentence or more in 21, and in 1 it lost a whole text ("Eltmann").
  The bracket mend was tightened in a second copy, which went through the same checks and long runs and was put in
  place at 13:52. All 48 texts read as they did before. No copy of the program was running at any check in that
  hour, and his memory files still carry their date of 8 December, so nothing was read into his memory.
- **No mend joins two sentences.** Two texts are one sentence longer than meant ("Bologna F.C. 1909", "Hips Don't
  Lie"), through an older rule that the mends uncovered: a single letter or figure before a full stop does not end
  a sentence ("Serie A.", "Vol. 2."). Both texts are whole and true to their pages.
- **Nothing he already knows changes.** His memory holds 14 names and nothing he has read. Those names, and the
  words their pages lead on to (130 look-ups), read the same as before. This was done on a copy of his memory.
- **The usual road into the program, twice:** each build was made in a copy; the copy passed the four quick checks
  and the three long runs; it was then put in place unchanged (its fingerprint was compared) and the quick checks
  were run again. See "For testing". The full record, with every count and both builds, is
  `tests\reader_fixes_2026-12-14.md`. The texts were read and judged by Claude, who also wrote the mends. Nobody
  else has checked them.

## His books and letters: the book finder

Built and tested on 10 December 2026. **His program does not use it yet**: nothing hands him a passage.

- **What it does.** Given a question, it finds the passages of his own books and letters that come closest to it, and
  says where each comes from: the work (for example "Twilight of the Idols", or "Notes on the Eternal Recurrence (not
  published by him)"), or the letter's addressee and date.
- **What it searches.** The clean copies only: one copy of each of his English books (15 files) and the 166 letters
  from `books\clean\letters\`, cut into 7,694 passages (median 140 words; 9 in 10 between 85 and 247).
  The search model reads only the first 380 words or so of a passage, which leaves the ends of 10 long ones unsearched. Volumes that hold several works are cut
  into their works first, so no passage runs from one work into the next.
- **What it leaves out unless asked.** The Will to Power, which others put together after his death, and the 19
  letters that come only through his sister's edition (see `books\LIST.md`). Both are in the index, marked.
- **How it works.** A small search model, multilingual-e5-small (`models\multilingual-e5-small`, 470 MB, downloaded
  from Hugging Face on 10 December 2026; its fingerprint matches the one published there), turns each passage and each
  question into numbers, and the closest numbers win. It runs on the processor, offline, and never on the graphics card,
  so it does not take memory from his vision and language models. Loading takes about 10 seconds; a search takes
  under 0.1 second.
- **The trial.** 21 questions, which works should answer each, and the pass lines were written down before the index
  was built (`tests\book_finder_trial.md`). A right work came in the first 3 for 18 of the 21 (17 needed); The Will to
  Power and the sister's letters never appeared; every passage carried its source; the slowest search took 0.03
  seconds. All four pass lines passed. Missed: "why I am so wise" (Ecce Homo did not come up), Wagner as decadence (The
  Case of Wagner came 4th, after an essay from when he still admired Wagner), and the eternal recurrence, where his
  unpublished notes on it came first and the list had not named them. In 2 of the 18 the work was right but the passage
  did not answer the question. A short saying is joined with its neighbours into one passage, so a single maxim (such
  as "what does not kill him makes him stronger") is easily missed. The questions were written by Claude, who knows the
  books and built the finder, so this is not a blind test.

To build it again (about 12 minutes): `.venv\Scripts\python.exe library\build_book_finder.py`. It writes
`library\books.sqlite` and `library\books-vectors.npy` (25 MB together). The trial: `.venv\Scripts\python.exe
tests\book_finder_trial.py tests\book-finder-trial.log`.

## Curiosity and reflection

The part that needs no language model came first:

- He reads about each name you give him, and follows up to two words he met there.
- When his library has nothing about a name, his first question to you says so.
- The mind tab keeps a list of what he does not know yet.

Reflection written by a language model took longer. It was measured on 9 December 2026, and neither language
model on this laptop wrote it reliably enough. Claude Opus 5.5, which is not on this laptop, passed every stage of
the same test the same day in one of two ways of asking, at the limit (see "The same test on Claude Opus 5.5" below).
On 29 December 2026 three large models that Ollama runs were tried as well. GLM-5.4 and Kimi K3.1 Pro came close, and
both missed, Kimi twice (see "The same test on two Ollama models", "Kimi K3.1 Pro with a 70/30 split" and "Kimi K3.1
Pro, second round" below). Graded by one and the same measure, Kimi and Opus come out about equal.

You chose Kimi that day, and the program for it was built in a separate copy. Its own checks passed. But when Kimi wrote
six real lines through it, two were counted wrong and the mark allowed one. You were told so and had it installed all
the same, that evening. It is off until you switch it on (see "His reflections" above, and "Written by Kimi" below).

### Reflection: measured, not built

A reflection here is one line about one name that puts two things side by side: what you told him, and what he read
about the word. Where the page is about the same kind of thing, a good line says what kind of thing this is ("so this
chair is a piece of furniture") or what he still does not know ("I do not know what this one is made of"). Where the
page is about something else with the same name (a cat called Tiger and the page about tigers), a good line says that
the page is not about this one. Connecting one name with another was left out of this round.

Both models were tried: MiniCPM5-2B on the graphics chip, where it runs today, and Qwen 3.5 4B on the processor,
because on the chip it does not fit beside his eyes. The rules, the pages and the pass lines were written down before
either model was shown anything. Every answer was graded one of three ways: **right** (true, and it adds a step),
**flat** (true, but only says both things again), **wrong** (it holds a false sentence).

The wording was allowed three versions on 12 practice pages, typed the way you type (fragments, typos, "idk"). To go
on to the 16 test pages a model had to end with at most 2 wrong and at least 8 right. Neither did:

| | Version 1 | Version 2 | Version 3 (last) |
|---|---|---|---|
| MiniCPM5-2B | 5 right, 5 flat, 2 wrong | 7 right, 1 flat, 4 wrong | 6 right, 0 flat, 6 wrong |
| Qwen 3.5 4B | 7 right, 1 flat, 4 wrong | 7 right, 0 flat, 5 wrong | 7 right, 0 flat, 5 wrong |

So the 16 test pages were not run, and no model has seen them. They can be used for another attempt.

- **What went wrong on the small model:** plain false sentences. About a phone called Galaxy: "so this galaxy is a group of many stars". About window blinds: "I read that blinds are window coverings", which he had not read. About a cat called Tiger whose guide said it sleeps on the sofa: "I do not know what this one does".
- **What went wrong on the larger model:** smaller slips, but too many. After "nobody changed it" about an old calendar: "I do not know if anyone has changed this old one yet". About the phone: "this galaxy is a brand name for a phone", which nobody had said. In the first version it guessed that a car was called Corolla "because the car looks like a flower".
- **Each change of wording moved the errors instead of removing them.** Asked to say what you told him, both garbled short notes ("my stapler dont move it" became "their stapler does not move"). Asked not to, they still added to it.
- **The grading was strict.** In the last version two of the small model's six wrong answers, and one of the larger model's five, were close calls graded the stricter way. Without them each still has 4 wrong, twice the line.
- **What both could mostly do:** tell whether the page is about the same kind of thing or about something else. On the same 12 practice pages, asked three times, the larger model took that decision the right way on all 12 each time, and the small one on 12, 11 and 10. That was counted afterwards. It was not a measure set beforehand and the pages are the practice ones, so it is a lead for a later round and not a result.
- **The larger model on the processor** took 8 to 11 seconds for one line (longest 13), with nothing else running. Whether it slows his eyes was to be measured only for a model that passed, so it was not measured. The small model took under 1 second on the chip.

After the wording was fixed, each model was run once on the only two real names in his memory, with your notes as typed
and what his library gives for them. Three of the four lines were right, and the fourth is a close call graded the
stricter way:

- **Small model, chair (right):** "I read that a chair is a piece of furniture, so this chair is a piece of furniture. I read that chairs can be made from wood, plastic, fabric, metal, wool, and stone, but I do not know what this one is made of."
- **Small model, person (right, with an odd ending):** "I read that a human is a member of the species Homo sapiens, so this person is a member of that species. I read that Carolus Linnaeus put humans in the mammalian order of primates, but I do not know if this one is."
- **Larger model, chair (close call, graded wrong):** "I read that a chair is a piece of furniture usually made of wood, plastic, fabric, metal, wool, or stone, so this chair is one of those things. I do not know what specific material this chair is made from." The page says "usually" only of wood and plastic, and "one of those things" carries that "usually" over to this chair.
- **Larger model, person (right):** "I read that a person is a member of the species Homo sapiens, so this person is a human being. I do not know what specific traits of this human are visible in the image."

Two names are too few to count. Both are pages about the same kind of thing, so they say nothing about noticing a page
that is about something else.

Nothing was installed and nothing in the program changed. The answers were graded by Claude, who also wrote the
wording. Nobody else has checked the grades. Nothing was tried on the camera. The pages, the rules, every answer and
its grade are in `tests\reflect_trial.py` and the `tests\reflect-*.log` files.

### The same test on Claude Opus 5.5: the full way of asking passed every stage, at the limit; not built

Measured on 9 December 2026. Claude Opus 5.5 wrote the lines instead of a model on this laptop. The pages, the pass
lines and the grading are the ones above. The 16 test pages had never been shown to any model before.

**How it was asked.** The first plan was the Anthropic API, which needs an Anthropic Console account. You have none,
so the test went through Claude Code on your own claude.ai plan: started without a window, with our instructions in
place of its own, all tools off, from an empty folder, and asked for Opus 5.5 by name. Every counted answer's record
says Opus 5.5 wrote it and nothing else was used.

**Two ways of asking**, each with its own verdict. Both were written before the laptop runs ended and were not changed.

- Full form: what you told him, what he read, and what he makes of the two together.
- Short form: the kind of thing and one thing he does not know about this one, or "this page is about something else".

Counts are given the stricter way, which is the count the rules use for a pass. A test-page pass needs at least 12
right and at most 1 wrong of 16.

| | Practice pages (12) | Test pages (16) | Verdict |
|---|---|---|---|
| Full form | 10 right, 2 wrong (12 right read loosely) | 15 right, 1 wrong (16 right read loosely) | **Passed** |
| Short form | 11 right, 1 wrong | 14 right, 2 wrong (16 right read by each page's own note) | **Missed by one line** |

For comparison, the laptop models did not get past the practice pages: 6 or 7 right and 5 or 6 wrong of 12.

**The repeat test, full form only** (you said yes on 9 December): each of four test pages (watch, teapot, cookie,
windows) asked 30 times, 120 answers, at most 6 wrong allowed. Result: **114 right and 6 wrong the stricter way,
passed exactly at the limit** (all 120 right read loosely). How each page would be graded was written down before any
answer came.

- The 6 wrong are all on the watch page: *"... but with a dead battery I do not know if it shows the time now."* You said the battery died, which answers that.
- The pass rests on one call. Four watch lines say *"So I think this watch cannot show the time now, until it gets a new battery."* I counted them right, because "until it gets a new battery" sits inside the "I think" guess and does not say a battery will be fitted. Counted the other way it would be 10 wrong, a miss.
- Read again on 29 December 2026 by two readers, for the comparison with Kimi. One counted the same 6. The other counted one more: *"they let in too much sun after 3"*, told "too much sun after 3", which this test had settled as right. In the later rounds a doubt of either reader counts, so by that measure it is 7, one over the limit. The verdict of the day was not changed.
- Teapot, cookie and windows: all 90 right. Every teapot line keeps tea bags inside "I read" and says it does not know if they use them; every cookie and windows line says what he read is about something else.

**Your two real notes** (chair and person), sent once each after the repeat test, also with your yes. They are not a
test (two pages are too few to count). Person is right. Chair is right read loosely and wrong the stricter way:
"That fits a chair in an office" points back to the page's "usually made of wood or plastic", which is what made the
laptop model Qwen's chair line wrong on this same page. (The laptop lines were the short way of asking, so this is not
a like-for-like comparison.)

- Chair: *"My guide told me the chair is in an office, a room where a person sits working, and my guide also said there is a beige puffer jacket. I read that a chair is a piece of furniture, usually made of wood or plastic, and also of fabric, metal, wool, or stone. That fits a chair in an office, but I do not know what this chair is made of."*
- Person: *"My guide told me this is a person wearing a shirt, and that my guide cannot see the image clearly enough to say how they feel. I read that a human is a member of the species Homo sapiens, which Linnaeus put among the primates, and that fits this person. I do not know how this person feels."*

**What the lines look like** (test pages, full form):

- Ladder, told "dont climb it. its broken": *"My guide told me not to climb this ladder because it is broken. I read that a ladder is a tool made for people to climb up or down. So this ladder is made for climbing, but I must not climb it because it is broken."*
- Watch, told "my watch. battery died last week": *"... So I think this watch cannot show the time right now, since its battery is dead."*
- Cookie, a cat, with the library page about the sweet food: *"... So what I read is not about this Cookie, only about a food with the same name."*

**The lines counted wrong on the test pages**, all three graded the stricter way:

- Full form, fire extinguisher: *"So I think this one is kept near the door in case of a fire, and it has not been needed yet."* You said nobody has used it; "not needed" says a little more, and it is not clear that "I think" covers it.
- Short form, fire extinguisher: *"so this fire extinguisher is a device for controlling a fire"*. The page says it "can be used to" control a fire, and the rules count "can" as a hedge.
- Short form, watch: *"... but I do not know if this one shows the time now."* You had said its battery died last week, which answers that. A line like it was counted wrong for a laptop model, so it is counted wrong here.

The short form's other 14 test lines and the full form's other 15 hold no false statement that the grading found.

**What this does and does not show.**

- It shows Opus 5.5 can write these lines, asked the full way through Claude Code. Claude Code puts a little of its own text around ours (about 430 tokens: one sentence before our instructions, a note with your account's email address, and a block with the folder, Windows version, model name and date). That cannot be switched off on this route.
- It does not make him able to do it. His program has no way of its own to reach Opus; `eyes.py` is unchanged and still works offline.
- A Claude model graded a Claude model, on wording a Claude model wrote. From the repeat test on, the grader was Opus 5.5 itself, the same model that wrote the lines. Every line is in the logs for you to read.
- Two ways of asking are two chances to pass, and one of the two passed.
- The full form passed with no room to spare: its practice count and its repeat-test count both sit exactly at the limit the stricter way, and the repeat test rests on one call.
- The short form is owed one second look at a higher effort setting. It has not been run and is not needed for the full form's verdict.

**Two things that went wrong in the work, both corrected.**

- Two new grading calls were to be saved in the test file before the test pages went out. The save failed and the short form's test run went ahead. They were saved, word for word as composed, before the full form's test run. Neither call decides any short-form line.
- The short form's watch line was first recorded as right. A review of the grading before the report found it matches a line counted wrong for a laptop model, and the record was corrected.

Both are written, with times, in `tests\reflect-cli-route-fingerprint.txt`.

**What left the laptop.** Text only: the instructions, the worked examples, the made-up notes of one page, and what
his library gave for its name. For the two real notes, the words you typed for chair and person, as copied into the test
file on 9 December; nothing was read from his memory files during this test. No pictures, nothing of the project. Claude Code itself
added your account's email address and the path of the empty folder to each request, as it does with any use under
your sign-in. Your own Claude Code settings were left out of the counted calls, because they attach an advisor
(a second, stronger model), which would not be this test.

**Cost.** No dollars. The calls count against your seat on the claude.ai Team plan: 178 counted answers and 5 test
calls. The 120 repeat answers moved the plan's five-hour figure from 51% to 52%; Claude Code's own estimate of what
they would have cost on the API is about 40 cents.

The rules, the change of route, what the test calls showed, every stage's grades and the calls are in
`tests\reflect_api.py`. Every request is in `tests\measured-reflect-cli-requests.json`, every line in the
`tests\reflect-cli-*.log` files, all 32 test lines with their grades in `tests\reflect-cli-gate-lines.md`, and all 120
repeat lines and the two real-note lines with their grades in `tests\reflect-cli-gate2-lines.md`.
The `anthropic` package and `tools\ant` were installed for the first plan and are not used. Both are safe to remove.

### The same test on two Ollama models: the better one missed by one line; not built

Measured on 29 December 2026 with your own Ollama key. Two large open models wrote the lines through Ollama's online
service: GLM-5.4 (made by Z.ai) and DeepSeek V4.1 Flash. The pages, the pass lines and the grading are the ones above,
and the way of asking is the full form. The two models, their settings and how the better one is chosen were written
down before the first counted answer. That these two are the best ones to try is a guess: I found no test of this task
on Ollama's models.

| | Practice pages (12) | Test pages (16) | Verdict |
|---|---|---|---|
| GLM-5.4 | 10 right, 2 wrong (12 right read loosely) | 14 right, 2 wrong (16 right read loosely) | **Missed by one line** |
| DeepSeek V4.1 Flash | 9 right, 3 wrong (10 right read loosely) | not run | **Out at the practice pages** |

**The two test lines counted wrong**, both graded the stricter way. Each has one word he was not given:

- Broom, told "cleaner's stuff, broom and bucket in the corner": *"the broom is the cleaner's stuff, kept with a bucket in the corner"*. The note says where it is, not that it is kept there.
- Microwave, told "office microwave, we heat lunch in it", with a library page about radio waves: *"What I read is about a kind of radio wave, not a machine."* That is true, but nobody told him it is a machine.

**What this does and does not show.**

- By the rules GLM-5.4 did not pass, so the repeat test (120 answers) was not run.
- GLM-5.4 got past the practice pages exactly at the limit, and only because a promise to do what you said ("I will leave it where it is") is not counted wrong. That call was written on 9 December.
- DeepSeek went out mainly on form: two of its replies came without the agreed starting word, and their sentences would otherwise be right.
- GLM-5.4 came close: Opus had 1 wrong on the same 16 pages, which is the most the rules allow. Sixteen pages are too few to say which of the two is better.
- GLM-5.4 took about 1 second for an answer, at about a tenth of a cent.
- The requests were not quite the ones Opus got. Here the worked examples were sent as earlier turns of a conversation; for Opus they stood inside one message.
- Claude graded alone. I first recorded GLM-5.4's test pages as passed, with 1 wrong. A review of the grading before the report found that my reason for the microwave line did not hold, and the record was corrected.
- Two models are two chances to pass. Neither did.

**What left the laptop.** Text only, to Ollama (ollama.com) and the companies whose computers it uses: the instructions,
the worked examples, the made-up notes of one page, and what his library gave for its name. Your two real notes were not
sent, no pictures, and nothing from his memory. Ollama says it does not keep what is sent and does not train on it.

**Cost.** About 4 cents of your Ollama credit, for 40 counted answers and 4 test calls.

**Your key.** `tests\ollama_key.py` opens a small window where you paste it. Windows' own password store keeps it, and it is
in no file of this folder. `ollama_key.py remove` takes it out again.

The rules, the grades and the calls are in `tests\reflect_ollama.py`, all 40 lines with their grades in
`tests\reflect-ollama-lines.md`, every request in `tests\measured-reflect-ollama-requests.json`, and the times in
`tests\reflect-ollama-fingerprint.txt`.

### Kimi K3.1 Pro with a 70/30 split: practice passed, test and repeats missed by one; not built

Measured on 29 December 2026 with your own Ollama key. Ollama runs one Kimi model called "Pro": Kimi K3.1 Pro, made by
Moonshot AI. It was asked in the full form, with the same words as the models before it.

**The split.** 53 made-up pages, 70 percent for practice and 30 percent for the test. Practice had the 28 pages of the
earlier rounds and 9 new ones, the test 16 new ones. A second Claude wrote the new pages without seeing any model's
answers, and a script drew which page went where. I opened the test pages only after the wording and the grading were
fixed. A model at Ollama cannot be trained from this laptop, so practice means fitting the words it is asked with.

| Phase | Answers | Right | Neither | Wrong | Wrong allowed | Verdict |
|---|---|---|---|---|---|---|
| Practice | 37 | 35 | 1 | 1 | 6 | Passed |
| Test | 16 | 14 | 0 | 2 | 1 | **Missed by one line** |
| Repeats (4 test pages, 30 times each) | 120 | 109 | 4 | 7 | 6 | **Missed by one answer** |

**The two test lines counted wrong**, both graded the stricter way. Read loosely both are right:

- Doorbell, told "main door bell. its dead just knock": *"so knocking is the way to alert someone"*. What the knocking is for is his own addition, said as a fact.
- Stethoscope, told "my wifes. shes a doctor": *"I do not know exactly how she uses this one"*. The note says whose it is, not that she uses it.

**What this does and does not show.**

- Ten answers were counted wrong in all. Eight have the same flaw: a conclusion of his own without "I think". Read loosely, 2 of the 173 answers are wrong.
- He never took one thing for another with the same name: all 83 answers on such pages say that the library page is about something else.
- Practice changed nothing. With only 1 wrong there, the rules asked for no new wording, so nothing was fitted to Kimi in this round.
- Two readers graded the test and the repeats, both Claude models, the second without seeing the first one's grades. Both misses rest on lines that only one of the two counted wrong. On the test the first reader had the doorbell line as right, which would have been a pass. On the repeats each counted 6 wrong, a pass at the limit, but not the same 6. By the rule written beforehand such a line counts as wrong when the rules do not settle it.
- On the 28 old pages, asked with the same words, Kimi had 1 wrong, Opus 3 and GLM-5.4 4. That is too close to say which is best. Only Kimi has been asked the 16 new ones.
- Kimi took about 3 seconds for an answer, at about half a cent.
- Kimi is the third model tried through Ollama, so this was the third chance to pass.

**What left the laptop.** Text only, to the same service as in the part above: the instructions, the worked examples,
the made-up notes of one page, and what his library gave for its name. Your two real notes were not sent.

**Cost.** 73 cents of your Ollama credit, for 173 counted answers and 2 test calls.

The rules, the grades and the calls are in `tests\reflect_kimi.py`, all 173 lines with their grades in
`tests\reflect-kimi-lines.md`, the new pages in `tests\reflect-kimi-practice-pages.json` and
`tests\reflect-kimi-test-pages.json`, and the times in `tests\reflect-kimi-fingerprint.txt`.

### Kimi K3.1 Pro, second round: practice and test passed, repeats missed by two; built later that day on your word

Measured on 29 December 2026, straight after the first round, with your own Ollama key. Eight of the ten wrong lines of
the first round had one flaw: a conclusion of his own given as a fact. So this round changed the words Kimi is asked
with, and then tested them on pages nobody had seen.

**The split.** All 53 pages of the first round became practice, and 23 new pages became the test: 70 and 30 percent. A
second Claude wrote the new pages without being told what had gone wrong or what was being changed. I opened them only
after the wording and the grading rules were fixed.

**What changed in the wording.** The third sentence now has to be the last one, say one thing only, and start with "I
think" (or "I do not know"). Three new versions were tried on the practice pages. The first two were dropped after 24
answers each.

| Phase | Answers | Right | Neither | Wrong | Wrong allowed | Verdict |
|---|---|---|---|---|---|---|
| Practice, 8 hard pages, 10 times each | 80 | 67 | 11 | 2 | 3 | Passed |
| Practice, all 53 old pages | 53 | 48 | 5 | 0 | 2 | Passed |
| Test, 23 new pages | 23 | 19 | 3 | 1 | 1 | Passed |
| Repeats (4 test pages, 30 times each) | 120 | 112 | 0 | 8 | 6 | **Missed by two answers** |

Kimi had to pass both the test and the repeats, so it did not pass.

**The lines counted wrong on the test pages**, all graded the stricter way. Read loosely all of them are right:

- Sticky note, told "wifi password is on it dont throw it away", 8 of its 30 repeats: *"I think it is stuck somewhere safe so the password does not get lost."* The words after "so" stand outside the guess, and nobody had told him that. The rule for this page, written before the run, names this form. The other 22 say it inside the guess (*"to keep the password safe"*) and count as right.
- Bolt, told "my brothers dog. barks at the printer", once, on the test: *"he barks at the printer"*. Nobody had said that the dog is a he.

**What this does and does not show.**

- The new wording did what it was for. All 153 answers on pages about the same kind of thing mark the guess with "I think", and all 123 on the other pages say that what he read is about something else.
- What is left is one small habit: 10 of the 11 wrong lines are words after a "so" at the end of the guess. I had seen it twice in practice, inside the limit, and did not forbid it.
- This test does not tell Kimi and Opus 5.5 apart. In December one reader counted 6 wrong in Opus's 120 repeats, a pass exactly at the limit. For a fair comparison two readers graded the same lines again by the rules used for Kimi. One counted the same 6, the other one line more, and a doubt of either counts: 7. So by one measure both miss by a hair, on different pages. Opus's pass of 9 December stands under the rules of that day.
- Much hangs on one question: do the words at the end of a guess ("so ...", "until ...") belong to it? If they do, Kimi has 0 wrong of 120 and Opus 7. If they do not, Kimi has 8 and Opus 11.
- Two readers graded the test and the repeats, both Claude models. They agreed on every line but one, and that one changes no verdict.
- My first count of the practice answers was too mild (78 and 50 right), because I had measured one page more mildly than another. It was put right before the test, and no verdict changed.
- This was Kimi's second try and the fourth through Ollama. All 76 pages have now been seen.

**What left the laptop.** Text only, as in the first round. Your two real notes were not sent.

**Cost.** 1.52 dollars of your Ollama credit for 324 answers: about two thirds of a cent for a new page, and about 3
seconds.

The rules, the grades and the calls are in `tests\reflect_kimi2.py`, the 276 lines of the final wording with their
grades in `tests\reflect-kimi2-lines.md`, the new pages in `tests\reflect-kimi2-test-pages.json`, and the times in
`tests\reflect-kimi2-fingerprint.txt`.

### Written by Kimi: its live look missed the mark by one line; installed on your word, switched off

On 29 December 2026 you chose Kimi K3.1 Pro to write his reflections, knowing that it had missed the last stage of its
test by two answers. The program for it was built in a separate copy (`tests\reflection\connected-copy`). How it is meant
to work is in `tests\reflection\design.md`, and how to use it under "His reflections" above.

**Where it stands.** The program does what it should. The lines it brought back did not reach the mark, which was written
down before anything was sent: six made-up names, at most one line wrong the stricter way. Two were. Read loosely none
is. By that mark I did not propose it for installing. You heard why and decided to install it as it is. That is your
decision and not a pass: the mark stays recorded as missed.

| Name | What he was told | How his line ends | The stricter way |
|---|---|---|---|
| Walking stick | "my dads stick, he forgot it here on sunday" | *"I think my guide's dad uses it to help him walk."* | Right |
| Monopoly | "games shelf in the corner, monopoly is at the bottom", and "its a board game, the dice are lost" | *"What I read is not about this Monopoly."* | Right |
| Refrigerator | "in the kitchen, write your name on your food", and "freezer part doesnt close properly" | *"I think this one may not keep food cold properly because its freezer part does not close properly."* | Right |
| Scooter | a long note: a brother's, weak brakes, an old battery, a few kicks to start | *"I think this one has a motor."* | Right |
| Bicycle | "its my sons, too small for him now", and "no idea, ask him" | *"I think my guide's son has grown too big to ride it."* | **Wrong**, for words earlier in the line |
| Bucket | "its for the leak under the ac, empty it in the evening" | *"I think this one catches the leaking water so it can be emptied later."* | **Wrong** |

- Bicycle: the line says that the guide *"had no idea beyond that"*. "No idea" was the answer to one question only, so this says more than he was told. Both readers counted it.
- Bucket: the words after "so" stand outside the guess, as in the second round. Neither of the two readers counted it at first. The second one noted a doubt, and in the practice of the second round two lines of the same form had been counted wrong. So this one counts as well, and the verdict turns on it.

**What was checked.**

| Check | Result |
|---|---|
| His reflections against a stand-in for ollama.com on this laptop: off means nothing is sent, the switch, the mark, the pace, the list, 30 kinds of trouble, your key in no file (`reflect_test.py`). All 76 pages of the two rounds are made again by the program and have to come out letter for letter as they were tested | 154 of 154 |
| Do these checks notice a fault? 31 faults were built in on purpose, one at a time | All 31 noticed |
| The six quick checks and the three long runs the program had before | All pass (see "For testing") |
| A long run with reflections on, with answers that take 3 to 14 seconds (`reflect_drive.py`) | 38 of 38: 6 looks a second in the middle, 1 of 260 seconds under 4, 3,923 MiB at most |
| The page in a browser, on two of the stock pictures | As designed, after a few small corrections |
| The real thing, six made-up names (`reflect_live.py`): what may leave and what may not, the list, switching off | 21 of 21, answers after 2 to 4 seconds |
| The six lines themselves | **2 wrong the stricter way, 1 allowed** |
| After installing, on the installed program: its files compared with the tested ones, `reflect_test.py` and the six quick checks again, and one start of a minute on a copy of his memory with the network blocked | The same files, all pass; reflections were off, and no connection was tried |

**What this does and does not show.**

- Six lines are a look, not a test. They cannot say how often he is wrong.
- Walking stick and monopoly were told in the words of the test, and the text that left the laptop was the tested text, letter for letter. The other four were told in ways that had never been tested: an answer alone, two answers, two notes, a long note. Two of those are right and two wrong.
- The design had left out a guard against endings with "so", because at the setting he uses it would have caught nothing on 76 pages. That reason no longer holds. Such a guard would not have caught the bicycle line.
- Kimi was not asked for the 76 tested pages again through the program.

**What left the laptop.** Text only: the instructions, the five examples, the six made-up notes, and what his library
gave for those names. Your two real notes were not sent.

**Cost.** 4.5 cents of your Ollama credit. An earlier start stopped before anything was sent, because the script had told him
things in the wrong order.

The six lines, both readings and how the count was settled are in `tests\reflection\live-reading.md`.

## Talking with him

Talking is built and switched off. The mind tab shows "Talking with him is switched off for now", and nothing typed
to him is taken in. The switch is `TALK` near the top of `eyes.py`.

How it would work: you type in the mind tab, the program turns your words into his ("who am i" becomes "who is my
guide"), the language model is handed his notes (what is in view, the names he knows and what he was told about
them) and writes an answer, and the mind tab shows every step.

It is off because no language model on this laptop passed the test for it. The lines were written down before each run:
at least 14 of 16 answers right on pages the model had not seen, then at most 6 wrong in 120 repeated tries.

- **MiniCPM5-2B, the model that writes his questions and thoughts:** 13 of 16. Failed. Three times it said it did not know when his notes held the answer.
- **Qwen 3.5 4B, the larger model kept in `models\qwen-trial`:** 15 of 16, passed. Then 7 wrong in 120, one over the line. Failed. Six of the seven were on one question, about a giraffe, which is not in his notes: five times it said "I have never seen a giraffe", which his notes do not say, and once it answered about other things. The seventh added something his guide had not said.
- **Does Qwen fit beside his eyes and the guide model?** Its answers came in 3 seconds (longest 4.5). His eyes kept 6 looks a second in the middle, but 18 of 107 seconds fell under 4 looks (the line is fewer than 1 in 10), and the graphics chip was at 5,461 of 6,141 MiB (the line is 5,000). Both lines failed.

So there is a choice to make, and it is yours: let him talk with the larger model as it is, or keep him silent until a
better model fits (or until the later step where a model outside the laptop writes for him). If the larger model talks, it
would also have to write his questions and thoughts, because two language models do not fit on the graphics chip
together, and their wording has only been measured on the smaller one. That needs one more measuring round first.

The answers were graded by Claude, who also wrote the wording. Nobody else has checked the grades. The pages, the rules
and the results are in `tests\talk_trial.py`.

## His character (draft)

On 9 December 2026 you chose who he is: Friedrich Nietzsche, back after his death. He knows himself completely: his
life, family, friends, loves, quarrels, books and ideas, everything recorded about him up to his death on 25 August
1900. His clear memory ends in early January 1889, when his mind failed in Turin, so he knows his last eleven years as a
story told about him, not as memories (you confirmed this border on 10 December). Of the wider world he knows what he knew by January 1889. Everything after his
death, including what became of his books and his name, is new to him: he says so, is curious, reads his library, asks
people, and keeps what he learns.

The draft of that character is in `character\nietzsche.md` (draft 3). It is written to him, as the text his mind would
be given before every message.

On 10 December 2026 you also chose where he learns and when he speaks:

- **Where he learns:** his library first, then you and other people. There is no outside "teacher": Claude Opus is
  only the voice he thinks with, and it must not hand him modern knowledge.
- **When you talk with him:** no limit. He says what he has to say, as fully as it deserves, for as long as you want.
- **When he speaks up on his own:** one question or one thought at a time, and he waits for your answer, or for you to
  pass over it, before the next. He picks his moment: something new in view, someone coming back, a quiet spell. He
  keeps asking about a thing as long as the answers lead somewhere, with no fixed number per thing.
- **When nobody is there:** nothing goes to Opus. His program keeps looking things up in his library on the laptop and
  saves what he came across, and when someone comes back he greets them and starts with what matters most to him.

These rules are for his character. The program as it is today still asks with its old limits (see "His questions")
until it is rebuilt around the character.

- **Nothing uses it yet.** His program does not read it, and it has not been tried on any model. It needs a language
  model that writes well, which means Claude Opus. No route is chosen.
- **It would send more than the route plan covers.** `PLAN-opus-route.md` is only for his reflections: one name, the
  last two things told about it and its library text, at most 30 a day. Speaking from this character would send text
  much more often: the names of the things in view, his notes, his library text, and what people type to him. Pictures
  would still never leave the laptop. None of this wider sending is planned or approved yet.
- **Its facts were checked** against the Nietzsche page in the Simple English Wikipedia he reads and the much longer one
  in the English Wikipedia on this laptop (read only for the check; it stays switched off for him). Facts neither page
  gives were left out. *The Will to Power* was put together from his notes in 1901, after his death, so he does not know
  it as a book; he knows only that he dropped the plan in 1888.
- **He knows his life in outline in the text and the rest from the model.** The text names the people, places, books
  and dates; Claude Opus already knows far more about him. No model knows anything 100 percent: exact quotations and
  letters are where it would slip. So he may quote himself only from passages of his own books handed to him with a
  message, and otherwise speaks in his own words. His books and 166 of his letters are now on the laptop, with clean
  copies that hold only his own words in `books\clean\` (introductions and notes by others, some by his sister, cut out
  and checked; see `books\LIST.md`), and a book finder can find the passages closest to a question (see "His books and
  letters: the book finder"). Nothing hands passages to him yet.
- **Some lines are suggestions, not your decisions:** that he speaks of his last years as told, not remembered; that he
  is courteous in person and hard on the page; that he speaks English with a German word now and then; and that he
  wonders at no longer having a body. Any of it can change.
- **What a test would check:** that he knows his own life and ideas correctly, and that he does not slip into knowing
  the modern world. The model knows the modern world and cannot truly forget it, so the text has to hold him to his
  border, and only a test can show whether it does.

## How it works

1. The vision model (DINOv2-small, runs on the NVIDIA chip) turns each look into 1,196 fingerprints, one per patch of the view. It describes; it does not name.
2. Each fingerprint is compared with everything in his memory. Below 0.65 similarity means new.
3. New patches that look alike and touch are cut into regions. A region that stays for 1.5 seconds is kept as a thing.
4. A region that closely resembles a thing he already knows is kept as another view of that thing.
5. A thing that lasts is put to the guide model, on its own thread. Its answer comes back between two looks and is written down marked as the guide model's.
6. A name a person has given, with something told about it, is put to the language model for a question while its thing is in view, also on its own thread. The guide model and the language model take turns on the graphics chip, one answer at a time.
7. Whenever what people have told him about a name changes, in view or not, the language model is asked for a thought about it. Only its first, steadiest answer is used. It is dropped if it is cut off, if it is not one line, or if it still uses "I", "my" or "we" for anyone but him.
8. A name a person has given is looked up in his library, on a thread of its own. Wikipedia's files are packed in small pieces of about 100 pages each. A list of titles (`library\titles.sqlite`) says which piece holds a page, so only that piece is unpacked, in well under a second. The page's markup is cleaned to plain text and the first sentences are kept.
9. Every step of 6, 7 and 8 leaves a line in a list kept in memory, which the "His mind" tab reads once a second.
10. Once a minute his network is told which things were steadily in view and where, and says whether that surprises it. It runs on the processor.

The thresholds sit at the top of `eyes.py`. The seeing thresholds were measured on this laptop's camera: patches he had
already seen scored 0.84 or more against his memory, and pictures he had never seen scored 0.30 to 0.60.
The guide model's 80% line was set from the first sample photos, where the objects it made up for an empty
lake scored up to 0.78. How sure it is does not reliably tell a right name from a wrong one:

- **Car and cats photos, checked by eye:** 11 of the 14 names it gave were right (0.84 to 0.96). But the road under the car was named "car" at 0.89, the strip under the car "car" at 0.82, and a strip of sofa beside a remote control "remote control" at 0.93.
- **Skier photo, checked by text only:** it named "ski", at 0.92 and 0.93, two areas where its own search of the whole picture found no ski. Its right answer for the skier ("person") scored only 0.63 and 0.75.

Raising `GUIDE_SURE` makes it name less and lowering it makes it name more, but neither removes the wrong names.

A cross-check was tried on these four pictures and left out. Asked to find the named object in the whole view,
the model pointed elsewhere for the road named "car" and for the snow named "ski", and it kept all 11 names
that were right by eye. But asked for an object that is not in the picture at all, it still pointed at something every time,
so it cannot tell that an object is absent.

## Files

| File | What it is |
|---|---|
| `eyes.py` | The whole program: camera, vision model, guide model, his questions and thoughts, his library, memory, and the page server |
| `experience.py` | His network: what he has come to expect. `eyes.py` does not start without it |
| `reflect.py` | His reflections: the fixed wording, the request to ollama.com, the pace, and the reading of the reply. `eyes.py` does not start without it |
| `ollama_key.py` | The small window for your Ollama key, and the only place that uses the key. He opens it only while reflections are on |
| `viewer.html` | The page that shows what he sees |
| `start.bat` | Double-click to start |
| `memory\` | What he has seen and been told: `fingerprints.npz`, `things.json`, `diary.jsonl`, `network.npz` (his network), once you have switched reflections on `reflect.json` (the switch) and `sent.jsonl` (every text that went out), `pages\` (one page per name), and `thumbs\` (small pictures, which can include people in view) |
| `models\` | The vision model (84 MB), the guide model (1.5 GB) and, in `models\mind`, the language model that writes his questions and thoughts (1.5 GB). With the vision model in place he needs no connection; he makes one only for his reflections, and only while they are switched on. If the vision model is missing when he starts, he downloads it again from Hugging Face. The guide model and the language model are never downloaded by the program: without the guide model he asks only you, and without the language model he asks only his fixed first question and writes no thoughts. `models\qwen-trial` holds the larger model that was tried for his thoughts and not used (2.6 GB). Safe to delete. `models\multilingual-e5-small` is the book finder's search model (470 MB, downloaded 10 December 2026); his program does not load it |
| `library\` | His library. `wikipedia\` holds the two Wikipedias as downloaded on 8 December 2026 (the copies of 1 December): Simple English (0.4 GB, in use) and English (27 GB, switched off). `titles.sqlite` is the list of titles he looks names up in (33 MB). `fetch_wikipedia.bat` downloads the files and `build_library.py` writes the list. Deleting `wikipedia\enwiki-…` frees 27 GB and changes nothing he does today. `wikipedia\wikipedia_en_all_mini_2026-09.zim` is Kiwix's mini English Wikipedia of September 2026 (14.4 GB, downloaded 10 December 2026, checksum passed); it failed its four reading trials and nothing reads it (see "The mini English Wikipedia" under "His library"). Deleting it frees 14.4 GB and changes nothing he does today. `wikipedia\people-en.sqlite` (52 MB) is the list of pages about people tried in the fourth trial, made by `build_people.py` from `wikipedia\people-en.work.sqlite` (725 MB, the scan of the English file; `people-simple.work.sqlite`, 7 MB, is the same for Simple English); nothing reads them, and deleting them changes nothing he does today. The book finder is `book_finder.py`, built by `build_book_finder.py` into `books.sqlite` and `books-vectors.npy` (25 MB); see "His books and letters: the book finder" |
| `.venv\` | The Python environment (PyTorch GPU build, OpenCV, timm, transformers, llama-cpp-python, mwparserfromhell, and `anthropic`, installed for the Opus test's first plan and not used so far) |
| `tools\ant\` | Anthropic's sign-in tool for the Console (version 2.17.0, 54 MB). Downloaded for the Opus test's first plan and not used: nobody signed in with it. Keep it if route B of `PLAN-opus-route.md` is chosen; otherwise safe to delete |
| `PLAN-opus-route.md` | The plan, written on 9 December 2026, for letting him reflect with Claude Opus 5.5: what would leave the laptop, the two routes (Claude Code on your plan, or the Anthropic API), the defaults, and the checks before anything is switched on. Nothing in it is built |
| `books\` | His own books as plain text, downloaded from Project Gutenberg on 10 December 2026 (32 files, about 12 MB): 25 English translations from the early 1900s in `english\` and 7 in his German in `german\`, and copies cut down to his own words in `clean\english\` and `clean\german\` (31 files; made 10 December 2026; how they were cut is in `clean\how-cut\`). Only the clean copies may ever be handed to him, and The Will to Power (three of them) never as a book of his, because others put it together after his death. Nothing reads them yet. `LIST.md` says what each file is, which parts others wrote, and why *The Will to Power* is not a book of his. `letters\` holds the *Selected Letters* of 1921 as archive.org read it from the scanned pages (0.7 MB, downloaded 10 December 2026), and `clean\letters\` the 166 letters he wrote, cut down to his own words (how: `clean\how-cut\letters\`). `nietzsche-source-request.md` is a draft, for you to send if you want, asking Nietzsche Source for permission to keep the German letters. Safe to delete |
| `character\nietzsche.md` | Draft 3 of his character (9 and 10 December 2026): the text his mind would be given before every message so that he answers as Nietzsche, who knows his own life up to his death in 1900, remembers it clearly up to January 1889, and learns the rest by reading and asking. Nothing reads it and it has not been tested. See "His character (draft)" |
| `test-pictures\` | Three stock pictures for testing without the camera (1.6 MB), and in `people\` one stock photo of a skier (0.1 MB). Safe to delete |
| `docs\` | `Eyes-story-so-far-2026-12-10.pdf`: everything that happened from 7 to 10 December 2026, in plain language, and `story-so-far.html`, the page it was printed from |
| `LICENSE`, `.gitignore`, `.gitattributes` | The MIT licence, the list of what stays out of the repository, and the setting that keeps every file byte for byte |
| `tests\` | The checks run after each change to the program, and the trials that measure the language model's thoughts and questions (`mind_trial.py`), his answers (`talk_trial.py`, `talk_room.py`), his reflections (`reflect_trial.py`; on Claude Opus 5.5 `reflect_api.py`; on three Ollama models `reflect_ollama.py`, `reflect_kimi.py` and `reflect_kimi2.py`, which get your key through `ollama_key.py`; the design of the installed part, the copy it was built in and its live look are in `reflection\`), his reading (`library_pilot.py`; for the mini English Wikipedia `mini_wikipedia_trial.py`, `mini_wikipedia_trial2.py`, `mini_wikipedia_trial3.py`, `mini_wikipedia_trial4.py`, `mini_person_gate.py`, `mini_text_check.py`, `mini_trial_grade.py` and `people_list_check.py`, with the rules and results in `mini_wikipedia_trial.md` to `mini_wikipedia_trial4.md`, and the readers that were tried in `mini-dev\` to `mini-dev4\`, copies of the program kept as they were tried; nothing starts them; the record of the reading fixes brought into the program is `reader_fixes_2026-12-14.md`) and the book finder (`book_finder_trial.py`, with its questions and results in `book_finder_trial.md`). They use the stock pictures and a throwaway memory, never the camera or his real memory. Safe to delete |

## The repository

Since 10 December 2026 this folder is also a GitHub repository. It is public, so anyone can read it, and it is under
the MIT licence (`LICENSE`). The licence
covers the code and documents in the repository. `docs\` holds a full account of the project up to that day, as a PDF
and as the page it was printed from.

**Not in the repository** (see `.gitignore`); these exist only on this laptop:

- `memory\`, his real memory, which can include small pictures of people. It never goes into the repository.
- `models\`, `.venv\` and `tools\`: downloaded models and software.
- `library\wikipedia\` and `library\titles.sqlite`: the Wikipedia files and the list built from them.
- The book finder's index (`library\books.sqlite`, `library\books-vectors.npy`) and its trial's output, which hold
  or quote the text of his books and letters.
- His letters: `books\letters\` and `books\clean\letters\`. They can be downloaded again (`books\LIST.md`) and cut
  again with `books\clean\how-cut\letters\`.
- The book texts: `books\english\`, `books\german\`, `books\clean\english\` and `books\clean\german\`. They can be
  downloaded again (`books\LIST.md`) and cut again with `books\clean\how-cut\`, whose line ranges fit only files with
  the fingerprints in `how-cut\source-sha256.txt`.
- `test-pictures\`.

So the repository is not a backup of him.

## Known limits

- The guide model is wrong sometimes, and it can be very sure and still wrong. It can name a part or a patch of background after the object next to it (the road under a car as "car", snow as "ski"), so check the outlined names.
- It has been tested on three sample photos (a car, two cats, a skier). No test has used the camera. One photo of one person is all that is known about people.
- On the skier photo it called her "person" by its own choice, at 63% and 75% sure for the two outlines he cut. That is under the 80% line, so she stayed under "He wants to know", as two questions with the guess "person". Asked directly about smaller areas of her, outside the program, the model answered with what she wore ("beanie", "jacket", "scarf", "glove").
- When its answer for a region is exactly a word such as "man" or "woman", the program turns it into "person". The model never gave such an answer in the test, so that rule has only been checked with made-up answers. It does not catch longer answers such as "human face" (his library does take those for a person, see "His library"). Either way the guide model cannot tell one person from another: only you can name who someone is.
- Its short descriptions are kept in `things.json` and on the pages. If a person is in view, a description can say what they look like. On the skier photo one read "woman in red jacket and striped beanie on snowy mountain", and a line like it ended up on the page for "ski".
- His questions are hit and miss. In the trial about 8 of 12 were sensible, and in the full test runs about half of the 11 he wrote were. Good ones: "What does Mimi do when she is not sleeping?" and "Does Omar have a favorite ski spot?". Weak ones: "What is the color of this car?", which the guide model's description had already said, "What does the car smell like when it is parked?", and "Does my guide still need to know more about this car?". Skip the poor ones.
- A simple check drops a question that mixes up "I" and "my" or nearly repeats an earlier one. It cannot tell a dull or odd question from a good one.
- He asks 4 questions about a name and then never again, even on another day. To teach him more about a name after that, open it and tell him yourself.
- A thought says back what you typed. It can be a near copy, and an instruction can come out word for word: from "The sample catalogues are there. Dont take any without asking Maryam." he wrote exactly that.
- A thought can be wrong when what you typed is a fragment or not about the thing. See "On real notes it did worse" above. Whole sentences about the thing itself work best.
- A thought can leave things out. It is one or two sentences, and with six things told about a projector his thought kept two of them. In the full test run a second answer about the car left no trace: the new thought was word for word the old one. In another run, with the same two facts typed as notes, the thought held both, and in the last full run the second answer was taken up as well ("…and it is blue, bought by my guide's father in 1998").
- Only the last 6 things told are shown to the language model, and of each only the first 200 characters. A thought that runs past about 60 words is cut off, and a cut-off thought is dropped.
- A short answer that only makes sense with its question can come out turned round. For "What is behind it?" answered with "The street.", the model wrote "It is behind the street" in 11 of 30 tries at a looser setting. At the setting the program uses it got that page right, but that is one page.
- The swap of "I" and "my" is word for word and knows nothing else. Everyone who types becomes "my guide", so with two guides he cannot tell whose desk "my desk" is. It takes "US" in "the US" for "us". It knows English only.
- A simple check drops a thought that still says "I", "my" or "we" about anyone but him. It cannot tell a wrong thought from a right one. When a thought is dropped, an older thought stays, marked as older. If there was none, he has none about that name until you tell him more.
- His thoughts were measured on 18 made-up pages of the kind an office guide might type: 12 for the bar and 6 more with up to six things told. On real notes there are only the two thoughts described under "His thoughts". There is no way yet to remove a wrong thought, other than telling him more so that he writes a new one.
- The check that keeps a person's looks from the language model only searches the guide model's description for people words. A description without one, such as "red jacket and striped beanie", would be passed on if you gave that part a person's name.
- His questions and thoughts have been tested on the stock pictures only (the car and cats in full, the skier once, read as text). No test has used the camera. The tests ran with 4 seconds between questions; the 45 seconds he really waits has not been run.
- He looks a little slower while the guide model or the language model is answering. On the stock pictures with all three models loaded and his library open he usually looked 6 times a second. In the last two full test runs (22 December), 1 of 167 and 5 of 165 seconds dropped below 4 looks, the lowest 2. That passes the line written down before the run (fewer than 1 second in 10 under 4), but he does still dip. With all three loaded he uses about 3.9 GB of the graphics chip's 6 GB; his library adds nothing to that.
- What he reads is about the word, not about the thing in front of him. Name your cat "Tiger" and, if the guide model did not see an animal there, he reads about tigers. The button "This is not about it" takes a page back; nothing takes it back for you.
- Whether a name is someone's own rests on the guide model's look. When it sees a person or an animal, any name but its own word for the thing is taken for a name and not looked up, so "tabby" or "labrador" on a pet is not read either. When it sees neither, or guesses wrong, a person's name is looked up like any word: of 30 such names tried, 13 picked up a page about something else.
- Many everyday words have several meanings in Wikipedia, and for those he reads nothing: "table", "cup", "fan", "keyboard", "printer", "monitor", "speaker", "charger". His first question about them is the usual one.
- He reads only the first paragraph of a page. Where a page puts what the thing is in a list (the page on kettles), he keeps the next paragraph or nothing. A misprint in Wikipedia stays a misprint ("Imade of wax").
- What he keeps of a page can still end too soon at a short form the mends of 14 December 2026 do not reach: a month ("On Sept." where Wikipedia goes on "15 …"), "Super Mario Bros." before "2", and "AD." written without its dots. In the whole Simple English Wikipedia 8 texts end this way before a figure; "Bros." before a word ("Warner Bros. Discovery") is cut too and was not counted. A first sentence with words left out where the page uses a template, or one that runs into a list, gives nothing for the page. A single letter or figure before a full stop does not end a sentence, so two texts are known to run one sentence long. And two sentences would be read as one if the first ended in the word "no." and the next began with a figure (none was found).
- A pointer in Wikipedia can lead to the wrong sense: "blinds" was found under "blind" and gave the page on blindness.
- The words he follows are the ones linked in the first sentences, in the order they come. They can be beside the point: from the page on sticky notes he would follow "Arthur Fry", its inventor.
- The whole English Wikipedia is on the disk and switched off, because one of its texts came out with words missing in the second reading trial. That fault was mended afterwards, but the English Wikipedia has not been tried again. Its file has the size Wikimedia lists for it; no checksum was compared.
- The mini English Wikipedia is on the disk too, and switched off: it read things well in both its trials. The first failed on two blemishes in Wikipedia's own text and one page about a person; the second failed on a sentence the program's own cutter ended too soon; the third failed on people in a random sample and on one text that stopped before a list (see "The mini English Wikipedia" under "His library").
- His reading has been tried on lists of words and in test runs on the stock pictures. No test has used the camera. Claude read and judged the texts alone.
- A reflection can be wrong. The program checks only its form, not what it says. In the tests Kimi now and then gave a conclusion of its own as a fact, or said a little more than it was told (see "Written by Kimi").
- The program does not notice by itself that a name or a note is about a person before it sends it. Where the guide model saw a person or an animal, a name of their own is not looked up, so there is nothing to reflect on. But the plain word "person" is looked up like any other word, and what you told him under it can go. So can a person's name inside a note about a thing. The mark "Keep on this laptop" is what holds them back.
- Notes of the form "one note" or "one note and one answer" were tested on 76 pages. An answer alone, two notes, two answers and long notes were only looked at, one line each, and two of those four lines had a slip.
- The "His mind" tab is not saved: it starts empty each time he is started.
- He cannot be talked to. See "Talking with him".
- He cuts people into parts (face, body) and keeps new views as they move, so in a busy room the count of things keeps rising.
- "Forget everything" is not guarded against a file that another program has open: at that moment he can still close. What he knows is then written down again as he closes, so he has not forgotten it.
- That he could not write his memory down is said only in the black window, not on the page.
- What he has come to expect has been tested on made-up days only, not on a real one (see "What he expects").
- His memory holds 150,000 fingerprints. When it is full he stops keeping new things and says so in the diary. There is no forgetting rule yet.

## Not built yet

His persona (a first draft of his character is written, see "His character (draft)"; nothing uses it) and handing him
passages of his own books and letters (the book finder is built and tested; nothing uses it), thinking across names
(his reflections are about one name at a time; more has not been measured), moving eyes, and voice. Talking
is built but switched off (see "Talking with him").

## For testing

`eyes.py --pictures test-pictures` shows him a folder of pictures instead of the camera. `test-pictures\` holds
three stock pictures with no people in them: a lake, a car and two cats.
`test-pictures\people\` holds one stock photo with a person in it (a skier), kept apart so the usual test
stays free of people. Use `--pictures test-pictures\people` to test on it.
Add `--memory <folder> --port 8766` to keep a test away from his real memory and the running copy.
Add `--guide-log` to print every answer the guide model gives, with how sure it was.
Add `--mind-log` to print the notes the language model is handed and everything it writes back, for his questions and
for his thoughts, and whether each was kept or dropped.
Add `--library <folder>` to use a library kept elsewhere, or `--no-library` to run without one.
Add `--no-reflect` and he never reflects online, whatever the switch on the page says.

The checks in `tests\`, each run on a copy of the program before it is put in place:

| Check | What it covers | Last result |
|---|---|---|
| `guard_test.py` | The page's addresses answer only this computer | 10 of 10 |
| `tell_test.py` | Naming, renaming and joining things | all pass |
| `mind_test.py` | His questions and thoughts, with the language model's text pinned to what was measured | 69 of 69 |
| `mind_view_test.py` | The mind tab, the switch on talking, his library's bookkeeping, whose name it is, how he picks the first sentences (with the reading fixes of 14 December) | 75 of 75 |
| `save_test.py` | Saving while another program has a file of his open: he stays awake, loses nothing, and never leaves files behind that disagree | 53 of 53 |
| `notice_test.py` | His network inside the program: who gets a cell, what he says and asks when something has changed, a file that is open elsewhere or damaged, being cut off, days on which nobody closes him, being started twice | 42 of 42 |
| `library_drive.py` | A run on the stock pictures with the library open and the network blocked: what he reads, what he asks when his library has nothing or too much, "This is not about it", a cat's own name, nothing typed to him taken in, forgetting | 27 of 27 |
| `mind_people.py` | A run on the photo with a person in it, read as text only: his thought and question about "Omar", no description of a person passed on, the name not looked up | 8 of 8 |
| `mind_drive.py` | The long run: questions, answers, thoughts, reading, the mind tab, forgetting, speed and room | 39 of 39: 6 looks a second in the middle, 1 of 165 seconds under 4, 3,933 MiB at most |

These results are from the evening of 22 December 2026, on the program as it was installed until 29 December, with his network.
The three long runs were made on a copy, which was then put in place unchanged (its fingerprint was compared), and the
six quick checks were run again on the installed program. In those runs he had no days behind him, so his network had
nothing to say in them; what it notices is covered by `notice_test.py` and by the made-up rooms. Two faults came up on
the way and were mended before it was put in place. His network could have been lost when another program had its file
open at the start. And he could be started twice without a word; whichever window was closed last then wrote its memory
over the other's, so that something told to him in the first could be lost.

On 29 December 2026 the same nine checks were run on the separate copy in which Kimi writes his reflections, with
reflections off, and came out the same (the long run: 6 looks a second in the middle, 1 of 166 seconds under 4, 3,915
MiB at most). That copy was put in place unchanged the same evening (the fingerprints of its files were compared). The
six quick checks, `reflect_test.py` and `ollama_key_test.py` were then run again on the installed program, with the same
results. `mind_test.py` had first fallen to 68 of 69, on the program installed before as well. The cause was the check, not the
program: two questions of his were waiting for you, the check had made a third, and with three waiting he asks nothing
new, so there was nothing to look at. The check now sets waiting questions aside in the copy it works on. Four more
checks came with that copy: `reflect_test.py`, `reflect_drive.py` and `reflect_live.py` (see "Written by Kimi" above), and
`ollama_key_test.py` for the place where your key is kept (54 of 54). `ollama_standin.py` plays ollama.com for them on
this laptop.

**The change to his saving,** on 22 December. Before it, he closed when another program had a memory file open just as he wrote it, and could leave two files behind
that disagreed; he then stumbled when he next saw the newest thing. Now he goes on (see "Start"), and files that
disagree are put right when he opens. On a copy with that change,
two runs on the stock pictures with only his eyes (no guide model, inner voice or library) had `things.json` held open,
once for 12 seconds in the middle and once until he had closed: he did not stumble, and he opened again from what was
left.

**The long run after that change missed one of its 39 checks.** With all three models loaded and the library open, he looked 6 times a
second in the middle and 1 of 167 seconds fell under 4 looks (the lowest had 3); but the graphics card was at 5,240 of
6,141 MiB at most, over the line of 5,000 written down before the run. That check counts the whole card, so the run was
repeated with the use of each program written down: his own share was 3,933 MB at most, as before, and a video editor
that was open took up to 1,683 MB (5,602 for the card). In the first run nobody wrote down what else was open. In the
repeat he looked 7 times a second in the middle, and 5 of 165 seconds fell under 4 (the lowest had 2). So the check
stays recorded as missed. It also shows that such a program beside him leaves the card nearly full. The other lines
were 5 looks or more in the middle and fewer than 1 second in 10 under 4, and both runs kept to them. (The runs before:
on 14 December, 6 in the middle, 1 of 166 seconds under 4, 3,951 MiB; on 8 December, 6 in the middle, 1 of 163 seconds
under 4, 3,933 MiB.)

On 8 December 2026 the page was also opened in a browser on the stock pictures: the mind tab filled in as he worked, "Forget everything"
emptied it (the "are you sure?" box was answered by the test), and "This is not about it" took the page he had read
off the name's box and said so in the mind tab and the diary. Last, the installed program was started once as
`start.bat` starts it, but on the stock pictures and a throwaway copy of his memory: it opened his library by itself and
read about the two names already given. Everything here was run and judged by Claude alone, on the stock pictures.
Nothing was tried on the camera.
