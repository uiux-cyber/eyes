# His own growing network: design, and the pass marks written before any code ran

Written on 22 December 2026, before the network or its made-up days existed. The user said: "like humans do - the
neurons increase with time and new learning. We can develop Neural Network for him that he can develop by his own", and
then "yes, build it and test it in a separate copy". Nothing here is in his program.

## What it is for

He should come to expect things from his own experience, notice when something breaks the pattern, and ask about it.
It writes no sentences of its own beyond a few fixed forms, and it does not reason. It is not a language model.

## How it works

- **A cell for each lasting thing.** Parts that share a name share one cell. A cell is added when a thing has lasted, and
  let go when the thing has hardly been seen for a long time.
- **Time cells.** Parts of the day, and working day or weekend.
- **Links.** Each cell has a link from every other cell and from the time cells. From what else is in view and the hour, the
  links give how strongly he expects each thing (0 to 1). When he is wrong, the links that misled him are changed a little.
  Links that are of no use fade.
- **Places.** For each cell, where in the view it usually is (4 by 3 fields).
- **Moments.** Once a minute he notes what was in view. He keeps these notes.
- **Sleep.** When he opens or closes his eyes, and now and then between, he goes through old moments again, the same number
  from each day, newer days counting more. Without this, a new day would wipe out the older ones.
- **Surprise.** Only about things known from at least 3 different days, and only when it lasts:
  *missing* (strongly expected, not there), *moved* (far from where it has been), *odd* (there when it hardly ever is).
  When most of what he expects is gone at once he has one surprise about everything, not twenty.
- **People are left out.** A thing the guide model took for a person, or named with a people word, gets no cell. He would
  otherwise build up a record of who is in the room and when. They count only as "something stands in front of that place".

## Made-up days

A made-up room has things that are always there, things with hours of their own, things that go together, things that turn
up now and then, and false sightings. What he "sees" is spoiled the way his real diary shows it: things flicker in and out
(there, half of the gaps were under 84 seconds), people stand in front, and one thing is sometimes taken for two. His eyes
are open 2 to 8 hours a day, and some days not at all.

Practice rooms (numbers 1 to 20) may be used as often as needed to set the network up. **Test rooms (numbers 1001 to
1020) are run once, after everything is fixed.**

It is compared with two simple ways that have no links: **A**, how often each thing is there, and **B**, how often it is
there at that part of the day. If the links do not beat them, the network is not worth having.

## Pass marks for the test rooms

1. **Expecting.** On ordinary days it has not seen, its error (log loss) is at most 0.80 of A's, and no more than B's.
2. **Noticing.** Of the planted changes (missing, moved, odd), at least 80 in 100 are noticed within 15 minutes of
   being there to notice, and at least 70 in 100 of each kind.
3. **Not crying wolf.** On ordinary days at most 1 false surprise per 8 hours on average, and no more than A and B have.
4. **Getting used to it.** A change that stays for good stops surprising him: at most 2 surprises about it in all, and none
   after the fourth day.
5. **Not forgetting.** After 10 days in another room he still knows the first one: on his first day back, its error is at
   most 1.25 times what it was on the last day before he left, and at least 70 in 100 planted changes are noticed.
6. **Growing and settling.** Every lasting thing gets a cell; over the last 5 of 25 ordinary days the number of cells
   grows by at most 5 in 100.
7. **Cost.** At most 5 ms for a moment, 10 seconds for a sleep, and 5 MB on disk after 60 days.
8. **Housekeeping.** Saving and opening gives back the same network; naming, joining, renaming and forgetting are followed.

All eight must pass. A miss is reported as a miss. Made-up days can show that the network works as meant. They cannot show
how good it will be in his real room.

## Changed on 22 December 2026, after one practice room and before any test room

