# His growing network, version two: the plan, written before any of its code ran

The user, 22 December 2026, after version one's trial (5 of 8 marks, `../network_trial.md`): "Build version two". It is built
and tested in this folder only. Version one's files are not touched. Nothing here is in his program.

## What does not change

- **The eight pass marks**, word for word as in `../network_trial.md`. All eight must pass. A miss is reported as a miss.
- **The made-up rooms and days**, and how everything is measured. `made_up_days.py` here is version one's file with other
  room numbers and one more way to compare with (below). A `diff` against `../made_up_days.py` has to show nothing else.
- **A and B get every rule of version two as well**; only how strongly they expect a thing differs.
- The easier form is the one the marks are held against. The harsher form is run and reported beside it.

## The rooms

- **Test rooms: 2001 to 2020.** Nobody has looked at them. They are run once, in both forms, after everything is frozen.
- Practice rooms: 1 to 100, and 1001 to 1020, which version one's test used up. (3001 to 3200 were looked at once, for counting.)
- **New: version one as it was frozen is run on the same test rooms**, as a fourth way, so that the two versions are compared
  on the same days. No mark depends on it.
- Practice is judged by rates over 60 rooms or more, and with A and B, not by passes on 20.

## What went wrong in version one, in numbers from its test rooms (easier form, 2,450 hours)

- **Mark 3 (false alarms): network 180, A 125.** Things that are always there: 98 and 96, so both have the same trouble there.
  The gap is things with hours of their own: 32 that did not come at all that day and 25 that came late or left early,
  together 57. A never expects those. A has 23 of its own about things that belong together, which it calls odd.
- **Mark 4 (getting used to it)** is the same false alarm once more. In 100 days of a thing that stands there he takes it for
  missing 2.5 to 2.9 times. For twenty moved things over days 5 to 8 that makes about two late surprises, so version one
  could pass about one time in eight. Its pass on practice was luck. This needs a rule, not more patience alone.
- **Mark 6:** two evening lamps in view on one evening only, let go after 12 days without them.

## The rules of version two

The numbers may be set on practice rooms. What is said here is what each rule is for.

1. **More patience.** One thing has to be away for about a quarter of an hour, not 10 minutes. (Mark 2 gives him 15 minutes.)
2. **An hour, when he has a reason to doubt his eyes:** a neighbour vanished at the same time, he often loses sight of this
   thing, or it stands in a new place that is not yet one of its usual ones. The last one is the rule for mark 4: after a
   change he is slow to be surprised by that thing again until he has got used to it.
3. **Things with hours of their own** surprise him only when he has seen them that day and they are gone well inside their
   usual hours. That one did not come at all, or comes late, is no longer a surprise. **The price:** he will not remark that the evening
   lamp is not on tonight. A thing that is there whenever he looks may still be missed from the first moment of a day.
4. **Odd** has to last about 10 minutes, not 5: a thing with hours may be early.
5. **Letting go.** What he saw for one minute only is gone after the next sleep. What he saw for less than five minutes goes after 3 open days
   without it (10 if he saw it on two). Everything else stays for 40 open days.
6. **For a real laptop**, which the made-up rooms do not have and the marks do not measure: when most things are gone *or
   have shifted*, the view has changed, and that is one surprise. He has at most a few surprises a day. What a day leaves
   behind is counted once per day, however often he is opened and closed.

## Written beforehand

- **Mark 3 may be decided by chance.** Without the 57 the network has 123 and A 125. More patience lowers both.
- **Mark 6 has a floor.** Of 5,013 lasting things in 200 other rooms, one was never in view in 25 days and two or three for
  so short a time that no such rule keeps them: 0.1 to 0.2 in 20 rooms. The count is not changed for them.
- What the practice rooms lead me to expect is written here before the test rooms are run.

## The rules as they are frozen, written before the test rooms were run

The numbers are at the top of `experience.py`; its fingerprint is in `written-at.txt`. Where these words are more exact than
the six rules above, these count.

**He misses a thing** when all of this is true:

1. He expects it strongly, by the links as they were when he opened his eyes. What he picks up during the day counts from the next day on.
2. He has not seen it for a quarter of an hour, and nobody has stood in front of its place for the last three minutes.
   He waits an **hour** when he has a reason to doubt his eyes: a neighbour that should be there is out of sight as well and nothing
   else in that part of the view is seen (somebody seems to stand in front); or the thing slips out of sight and comes back on most
   days; or it has been in its present place for less than 60 in 100 of its days.
3. What he has seen on other days bears it out, in one of three ways:
   - it is there **whenever he looks**: seen on 6 days or more, there at 9 of 10 openings, hardly ever seen to go. That he misses at
     any time, also when he has not seen it at all today;
   - or he saw it today, and on 4 other days (2, if he hardly ever saw it go) it was there at that time, and on 9 of 10 of them it was
     still there half an hour later than now;
   - or he saw it today, and something it always goes with is there.
