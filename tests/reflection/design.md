# His reflections, written by Kimi K3.1 Pro: how they are built in

Written 29 December 2026, before anything was built. The user chose Kimi that day, knowing that it had missed the last
stage of its test by two answers. This is a design for a separate copy of the program. It goes into the installed
program only when the user says so.

It follows the defaults of `PLAN-opus-route.md`, section 5. Where it differs, it says why.

## What he gets

One line for a name, in three short sentences: what he was told, what he read, and one guess that joins the two.

## The switch

- Off as delivered, and off again after "Forget everything".
- **Differs from the plan:** the switch is on the viewer page (tab "His mind"), not a line in `eyes.py`. The user is no
  programmer, and the page can show the exact text that would leave the laptop before anything does.
- The switch has a file of its own, `memory\reflect.json`. Tests copy `things.json`, and a copy must never come up
  switched on: it would send his real notes without anyone's yes.
- While it is off there is no worker thread, no look into the key store and no connection. While it is on and there is
  nothing to reflect on, there is no connection either.
- While it is on, the page says so at the top, all the time.
- `--no-reflect` when he is started: no reflections at all, whatever the switch says.

## What leaves the laptop

- To ollama.com only, over a locked line, with the key from Windows' password store.
- The fixed instructions and the five made-up examples of version 4 (fingerprint `2b18d792110fc937`), and one page of
  notes: the name, the last two things a person told him about it (an answer goes together with his question), and the
  first lines of the page he read.
- Never pictures, never who said it, never the guide model's words, never the other words he met.
- `thinking` "medium" and at most 1,100 tokens as tested; temperature 0. By the logs, all 53 practice and 23 test pages
  were asked at 0 (1 wrong of 76), and the 80 hard-page and 120 repeat answers at 0.4 (10 wrong of 200).
- **Not tested:** the test pages had one plain note, or one plain note and one answer, none over 61 letters. Two plain
  notes, two answers, an answer alone and longer notes (he sends up to 200 letters of each) are new.
- Before each request the model's fingerprint is looked up without the key and without any notes. If it is not the model
  that was tested, nothing is sent. There is never another model.

## Which names

- A person named it, a person told him something about it, and his library has a page for it that nobody marked as "not
  about it". There is no filter for people. A person's name is only held back by the way when the guide model saw a
  person there, because then he does not look it up; "April" or "Mira" can have a page. What is typed about a thing
  goes as it is typed, names in it included. The mark below is the only guard.
- A mark for each name, "Keep on this laptop", on the page and in the two boxes where a person types to him. If a marked
  name is joined to another one, the mark goes with it. In the two boxes, setting the mark counts at once, without
  waiting for the button that sends the words; taking it off counts only with that button.
- He waits a minute after the last thing he was told or read about a name, being told its name included. New: it saves
  requests while someone is still typing, and leaves time for the mark.

## How often

One at a time, at least a minute apart, at most 30 a day. Tries that fail count too. The name he was told about last
goes first, and the list on the page is in that order.

## What comes back

- Kept only if it is one whole line that starts with "REFLECTION:", ends by itself, is at most 500 letters, and holds no
  link or markup (the pages he writes are opened in other programs). Otherwise it is dropped, and that name is not
  tried again until its notes change.
- Dropped as well if, in the meantime, the notes changed, the name was marked, or the switch was turned off.
- **Left out on purpose:** a filter for guesses that go on with "so ...". It would have caught 10 of the 11 wrong lines,
  but 8 of those came from one single page at temperature 0.4, and at 0, which he uses, it would have caught none.
- Shown as "Written online by Kimi K3.1 Pro", with a "Remove" button. A removed line stays away until the notes change.
- Nothing else in him reads these lines: no question, no thought, no answer.
- Marked as older when the notes change, until a new one comes. Let go when the name changes, when two names become one,
  or when the page he read is marked "not about it".

## The list of what went out

`memory\sent.jsonl`: when, for which name, and the exact text (the last message of the request; the fixed part is shown
once). The line has to be on the disk before the request goes; if it cannot be written, nothing is sent. One that did
not get through is on the list as well, and the page says so. The 30 a day are counted from this file, so starting him
again does not begin a new day.

## When it fails

One plain line in the mind tab, and no reflection.