- **The made-up days.** The first version let every thing flicker, with half the gaps under 84 seconds. His diary, looked
  at thing by thing, shows two kinds instead. Twelve settled things (window, curtain, chairs, lamp ...) were in view 99 in
  100 of the time in the last session and never dropped out for 20 seconds or more, ten of them known for 44 to 68
  minutes or part of the same view. The rest are fickle: in view 0 to 16 in 100 of the time and back again every 2 to 5
  minutes; many of them are people and hands. So a made-up room now has settled things (they drop out at most once in 100
  minutes), two that he sees badly (once in 12 to 50 minutes), and 5 to 9 fickle patches. This rests on 68 minutes in one
  room. The pass marks above are unchanged.
- **Letting go.** A thing seen on one day only is let go after 3 open days, on two days after 10, any other after 40, and
  he never keeps more than 400 cells.

## Changed a second time on 22 December 2026, after practice rooms 1 to 6 and before any test room

This is the second change to the made-up days made after seeing results, and it makes them easier. Why:

- **What was wrong.** Counted without any network, on practice rooms 1 to 20: a settled thing that is there but out of
  sight for 15 minutes or more happens 1.14 times in 8 hours. Nobody who may wait at most 15 minutes (mark 2) can tell that
  from a missing thing, so marks 2 and 3 could not both be met by anything.
- **What his diary says.** Twelve settled things, 542 thing-minutes with his eyes open, and not one dropout of 20 seconds
  or more. The middle estimate for that is 0.13 dropouts in 100 minutes, the highest that still fits is 0.55. The rooms had
  0 to 1, on average 0.5. They now have 0 to 0.25, on average 0.125. How long a dropout lasts is not changed: the diary
  cannot say. The two things seen badly, the fickle patches and the people in front are not changed either.
- **The harsher rooms stay in the test.** The test rooms are run in both forms, once. The easier form is the one the pass
  marks are held against; the harsher form is reported next to it, whatever it shows.
- **A thing that does not come at all on a day it usually does** (3 in 100 days) still counts as a false surprise. That is
  the stricter way. The count without these is given too.
- **Mark 5** is measured over the first room's things only, the same ones before and after. Until now the first day back
  also counted the other room's things, which are easily right because none of them are there.
- **Odd** is now decided by what he has witnessed, not only by the links: a thing is odd when it is there at a time of day
  at which he has looked on at least 4 days and never seen it, although it is there on most days at its own time.

## The network as it is frozen for the test, 22 December 2026

Written after practice rooms 1 to 20 and before any test room. Where the text above differs, this is what is tested.

- **What he has witnessed has to bear out what the links say.** After a few days the links are far too sure. So he also
  keeps, from the moments of the last 30 open days: at which quarters of an hour a thing is always there (on at least 4
  days, on 80 in 100 of the days with one doubtful day added, and then without coming and going), at which it is never
  there (looked on at least 3 days, there on at most 5 in 100), and with which other things it always is (98.5 in 100 of
  the moments, on at least 6 days). A moment in which someone stood in front counts for none of these.
- **Missing:** expected at 0.80 or more, away for 10 minutes, and borne out by the time of day or by the things it always
  is with. He waits 30 minutes when a neighbour vanished at the same time (something stands in front), or when the thing
  slips out of his sight and comes back once a day or more. If he did not see it on the last open day or today, he knows
  by now that it is gone.
- **Moved:** two fields or more from its places for 5 minutes. Once he has said so, the new spot is one of its places.
- **Odd:** expected at 0.30 or less, at a time at which it is never there, although it has a time of its own (there on 70
  in 100 of the days).
- **Everything:** 4 things or more, and 70 in 100 of what he expects, gone for 5 minutes.
- **Letting go:** a thing seen in fewer than 20 moments after 3 open days without it (10 if seen on two days); one seen
  for longer after 12 and 20; anything seen on three days or more after 40.
- **A thing's home** is the field it was in for most of the last day he saw it.
- **A and B get all of these rules too.** Only how strongly they expect a thing differs. That is the stricter comparison.