4. He has not said so already today, nor on the last day he saw it.

**Moved:** five minutes well away from every place it has had. **Odd:** 13 minutes there at a time when it never was, for a thing that
has a time of its own. **Everything is different:** ten minutes with 7 in 10 of what he expects gone or elsewhere; said once.
Five minutes between two surprises, three at most on one day. **Letting go:** as in rule 5 above.

## What changed on the way, and why

- **"A neighbour vanished at the same time" (rule 2 above) was too blunt.** It silenced 17 in 100 of the planted missing things. He now
  judges whether somebody stands in front by what else he sees there.
- **"There whenever he looks" replaced "seen on every day",** which raised false alarms about things that come late in the morning.
- **Short days.** The made-up days last 2 to 8 hours. In real life his eyes were open for 64 and for 6 minutes so far. A check inside
  the copy of the program showed that the rules, set on long days, would hardly have let him miss anything in one-hour days: he
  always wanted to have seen that time of day before. A thing that is there whenever he looks needs that no longer. And "whenever"
  takes 6 days now, not 4: after four short looks he took too many things for always there.
- **Tried and left out**, each because it gave at most 2 more noticed changes in 100 of one kind and more false alarms: 3 days of evidence in place of 4;
  doubting only things that slip out of sight 1.5 times a day; one exception in ten for "never there"; 12 minutes for odd in place of 13.

## What the practice rooms showed (easier form, whole runs)

No number was chosen on these rooms. But version two was designed after looking at version one's mistakes in 1001 to 1020.

| Rooms | Marks met | Noticed in 100 (missing, moved, odd) | False in 8 hours: network, A, B | Lasting changes told twice or late | Error on the first day back |
|---|---|---|---|---|---|
| 61 to 100 | 8 of 8 | 83 (76, 97, 79) | 0.15, 0.17, 0.32 | 0 of 80 | 1.03 |
| 1001 to 1020 (version one: 5 of 8) | all but mark 7, see below | 88 (88, 100, 75) | 0.10, 0.15, 0.22 | 0 of 40 | 1.02 |
| 3001 to 3040 | all but marks 3 and 6 | 81 (73, 99, 73) | 0.16, 0.15, 0.25 | 0 of 80 | 1.07 |

All three rows are the rules as frozen. In the last row it was 0.16 against 0.15, and two evening lamps had no cell: one was in view for
one minute in 25 days and one never.

- **The test command itself was rehearsed** on rooms 1001 to 1020, version one included: its 40 rows came out exactly as in its own test,
  number for number (`../test-rooms.json` against `practice/rehearsal.json`).
- **The harsher form:** rooms 1001 to 1020 noticed 76 (61, 98, 73), false 0.25 against 0.25 and 0.31; rooms 3041 to 3060 noticed
  76 (67, 98, 65), false 0.28 against 0.22 and 0.32. It misses marks 2 and 3 there.
- **Open for 45 to 90 minutes a day at any time of day,** rooms 3061 to 3084: noticed 66 (75, 100, 24) against A 42 and B 50; false
  0.45 against 0.57 and 0.64. He hardly finds anything odd there: he looks at each time of day too rarely.
- **Opened three times a day,** rooms 3001 to 3016: noticed 76, false 0.13 against 0.12 and 0.19.

## What I expect of the test rooms

Drawing 20 rooms at random from these 100, again and again: mark 2 is met 78 times in 100, mark 3 74 times, mark 4 every time, mark 5
96 times. Mark 6 is met about 88 times in 100, counted on 320 rooms. Marks 1, 7 and 8 I expect to be met. **All eight together: about one time
in two.** So a miss of one mark by a little is as likely as not. It is still a miss, and it will be reported as one.

- **Mark 7 is decided by `cost()` run by itself, directly after the rooms.** Decided now, before the test. In two of six practice runs the longest
  sleep took 11.2 and 11.3 s, in the others 0.7 to 2.3 s. It was caught once more with both clocks running
  (`practice/pauses.py`): 7.4 s by the clock, 0.3 s of the processor's time. The rooms are run behind the user's own programs, and the clock goes
  on while those have the processor. The number from the run among the rooms is reported beside it.
- **Mark 8** also needs all checks of `network_test.py` to pass.

---

# The result (added after the test; everything above this line is as it was frozen, see `practice/plan-as-frozen.md`)

**8 of 8 pass marks met**, on rooms 2001 to 2020, run once on 22 December 2026, 17:10 to 17:20 (`test-rooms.txt`, `test-rooms.json`).
Version one gets 5 of 8 on the same rooms.