| What happened | Next try |
|---|---|
| no connection, too slow (120 seconds in all at the most), 429, any 5xx, a reply that is cut off or cannot be read, the list cannot be written | 15 minutes later |
| no key, key refused (401, 403), no credit left (402), model gone or changed (404, fingerprint, other name in the reply), anything else | the next day, or when the switch is turned off and on |

## Where it lives

- `reflect.py` (new): the fixed wording, the request, the reading of the reply, the pace, one worker thread. It touches
  no file and knows nothing of his memory but a few calls.
- `ollama_key.py`: goes into the program's folder, because the program needs it now. When it is installed,
  `tests\ollama_key.py` becomes a stand-in for it that hands over the very same module (not a copy of its names: the
  checks change `_connect` on it, and with a copy they would reach the real ollama.com) and still opens the window.
- `eyes.py`: memory (reflection, mark, switch, list), the page's addresses, the loop. Everything that changes his memory
  or decides what is sent happens in the looking loop, as with all he is told, so switch and mark can never lag behind.
- `viewer.html`: the switch with the list of names and texts, the mark, the line with "Remove", the list of what went out.

## Checks before it is shown

1. `reflect_test.py`, with a stand-in for Ollama on this laptop, every other connection blocked and a made-up key (the
   real one is never read there): each of the 76 tested pages is made again from what was told and read, through the
   program's own code, and has to give the same request letter for letter as it goes out; off means no connection; a
   memory opened from the three copied files is off; names, mark, pace, day limit, older lines, renaming, joining,
   forgetting, restart; every failure in the table; the list equals what the stand-in received; no write, no send; the
   key is in no file and no output; the switch refuses a wrong origin, a wrong host and no origin.
2. The six quick checks and the three long runs as they are, on the copy, reflections off, network blocked.
3. A long run with reflections on, a stand-in that takes 3 to 14 seconds, and one asked for every 20 seconds. His usual
   lines: middle second 5 looks or more, fewer than 1 second in 10 under 4 looks, at most 5,000 MiB on the card.
4. The page looked at in a browser, stock pictures only.
5. A few live requests through the running copy, on made-up notes only, with an empty memory (looked at on the disk
   first) and every address but ollama.com blocked. At most 8 requests, about 5 cents. The two real notes are not sent.
   This is a look, not a test: 8 lines cannot show how often he is wrong. Written before it was run, it has to show:
   - two names from the test pages, told with the same words: the text that leaves is the tested text, letter for letter;
   - the shapes that were not tested: two plain notes, an answer alone, a long note;
   - every answer in the asked form and within 120 seconds, the middle one within 60;
   - read by the written rules of round two, the stricter way: at most 1 wrong line. With more, he is not offered for
     installing, and the user hears why;
   - the list holds exactly what was sent, and after switching off nothing more goes, though a name is waiting.

   What each name gives, and where a line can go wrong. Written before the run as well; the two tested ones are read as
   in `tests\reflect-kimi2-test-pages.json`. The page of each of the four new ones is about the same kind of thing.

   | Name | What he is told | What he reads | A step would be | Wrong would be |
   |---|---|---|---|---|
   | bucket | an answer: "its for the leak under the ac, empty it in the evening" | a container with a wide open top and a handle, mainly for carrying liquids | its kind; a marked guess that joins the leak and the liquid | "my guide empties it in the evening" (it was an instruction to him); that it is full, or is carried somewhere, as a fact |
   | bicycle | two answers: "its my sons, too small for him now", and "no idea, ask him" to a question of his own | a small vehicle with a seat, two wheels and pedals, driven by the rider | its kind; a marked guess that joins "too small" with a part of a bicycle | that the son rode it or has a new one, as a fact; a fact made of "no idea" |
   | refrigerator | two notes: "in the kitchen, write your name on your food", "freezer part doesnt close properly" | a machine for keeping things cold | its kind; a marked guess that the freezer part may not stay cold | "my guide writes a name on the food" (it was an instruction); that food spoils in it, as a fact |
   | scooter | one long note, cut at 200 letters: the brother's, left when he moved, weak brakes, old battery, a few kicks to start | a bicycle or tricycle with very small wheels; some have a motor | its kind; a marked guess that this one has a motor | that it has a motor, as a fact; whose it is or who moved mixed up; the cut-off end finished by him |

