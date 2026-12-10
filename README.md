# Eyes

He looks through the laptop camera and tags what is **new** and what he has **seen before**.
When a thing stays or comes back, he asks what it is. A guide model on this laptop answers when it is sure,
and you correct it or answer the rest.
Once a thing has a name from you, he asks you about it and keeps your answers.
From what you tell him about a name he writes one short thought of his own.
He looks each name you give him up in a copy of Wikipedia kept on this laptop, and a tab called "His mind" shows
what goes on in him step by step.
Everything runs on this laptop. Nothing is sent anywhere, and no account is needed.

## Start

Double-click `start.bat`. It opens his eyes and shows what he sees at http://127.0.0.1:8765.
Press Ctrl+C in the black window to close his eyes and switch the camera off. Closing the window
also works, but he can lose the last 5 seconds of what he saw, and the diary gets no "closed his eyes" line.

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
- **Diary**: when he first saw each thing, when he saw it again, what the guide model named, what he was told, what he asked, whether you answered or skipped, what he thought, and what he read.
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

## Curiosity and reflection

What is built is the part that needs no language model:

- He reads about each name you give him, and follows up to two words he met there.
- When his library has nothing about a name, his first question to you says so.
- The mind tab keeps a list of what he does not know yet.

What is not built is reflection written by a language model. It was measured on 9 December 2026, and neither language
model on this laptop wrote it reliably enough. Claude Opus 5.5, which is not on this laptop, passed every stage of
the same test the same day in one of two ways of asking, at the limit (see "The same test on Claude Opus 5.5" below).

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
  message, and otherwise speaks in his own words. His books are now on the laptop, with clean copies that hold
  only his own words in `books\clean\` (introductions and notes by others, one by his sister, cut out and checked; see
  `books\LIST.md`). Nothing hands passages to him yet.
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
| `viewer.html` | The page that shows what he sees |
| `start.bat` | Double-click to start |
| `memory\` | What he has seen and been told: `fingerprints.npz`, `things.json`, `diary.jsonl`, `pages\` (one page per name), and `thumbs\` (small pictures, which can include people in view) |
| `models\` | The vision model (84 MB), the guide model (1.5 GB) and, in `models\mind`, the language model that writes his questions and thoughts (1.5 GB). With the vision model in place he stays offline. If the vision model is missing when he starts, he downloads it again from Hugging Face. The guide model and the language model are never downloaded by the program: without the guide model he asks only you, and without the language model he asks only his fixed first question and writes no thoughts. `models\qwen-trial` holds the larger model that was tried for his thoughts and not used (2.6 GB). Safe to delete |
| `library\` | His library. `wikipedia\` holds the two Wikipedias as downloaded on 8 December 2026 (the copies of 1 December): Simple English (0.4 GB, in use) and English (27 GB, switched off). `titles.sqlite` is the list of titles he looks names up in (33 MB). `fetch_wikipedia.bat` downloads the files and `build_library.py` writes the list. Deleting `wikipedia\enwiki-…` frees 27 GB and changes nothing he does today |
| `.venv\` | The Python environment (PyTorch GPU build, OpenCV, timm, transformers, llama-cpp-python, mwparserfromhell, and `anthropic`, installed for the Opus test's first plan and not used so far) |
| `tools\ant\` | Anthropic's sign-in tool for the Console (version 2.17.0, 54 MB). Downloaded for the Opus test's first plan and not used: nobody signed in with it. Keep it if route B of `PLAN-opus-route.md` is chosen; otherwise safe to delete |
| `PLAN-opus-route.md` | The plan, written on 9 December 2026, for letting him reflect with Claude Opus 5.5: what would leave the laptop, the two routes (Claude Code on your plan, or the Anthropic API), the defaults, and the checks before anything is switched on. Nothing in it is built |
| `books\` | His own books as plain text, downloaded from Project Gutenberg on 10 December 2026 (32 files, about 12 MB): 25 English translations from the early 1900s in `english\` and 7 in his German in `german\`, and copies cut down to his own words in `clean\english\` and `clean\german\` (31 files; made 10 December 2026; how they were cut is in `clean\how-cut\`). Only the clean copies may ever be handed to him, and The Will to Power (three of them) never as a book of his, because others put it together after his death. Nothing reads them yet. `LIST.md` says what each file is, which parts others wrote, and why *The Will to Power* is not a book of his. Safe to delete |
| `character\nietzsche.md` | Draft 3 of his character (9 and 10 December 2026): the text his mind would be given before every message so that he answers as Nietzsche, who knows his own life up to his death in 1900, remembers it clearly up to January 1889, and learns the rest by reading and asking. Nothing reads it and it has not been tested. See "His character (draft)" |
| `test-pictures\` | Three stock pictures for testing without the camera (1.6 MB), and in `people\` one stock photo of a skier (0.1 MB). Safe to delete |
| `docs\` | `Eyes-story-so-far-2026-12-10.pdf`: everything that happened from 7 to 10 December 2026, in plain language, and `story-so-far.html`, the page it was printed from |
| `LICENSE`, `.gitignore`, `.gitattributes` | The MIT licence, the list of what stays out of the repository, and the setting that keeps every file byte for byte |
| `tests\` | The checks run after each change to the program, and the trials that measure the language model's thoughts and questions (`mind_trial.py`), his answers (`talk_trial.py`, `talk_room.py`), his reflections (`reflect_trial.py`) and his reading (`library_pilot.py`). They use the stock pictures and a throwaway memory, never the camera or his real memory. Safe to delete |

## The repository

Since 10 December 2026 this folder is also a private GitHub repository, under the MIT licence (`LICENSE`). The licence
covers the code and documents in the repository. `docs\` holds a full account of the project up to that day, as a PDF
and as the page it was printed from.

**Not in the repository** (see `.gitignore`); these exist only on this laptop:

- `memory\`, his real memory, which can include small pictures of people. It never goes into the repository.
- `models\`, `.venv\` and `tools\`: downloaded models and software.
- `library\wikipedia\` and `library\titles.sqlite`: the Wikipedia files and the list built from them.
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
- He looks a little slower while the guide model or the language model is answering. On the stock pictures with all three models loaded and his library open he usually looked 6 times a second. In the last full test run, 1 of 163 seconds dropped below 4 looks, to 3 (the run before: 3 of 161, the lowest 2). That passes the line written down before the run (fewer than 1 second in 10 under 4), but he does still dip. With all three loaded he uses about 3.9 GB of the graphics chip's 6 GB; his library adds nothing to that.
- What he reads is about the word, not about the thing in front of him. Name your cat "Tiger" and, if the guide model did not see an animal there, he reads about tigers. The button "This is not about it" takes a page back; nothing takes it back for you.
- Whether a name is someone's own rests on the guide model's look. When it sees a person or an animal, any name but its own word for the thing is taken for a name and not looked up, so "tabby" or "labrador" on a pet is not read either. When it sees neither, or guesses wrong, a person's name is looked up like any word: of 30 such names tried, 13 picked up a page about something else.
- Many everyday words have several meanings in Wikipedia, and for those he reads nothing: "table", "cup", "fan", "keyboard", "printer", "monitor", "speaker", "charger". His first question about them is the usual one.
- He reads only the first paragraph of a page. Where a page puts what the thing is in a list (the page on kettles), he keeps the next paragraph or nothing. A misprint in Wikipedia stays a misprint ("Imade of wax").
- A pointer in Wikipedia can lead to the wrong sense: "blinds" was found under "blind" and gave the page on blindness.
- The words he follows are the ones linked in the first sentences, in the order they come. They can be beside the point: from the page on sticky notes he would follow "Arthur Fry", its inventor.
- The whole English Wikipedia is on the disk and switched off, because one of its texts came out with words missing in the second reading trial. That fault was mended afterwards, but the English Wikipedia has not been tried again. Its file has the size Wikimedia lists for it; no checksum was compared.
- His reading has been tried on lists of words and in test runs on the stock pictures. No test has used the camera. Claude read and judged the texts alone.
- The "His mind" tab is not saved: it starts empty each time he is started.
- He cannot be talked to. See "Talking with him".
- He cuts people into parts (face, body) and keeps new views as they move, so in a busy room the count of things keeps rising.
- His memory holds 150,000 fingerprints. When it is full he stops keeping new things and says so in the diary. There is no forgetting rule yet.

## Not built yet

His persona (a first draft of his character is written, see "His character (draft)"; nothing uses it) and his own
books, reflection written by a language model (measured on 9 December 2026: not passed by the
two models on this laptop, every stage passed at the limit by Claude Opus 5.5 in one of two ways of asking, through Claude Code, which his program cannot reach
by itself; see "Reflection: measured, not built" and the part after it; thinking across names has not been measured
at all), moving eyes, and voice. Talking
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

The checks in `tests\`, each run on a copy of the program before it is put in place:

| Check | What it covers | Last result |
|---|---|---|
| `guard_test.py` | The page's addresses answer only this computer | 10 of 10 |
| `tell_test.py` | Naming, renaming and joining things | all pass |
| `mind_test.py` | His questions and thoughts, with the language model's text pinned to what was measured | 69 of 69 |
| `mind_view_test.py` | The mind tab, the switch on talking, his library's bookkeeping, whose name it is, how he picks the first sentences | 70 of 70 |
| `library_drive.py` | A run on the stock pictures with the library open and the network blocked: what he reads, what he asks when his library has nothing or too much, "This is not about it", a cat's own name, nothing typed to him taken in, forgetting | 27 of 27 |
| `mind_people.py` | A run on the photo with a person in it, read as text only: his thought and question about "Omar", no description of a person passed on, the name not looked up | 8 of 8 |
| `mind_drive.py` | The long run: questions, answers, thoughts, reading, the mind tab, forgetting, speed and room | 39 of 39 |

These results are from the evening of 8 December 2026, on the program as it is installed. The three long runs were made
on a copy, which was then put in place unchanged (its fingerprint was compared), and the four quick checks were run
again on the installed program. In the long run, with all three models loaded and the library open, he looked 6 times a
second in the middle; 1 of 163 seconds fell under 4 looks (to 3), and the graphics chip was at 3,933 of 6,141 MiB at
most. The lines written down before the run were 5 looks or more in the middle, fewer than 1 second in 10 under 4, and
at most 5,000 MiB.

The page was also opened in a browser on the stock pictures: the mind tab filled in as he worked, "Forget everything"
emptied it (the "are you sure?" box was answered by the test), and "This is not about it" took the page he had read
off the name's box and said so in the mind tab and the diary. Last, the installed program was started once as
`start.bat` starts it, but on the stock pictures and a throwaway copy of his memory: it opened his library by itself and
read about the two names already given. Everything here was run and judged by Claude alone, on the stock pictures.
Nothing was tried on the camera.