What the practice rooms led me to expect, written down before the test: marks 1, 2, 4, 5, 6, 7 and 8 met, mark 2 (missing,
75 in 100 against a line of 70) and mark 6 (1.4 in 100, but 5.2 on rooms 11 to 20 alone) close enough for chance to
decide. **Mark 3 will probably be missed**: 0.60 false surprises in 8 hours, under the line of 1 and under B (0.77), but
over A (0.44). A is quieter because it never expects the things that have hours or come together, and so notices nothing
about them. On the things that are always there the network has 0.29 and A 0.32. The mark stays as it was written.

On practice the first days cannot surprise him at all; on the later ordinary days the rate is 0.82.

## Result on the test rooms, 22 December 2026 (run once)

**5 of 8 pass marks met. The network has not passed its trial.** Rooms 1001 to 1020, 476 seconds, the frozen files.

| Mark | Easier rooms (held against the marks) | Harsher rooms (reported beside them) |
|---|---|---|
| 1 Expecting | met: 0.57 of A's error, under B's | met: 0.58 |
| 2 Noticing | met: 89 in 100 (missing 90, moved 98, odd 80); A 56, B 73 | met: 83 (73, 98, 80) |
| 3 Not crying wolf | **missed**: 0.59 in 8 hours, under 1 and under B (0.70), but over A (0.41) | **missed**: 1.00; A 0.81, B 1.10 |
| 4 Getting used to it | **missed**: 39 of 40 lasting changes as wanted, one with 3 surprises, the last on day 7 | **missed**: 35 of 40 |
| 5 Not forgetting | met: 1.01 times the error, 16 of 20 noticed | met: 1.02, 20 of 20 |
| 6 Growing and settling | **missed**: 2 lasting things without a cell; growth -2.2 in 100 | **missed**: 1 without a cell; growth 1.1 |
| 7 Cost | met: 0.2 ms, 1 s, 0.06 MB | |
| 8 Housekeeping | met, with network_test.py (21 of 21) | |

Why, looked up afterwards; it changes nothing about the count:

- **3.** On things that are always there the network has 0.32 and A 0.31. The rest is about things that have hours or come
  together, which A never expects. On the later ordinary days alone: 0.70, A 0.41, B 0.68.
- **4.** Looked up by replaying the rooms (`replay.py`, `replay_all.py`; the same surprises as in the test came back). My
  first note here gave a cause I had not checked, and it was wrong. In room 1009 someone stood in front of the moved thing on
  days 6 and 7, and he was not told that his view was blocked (one time in five he is not). He had already learned the new
  place. Having been moved is not the cause: on days 2 to 8 a moved thing was taken for missing 2.9 times in 100 thing-days,
  and one that never moved 2.5 times. In the harsher rooms 7.1 against 4.7 (10 times and 58 times), mostly dropouts there.
  So this is the false alarm of mark 3 again, falling on that one thing. One other lasting change was never noticed at all.
- **6.** Two evening lamps in one room, in view on one evening only (49 and 78 minutes) in 25 days. They had cells and were
  let go after 12 open days without them, as designed.

Not part of the marks: closed and opened three times a day instead of once (8 practice rooms), false surprises 0.62 against
0.56, noticed 63 of 78 against 67 of 78.

The connected copy (Noticer in eyes.py, not installed). A review found that someone who only had a name ("Omar", nothing
else known), or whom the guide model called by a word outside the list ("skier"), would have had a cell. Now a thing gets
none until the guide model has said what it is, and none when its description mentions a person; the word list is longer,
but no list is complete. The new cases fail on the copy as it was (23 of 27) and pass now. notice_test.py 27 of 27, the five quick checks all pass, and one
run of 215 seconds with all three models on two stock pictures: closed cleanly, 12 cells, 3 moments, before and after that change. The cells for two cats, two
remote controls and two wheels fit what is in the pictures; the three doors I could not match one by one. The made-up rooms
hand him every thing under its right name, which real pictures do not always do, so their rates need not hold in his room. The three long runs
have not been made on it. In the program the network has not yet lived through a real day anywhere.