| Mark | Version two | Version one on the same rooms | The simple ways |
|---|---|---|---|
| 1 expecting: error, at most 0.80 of A's | 0.196 (0.50 of A's) | 0.198 (0.51) | A 0.389, B 0.354 |
| 2 noticing within 15 minutes, at least 80 in 100 | 87 (170 of 196) | 90 (176 of 196) | A 55, B 69 |
| ... missing, moved, odd, at least 70 each | 88, 97, 75 | 89, 97, 83 | |
| 3 false surprises in 8 hours, no more than A and B | 0.17 (53 in 2,515 hours) | 0.62 (196) | A 0.20 (63), B 0.33 (103) |
| 4 getting used to a lasting change | 40 of 40 told once, none after day 4 | 2 of 40 told twice, one on day 7 | |
| 5 first day back after ten days elsewhere | error 1.04 of before, 18 of 20 noticed | 1.04, 19 of 20 | |
| 6 lasting things without a cell; growth at the end | 0; 0.0% | 1; -0.6% | |
| 7 cost, `cost()` by itself | 0.1 ms a moment, 0.3 s a sleep, 0.06 MB | not measured | |
| 8 housekeeping | 36 of 36 checks, the same after opening | 21 checks of its own | |

Mark 7 among the rooms: 0.2 ms, 0.7 s, 0.06 MB. It would have been met either way.

**What to keep in mind**

- **On false surprises he is level with the simplest way, not better.** On the days between the planted changes, which mark 3 does not count, he had
  0.23 against 0.19 in 8 hours. All days together: one in 43 hours of looking, A one in 41, B one in 26, version one one in 12. What he has over A is
  that he notices 170 of 196 changes and A 108.
- **In the harsher rooms two marks are missed:** noticing 78 in 100 (missing things 65), false surprises 0.36 against A's 0.28. Version one there: 86 and 1.17.
- **The price of the calm:** 3 in 100 fewer changes noticed than version one. He does not remark that a thing with hours of its own, such as the evening
  lamp, did not come at all today.
- **These are made-up rooms.** How he does in the real room, with a real camera, is not known. His eyes have been open on two days so far.
  He needs 3 days before he expects anything of a thing, and 6 before he misses one that is always there from the moment he opens his eyes.

**Two things to set straight about the frozen part above**

- **Which number decides mark 7 was changed after practice, before the test.** The first draft said: the number from the run among the rooms. After two
  practice runs with a sleep of 11 s I changed it to `cost()` by itself. The limits stayed as they were. Both numbers from the test meet them, so the
  change decided nothing.
- **Why a sleep sometimes took 11 s is only half known.** Measured: the sleep was waiting, not computing (7.4 s by the clock, 0.3 s of the processor's
  time). What it waited for is not measured. The frozen part puts it down to the user's own programs. That is a guess. The two watches that ran beside it
  (`practice/pauses.py`), one of them at the same low priority, saw no pause over 1.5 s, so the computer as a whole did not stop.

**In the first program copy** (`eyes.py` `6cef27f38590`, replaced since, see below), 22 December, after the test: the quick checks 10 of 10, all of `tell_test`, 69 of 69,
75 of 75, 53 of 53 and 29 of 29; the three long runs with all his models on the stock pictures 27 of 27, 8 of 8 and 39 of 39. In the long runs he had
no days behind him yet, so his network had nothing to say there. That he notices, says so once and asks is tested in `notice_test.py`, with
made-up days fed into the program copy. Not tested: a real day in front of the real camera.

**Mended before it was put in place** (22 December, evening). Reading the change once more before installing turned up faults around the network.
None is in its rules: `experience.py` is the tested file, byte for byte (`e491564a667b`). All mends are in `eyes.py`.

| What was wrong | What he does now |
|---|---|
| Another program has `network.npz` open when he starts: he began with an empty network and later wrote it over the good one | He says so, notices nothing, leaves the file as it is and tries again every minute |
| A damaged file was overwritten | It is put aside as `network.damaged.npz` |
| His network was written down every 10 minutes: a window closed after 160 seconds left no file at all | Every minute: the same run left 2 moments and 11 cells |
| At closing he went through the day first and wrote his real memory down after it | His real memory comes first |
| Never closed for days, he never went through a day. In 12 made-up days he then knew 0 of the 4 things that were always there, and missed a moved chair | When a new day begins he goes through the last one: the same 12 days gave the same as closing him every evening, 4 of 4 |
| Started with `--no-mind` he still asked about changes | He writes them down and asks nothing |
| Older than the network: he could be started twice on the same memory without a word. A name told to the first copy was gone once the second was closed after it | The second start is refused with the message that was always meant for it |

`notice_test.py` went from 29 checks to 42. The first program copy meets 30 of the 42, the mended one all. On his real records (a copy, counts only)
nothing went wrong: 81 things under 14 names, 12 of them get a cell, 15 are or may be people and get none.

**The program that was put in place** (`connected-copy/`: `eyes.py` `237d94f8b10e`, `viewer.html` `bd822457f333`, `experience.py` `e491564a667b`): the quick
checks 10 of 10, all of `tell_test`, 69 of 69, 75 of 75, 53 of 53 and 42 of 42; the long runs 27 of 27, 8 of 8 and 39 of 39. The logs are in
`runs-in-the-copy/`, without the three that ran on a copy of his real memory.