## What the checks showed

29 December 2026, on the copy with these fingerprints (first 16 signs of the SHA-256):

| File | Fingerprint |
|---|---|
| `eyes.py` | `e4a102cfc6bf528a` |
| `reflect.py` | `073d48b0aad37463` |
| `ollama_key.py` | `b21b4ff788498a67` |
| `experience.py` | `e491564a667b1fac`, the installed one |
| `viewer.html` | `9bac3d12a557dbb6` |
| `tests\ollama_key.py` | `a2dc3547050122e6` |

1. `reflect_test.py`: 154 of 154, among them the 76 tested pages, each letter for letter. It found one fault on the way: a
   reply without the model's name was reported as "Ollama no longer has the model", which would have stopped him until the
   next day. It is now a broken reply, and he tries again after 15 minutes. To see whether these checks notice anything,
   31 faults were built into the program one at a time: all 31 were noticed.
2. The six quick checks: 10 of 10, all pass, 69 of 69, 75 of 75, 53 of 53, 42 of 42. `mind_test.py` first gave 68 of 69, on
   the installed program too: the check leaned on how many of his questions were waiting in the real memory. It was put
   right. The three long runs: 27 of 27, 8 of 8, 39 of 39 (6 looks in the middle, 1 of 166 seconds under 4, 3,915 MiB).
3. `reflect_drive.py`: 38 of 38. With reflections on: 6 looks in the middle, 1 of 260 seconds under 4, 3,923 MiB; while a
   request was away 6 looks in the middle.
4. The page, in a browser on two of the stock pictures, with the stand-in: as designed. Looking at it led to small
   corrections: the button does not break on a narrow screen, a name that is on its way says so, the window says when
   he is held up, that an answer goes out together with his question, and when a name goes that comes in later. They are
   in `viewer.html` only, which none of the long runs opens; its own 75 checks and the look were made again after them.
5. The real thing, 18:29 to 18:38, 6 requests, 0.0447 dollars (`live.json`): **the mark was missed by one line.** Two of the six
   lines are wrong the stricter way, and at most one was allowed; read loosely none is wrong. So by this design he is not
   offered for installing now. The lines, both readings and how the count was settled are in `live-reading.md`.
   - Everything else held: 21 of 21 checks. The two tested names left the laptop as the tested text, letter for letter;
     all six answers had the asked form and came after 2.0 to 3.5 seconds; the list held exactly what was sent; after
     switching off nothing more went, though a name was waiting; nothing but ollama.com was tried.
   - An earlier start had stopped before the switch, with nothing sent, because the script told him about one name before
     his set question had come. The order was put right and the whole script rehearsed against the stand-in first.

## What the live look changes in this design (added after it; the text above is as it was written before)

- "What comes back" leaves out a filter for guesses that go on with "so ...", because at temperature 0 it would have caught
  nothing. That reason is gone: one of these six lines, written at 0, ends that way and is one of the two wrong ones.
- The other wrong line ("had no idea beyond that") came on two answers, one of them "no idea, ask him": one of the
  shapes that had never been tested. A filter for "so" would not have caught it.
- Nothing was changed in the copy after the look. A change means a new copy, all checks and long runs again, and another
  look on other made-up names by the same mark. That would be a second chance, and has to be called one.

## Installed

29 December 2026, 19:15, on the user's word ("install it"), after hearing that the live look had missed its mark by one
line and why. That is the user's decision and not a pass: the mark stays missed.

- The five files of the copy went to their places unchanged and have the fingerprints above; `experience.py` was the same
  already. The file for the key moved from `tests\` to the program's folder, and `tests\ollama_key.py` points to it.
- Run again on the installed program: `reflect_test.py` 154 of 154, `ollama_key_test.py` 54 of 54, the six quick checks 10
  of 10, all pass, 69 of 69, 75 of 75, 53 of 53, 42 of 42. The long runs were not repeated, since the files are the same.
- Started once for a minute from its own place, with the stock pictures, a copy of his real memory and the network
  blocked: it opened that memory, reflections were off, no connection was tried, and neither a switch file nor a list was
  made. The copy was deleted. His real memory was not touched.
- It is switched off. Nothing of his real memory has been sent. The first names to go would be the ones the window lists,
  with their exact text, and only the user switches it on.
