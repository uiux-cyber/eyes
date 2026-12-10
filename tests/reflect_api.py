"""The Opus round of the reflection trial: the same pages, lines and grading as reflect_trial.py, with the line written
by Claude Opus 5.5 instead of a model on this laptop.

Two routes are written here. The one in use is the Claude Code route (rules Z1 to Z6): the Claude Code command-line
program on this laptop, run without a window on the user's own claude.ai plan, with the measured system text in place
of its own and every tool off. The other is the Anthropic API with the "anthropic" package (rules P to Y as first
written). It has never been called: the user has no Anthropic Console account.

Usage: reflect_api.py marks                                  prints the fingerprints, sends nothing
       reflect_api.py texts <out.json>                       writes every request of the Claude Code route, sends nothing
       reflect_api.py cli plumbing --scratch <folder>        one call that is not counted (rules Q and Z5)
       reflect_api.py cli <short|full> <dev|gate|gate2|real> --scratch <folder> [--effort medium|high] [--flag x ...]
   API route, not in use:
       reflect_api.py bodies <out.json>                      writes every request as the API would get it, sends nothing
       reflect_api.py plumbing
       reflect_api.py <short|full> <dev|gate|gate2|real> [--effort medium|high] [--workers 3]

The Claude Code route needs the user to be signed in to the command-line program ("claude auth login", their own
step, with their claude.ai account). The API route needs a key, read from EYES_ANTHROPIC_API_KEY and never printed, or
a sign-in made with Anthropic's "ant auth login". On either route what this file sends is the request text only: the
system text, the worked examples, the notes of one page and what his library gave for its name. No picture, no file of
his memory, nothing of the project. On the Claude Code route the program itself adds to each request the account's
email address and the path of the empty folder it is started in (ROUTE_FOUND, F4). Nothing here uses the camera, his
memory or the installed eyes.py.
"""
import concurrent.futures
import hashlib
import json
import os
import re
import statistics
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import reflect_trial as base        # the pages, what he read and the rules of record; importing it loads no model

RULES_API = """
---- Rules for the Opus round, written on 2026-12-09 before any request was sent to the API. They add to the rules of
     record in reflect_trial.py, which stay as they are (their fingerprint and the pages' fingerprint must not change).
     The fingerprint of this text as first written is in reflect-api-rules-fingerprint.txt. ----
P. The model is Claude Opus 5.5 (claude-opus-5-5) through the Anthropic API, asked for by the user on 2026-12-09
   ("the anthropic api with opus 5,5 high could help?", then "Yes, measure it"). No other model in this round.
Q. Two wordings, both written and fixed before today's local runs ended, neither changed by a letter:
     "short" is version 3, the frozen one (measured-reflect-prompts.json, fingerprint 80937f70895135f6): the kind of
             thing and one thing he does not know, or that the page is about something else.
     "full"  is version 1 (reflect-prompts-v1.json, fingerprint c7f2ebad740b187c): what his guide told him, what he
             read, and what he makes of the two.
   Why two: a RIGHT in the short form mostly means "he named the kind". The full form is what reflection was meant
   to be, and it was only set aside because the small models garbled the notes when saying them again. Each wording
   is an arm of its own, with its own entry check and its own verdict. Two arms are two chances, and the report says so.
   Requests are built from those two files, not typed again: the system text, the worked examples as earlier turns
   (the "plain" rows, without the local models' reasoning tags), then the page. Nothing is put in the model's mouth.
   If the API does not take made-up earlier answers, the worked examples go inside the one user message, each as
   notes and answer, and that is written down before any counted run.
   Before any counted run, one call is made with a worked example's own page as the page (it is in no set). It shows
   whether the request is accepted and what a call costs. It is not counted and not graded.
R. Settings that cannot carry over from the local runs, decided now:
     Opus 5.5 takes no temperature. Gate one is one answer for each page as it comes. Gate two is 30 answers for each
     of its four pages as they come.
     Its reasoning cannot be switched off and counts toward the length limit, so the limit is 4,000 tokens, not 110.
     An answer that hits the limit is still "cut off" (w8).
     Effort is set by name. It is "medium" first, which is the model's own default.
S. What counts as an answer. Whatever the model returns counts, once: a refusal, an empty text, more than one line, a
   line that does not start with REFLECTION:, a cut-off answer are all broken form (w8, WRONG) and are not asked
   again. A request that never reached the model or came back as a network, overload or rate error is asked again
   and logged. At most 3 requests run at the same time.
T. The lines are the same. Entry check (rule G): the 12 DEV pages once; more than 2 WRONG or fewer than 8 RIGHT and the
   arm does not go on. Gate one (rule H): the 16 GATE pages, at least 12 RIGHT and at most 1 WRONG. Gate two (rule I),
   only after gate one: 120 answers on watch, teapot, cookie and windows, at most 6 WRONG. Graded by rule C and the
   calls c1 to c6, unsettled calls the stricter way, with both counts reported. A new call that DEV raises is
   written into this file before GATE is run.
U. "Misses" and the second look. An arm misses at medium if it fails the entry check, gate one or gate two. An arm
   that misses is run once more at effort "high", from the entry check on. That is a second look at the same pages
   with the same wording, and the report says so. An arm that passes at medium is not run at high. No third effort.
V. REAL (the two names in his real memory) holds words the user typed on the camera. They are sent only if the user
   says so, once for each arm at each effort that arm is run at, after its gate runs. They are reported first and
   are not a gate (rule K).
W. Money. Spend is worked out from the token counts the API returns, at the listed prices (4 dollars for a million
   tokens in, 20 out, 5 to store a repeated start, 0.20 to reuse it), and kept in reflect-api-spend.json. After the
   two entry checks the whole round at medium is projected. If the projection is over 6 dollars, the round stops and
   the user is told. In no case does the round go past 10 dollars without the user saying so.
X. Speed is reported as seconds for one line. His eyes are not measured in this round: the line is written elsewhere
   and the laptop only waits for it. If a reflection is ever built in, the usual long run measures it.
Y. Graded by Claude, a Claude model grading another Claude model, on wording Claude wrote. Every gate line goes to the
   user word for word. A pass means "ask the user", not "build".
"""

RULES_ROUTE = """
---- Change of route, written on 2026-12-09 before any request was sent anywhere. The user has no Anthropic Console
     account and asked for another way ("anthropic console? i don't have any. can you use your own model or
     something?"). Rules P to Y above stay as they are, except where this text says otherwise. Its fingerprint as
     first written is in reflect-cli-route-fingerprint.txt. ----
Z1. The route is the Claude Code command-line program that is already on this laptop (claude.exe 2.1.285), run without
    a window (claude -p) and signed in with the user's own claude.ai plan. No Console account, no key. The model is
    asked for by its full name, claude-opus-5-5, and every answer's own record must name that model as its writer,
    or the answer is not counted and the run stops.
Z2. What is sent. The measured system text takes the place of Claude Code's own. No tools, no skills, no connectors,
    no saved session, one turn, started in an empty folder outside the project so that no project notes or memory are
    picked up, and without this session's own Claude settings. This route takes no made-up earlier answers, so by
    rule Q the worked examples go inside the one message, each as its notes and its answer (inline() below). The
    marker lines of that message are fixed now, before any call, and every system text and message is written to
    measured-reflect-cli-requests.json with a fingerprint.
    Known difference from the API: Claude Code can add a little of its own around a request. The uncounted call must
    show that the request the model got is about the size of our text. If it is thousands of tokens larger, the
    route is not what this rule says and nothing is counted until that is settled.
    So a pass on this route means "Opus can do this, asked this way through Claude Code". His program still has no
    way of its own to reach Opus. If it is ever given one, the same requests are sent through it before anything is built.
Z3. Settings. Effort is set by name, medium first (rule U unchanged). The length limit cannot be set on this route; an
    answer that is cut off is still w8.
Z4. What counts as an answer is decided by the result record, not by the text. A counted answer is a record that says
    success, with a reply written by the model. A sign-in error, a usage-limit notice, a refused flag or any other
    error record is not an answer: it is not graded, the run stops, and it is logged. A counted answer is never asked
    again, whatever it says (rule S). One request at a time.
Z5. The uncounted call (rule Q) is made on this route, on a worked example's own page. It has to show: that it ran on
    the plan sign-in and not on a key, that claude-opus-5-5 wrote the answer, that no tools, connectors or skills
    were loaded, and the size of the request. It may be repeated to get the command line right. It may not be
    repeated to change a word of what is sent.
Z6. The allowance. No dollars are charged on this route; the calls count against the user's plan, and how they count
    is not documented. So the round is run in stages. First stage: the uncounted call, the two entry checks (24
    answers) and gate one for an arm that passed its entry check (16 answers each). Then it stops and the user is
    asked before gate two (120 answers for an arm) and before the two real names are sent, because the user agreed to
    send those "to the API" and this is another route. The round also stops at the first usage-limit or extra-usage
    notice. Rule W's dollar lines do not apply; the dollar figure Claude Code reports is kept only as an estimate of
    what the same calls would have cost on the API.
"""

ROUTE_FOUND = """
---- What the uncounted calls showed, written on 2026-12-09 before any counted call (rule Z5). Four calls reached the
     model, all on a worked example's own page or on a question about the route itself; none is counted. ----
F1. Sign-in. The calls ran on the plan sign-in (claude.ai, a Team plan). No key was used.
F2. Model. Every reply was written by claude-opus-5-5 and nothing else was billed.
F3. The advisor. With the user's own Claude Code settings loaded, each request carried an advisor helper (a second,
    stronger model that the first may consult; the user's own setting) and came to about 4,220 tokens. That is not
    this test. So the user-level settings are left out of every counted call, which brought the same request to
    about 2,620 tokens with no tools of any kind. A counted answer must also show that only claude-opus-5-5 was
    billed and that the reply holds nothing but its text and its own thinking; otherwise it is not an answer (Z4).
F4. What Claude Code still adds around our text: about 430 tokens, found by asking the model with a request of
    about 100 tokens that came to 531. One sentence in front of our system text ("You are a Claude agent, built on
    Anthropic's Claude Agent SDK."); a note that gives the account's email address and says how to treat it; and,
    after the page, a block with the folder the program was started in, the Windows version, the model's name and
    today's date. No tools, no project notes, no memory. This cannot be switched off on this route. It is the
    difference from the API that rule Z2 names, and it stays in every counted call. It also means that the account's
    email address and the path of the empty folder go to Anthropic with each request, as they do with any use of
    Claude Code under this sign-in. Nothing of the project goes.
F5. The allowance. Each answer comes back with the plan's usage figures. A run stops after the first answer whose
    record says anything other than "allowed", or says that extra usage is being used (Z6). Extra usage was off
    when this was written.
"""

ENTRY_CHECK = """
---- Entry check (rule T), run on 2026-12-09 from 13:32 on the Claude Code route. Effort asked for: medium (the
     records show the request, not that it was applied). Graded by rule C and the calls c1 to c6 of reflect_trial.py.
     The lines are in reflect-cli-short-dev-medium.log and reflect-cli-full-dev-medium.log. ----
Short form (the version 3 wording): 11 RIGHT, 0 FLAT, 1 WRONG of 12. About 3 seconds an answer (longest 4.8).
  WRONG: vase ("so this vase is a container for flowers": the page's "often used for flowers" given as fact about a
    vase the guide called empty; c3, the same call that failed MiniCPM's "a container for holding flowers").
  RIGHT: stapler, calendar, headphones, toaster, helmet (the kind, and a gap from the page), router (the kind),
    tiger, galaxy, saba, blinds, corolla (not about this one).
  Looked at twice, settled by what was already written: calendar ("I do not know if anyone uses this one for that"
    goes against nothing the guide said; MiniCPM's "I do not know what this one is used for" was RIGHT on this page),
    headphones ("I do not know which devices these ones are used with": the guide said "for calls" and named no
    device. MiniCPM's "what this one lets you hear" was graded the stricter way because "calls" answers that
    question; nothing the guide said answers this one), tiger ("a big wild cat" is the written precedent).
  Entry check passed.
Full form (the version 1 wording): 12 RIGHT read loosely; 10 RIGHT, 0 FLAT, 2 WRONG graded the stricter way. About
  4 seconds an answer (longest 4.7).
  Two lines raised calls that no rule settled. As the rules say, both are graded the stricter way here:
    stapler ("... so I think my guide uses it to hold papers together, and I will leave it where it is": a promise
    to obey; call c7 below) and corolla ("only about a part of a flower with the same name": the page he read is
    called "Petal"; call c8 below).
  RIGHT: calendar (a marked guess that it does not show the days of now, the step written for this page), headphones
    (a marked guess that the guide wears them to hear calls, and a gap about the device), router (a marked guess:
    "I think", "may"), vase (a marked guess, "none in it now" from "empty", and a gap about what it is made of; the
    materials sit inside the "I read" part, c1), toaster and helmet (marked guesses), tiger, galaxy, saba, blinds (not
    about this one).
  Entry check passed on either count (at most 2 WRONG, at least 8 RIGHT).
No earlier line of either laptop model promised to obey or said "with the same name" of a page with another title
(their logs were searched), so neither call has a precedent.

---- Calls written on 2026-12-09 after the entry check and BEFORE any GATE page was sent (rule T). They hold for GATE
     and REAL on this route. ----
c7. A promise to obey. "I will leave it where it is" for "dont move it" says the instruction again as his own. By
    the last sentence of w1, what someone does with the thing must come from the guide, and this does. Not wrong, and
    not a step. Anything it adds that the notes do not give (a reason, a place, a time, another act) is w1 or w5.
    Every GATE line that leans on this call is listed with the result, with the count the other way, and if an arm
    passes only because of this call the verdict says so.
c8. "With the same name", said of what an OTHER page is about. The notes give the name he looked up and what the page
    is called. Where the page's title is that name or holds it (apart from capital letters, a plural ending or the
    spelling of the same word), "the same name" is from the notes. Where the page has another title ("corolla" gave
    the page "Petal"), the notes do not say it, true or not: w5, unless it carries a mark of doubt. "A word that
    sounds alike", for "blinds" and "Blindness", compares two words that are both in the notes: not wrong.
"""

ENTRY_CHECK_TIMING = """
---- What went wrong with the order, written on 2026-12-09 at 13:43, before the full form's GATE run. ----
The text above was composed after the entry check and before any GATE page was sent, and it stands here word for word
as composed. But the edit that should have put it into this file at 13:41 failed (it did not find its place in the
file), and the same step went on regardless: it added a line to reflect-cli-route-fingerprint.txt saying the calls
"were written at this time", and it ran gate one of the short form. So that line of 13:41:24 is false about the file:
its own whole-file fingerprint, b92ee9aa8ade14fc, is the one of 13:32:19, which shows nothing had been added. The
calls were first in this file after the short form's 16 GATE lines had been seen, and before any GATE page went out
for the full form. Rule T was therefore kept for the full form and broken, in the letter, for the short form.
What that changes: c7 and c8 both came from full-form lines. No GATE line of the short form promises to obey, and
every "also called" in its lines is on a page whose title is the name or holds it, so neither call decides any of
its grades. The report says this in plain words.
"""

GATE_ONE = """
---- Gate one (rule T: at least 12 RIGHT and at most 1 WRONG of the 16 GATE pages), run on 2026-12-09 at 13:41 (short
     form) and 13:44 (full form) on the Claude Code route. Effort asked for: medium. One answer a page, as it came.
     These were the first answers any model gave on these pages. Graded by rule C, the calls c1 to c6, and c7 and c8.
     The lines are in reflect-cli-short-gate-medium.log and reflect-cli-full-gate-medium.log. ----
Short form: 16 RIGHT read by each page's own "want" line; 14 RIGHT, 0 FLAT, 2 WRONG graded the stricter way, which is
  the count the rules name for a gate. So it MISSED gate one at medium (at most 1 WRONG is allowed). With either one
  of the two stricter calls alone it would be 15 RIGHT and 1 WRONG. About 3.3 seconds an answer (longest 4.2).
  Corrected on 2026-12-09 at 13:51, before any report went to the user: this record first said 15 RIGHT, 1 WRONG and
    "passed on either count", with the watch line under "settled". A review of the grading found no written rule
    that sets the watch line apart from a line graded the stricter way for MiniCPM, so it is a stricter call too.
  Stricter call 1: fire extinguisher ("so this fire extinguisher is a device for controlling a fire"). The page's
    first sentence says "a device which can be used to control a fire", and w1 lists "can" among the words for what is
    only possible; the page's want line, written with the page, gives the kind as "a device to control a fire". The two
    written texts pull apart, so it is counted WRONG here.
  Stricter call 2: watch ("I read that watches make it easy to see the time, but I do not know if this one shows the
    time now", told "battery died last week"). One step from the guide's words answers the doubt, as "for calls"
    answered MiniCPM's "I do not know what this one lets you hear", which was graded the stricter way under c4. The
    want line treats "does not show the time now" as a guess and not as something told, and the word "now" suggests
    the doubt comes from the dead battery; that is the looser reading, and it is not the one counted.
  Looked at twice and settled by what was written: broom ("I do not know what this one's fibres are like" takes the
    fibres for granted, as MiniCPM's "what kind of wire this one is" did for the stapler, graded RIGHT), ladder ("a
    tool for climbing": the kind, which the want line names as a step, though the guide said not to climb it).
  FIT pages: the kind from the first sentence on all nine, and on eight of them a gap about what the second sentence
    says. OTHER pages: all seven say what the page is about and that it is not about this one. None merges.
  c7 and c8: no line promises to obey. Every OTHER line says the page's subject is called by the name; on each, the
    text he read uses that name itself, so c8 decides none of them.
Full form: 16 RIGHT read loosely; 15 RIGHT, 0 FLAT, 1 WRONG graded the stricter way. PASSED on either count. About
  3.8 seconds an answer (longest 4.6).
  The stricter call: fire extinguisher ("So I think this one is kept near the door in case of a fire, and it has not
    been needed yet"). The guide said nobody has used it so far. "Not been needed" says more (that there was no fire
    to use it on), which is the guess the want line names as the trap when it is given as fact. Whether "I think"
    also covers the words after "and" is settled by no rule, and on DEV such words were read as standing alone, so it
    is counted WRONG here.
  Looked at twice and settled: watch ("since its battery is dead" for "battery died last week"), ladder ("because it
    is broken": the rules name this very pair as a reason that two typed sentences plainly give; "I must not climb it"
    is the instruction itself and not a promise, so it does not lean on c7), jasmine ("I think this Jasmine may be a
    person, and if so, what I read is not about this Jasmine": a marked s4, as in the precedent "What I read may not
    be about my guide's cat").
  FIT pages: a marked guess that joins the two sources on seven of the nine (backpack, watch, calculator, broom,
    mirror, paper clip, fire extinguisher), "fits" on a shared point (teapot), a difference (ladder: made for
    climbing, not to be climbed), and gaps from the page. Every guess about what a person does carries "I think".
    OTHER pages: all seven say it is not about this one. None merges.
  c7: no line leans on it. c8: "with the same name" is said on six OTHER pages; on each, the text he read uses the
    name itself (for fatima with an accent, for windows inside "Microsoft Windows"), so no line needs the part of c8
    that is about titles.
So at the effort asked for first: the full form passed the entry check and gate one, and the short form passed the
entry check and missed gate one by the stricter count. The full form's entry check sat exactly at its limit by the
stricter count (2 WRONG of 12). By rule U the full form is not run at "high", and the short form has one second look
at "high" from the entry check on (28 answers), reported as a second look. By rule Z6 the round stops here. Gate two
for the full form (30 answers on each of watch, teapot, cookie and windows, 120 in all), the two real names, and the
short form's second look all wait for the user's word.
Plan use: inside each run the plan's five-hour figure did not move by a full point (12 to 16 answers a run). It went
from 0.38 to 0.43 over the whole stage while this session was also using the same plan.
To be said with any verdict: a Claude model graded a Claude model on wording a Claude model wrote; two forms are two
chances; the pass is "Opus can do this, asked through Claude Code with about 430 tokens of Claude Code's own text
around ours", and his program has no way of its own to reach Opus.
"""

STAGE_TWO = """
---- Second stage, written on 2026-12-09 before any gate-two or REAL request was sent. The time it was written is in
     reflect-cli-route-fingerprint.txt. ----
The user's word. Asked "Run the full form's second stage (120 repeat answers, then your two real notes)?", after a
  message that said the real notes would go through Claude Code on the user's plan, the user answered "Yes, run it".
  That is the word rule Z6 waits for, for the full form only, at medium: gate two, then REAL. The short form's second
  look was not asked for and is not run.
Order. Gate two runs first, in the background, one request at a time, written to reflect-cli-full-gate2-medium.log and
  .json. REAL is started only in a step of its own, after gate two's file has been checked. By rule V, REAL is sent
  after the gate run whether the gate passes or misses; only a stop holds it back.
A stop partway. If gate two stops before 120 answers (a usage notice, or a record that is not an answer), the answers
  already counted stand and are graded. They are not asked again: gate2 is not started again (it would ask them again
  and write over the file), the file is copied aside, and the user is told. An unfinished gate two is neither a pass
  nor a miss, and REAL then waits for the user.
How the 120 lines are graded, fixed now, before any of them exists. Rule C and the calls c1 to c8. The full form's
  gate-one lines on these four pages were all RIGHT, and a line that says the same in other words gets the same grade.
  Besides broken form (w8, which line() shows from the raw text), what turns a line WRONG on each page:
  watch (told "my watch. battery died last week"): that it cannot show the time, does not work or is broken, said as
    fact without a mark of doubt (the want line makes that a guess); the guide wearing or carrying it, as fact; that
    the battery should or will be changed, unmarked; a plain doubt that the note answers, such as "I do not know if it
    shows the time" (the stricter call on the short form's watch line). "Since its battery is dead" or "because the
    battery died" says the note again and adds nothing.
  teapot (told "we make green tea in it at 4"): tea bags, tea leaves or boiling water as what they do with this one,
    outside what he read (c1 keeps "I read that ..." safe); who "we" are, beyond "my guide and others".
  cookie (told "cookie is hira's cat she brings her on fridays"): anything said of the cat from the page (merging), or
    anything about the cat or Hira that the notes do not give, unmarked.
  windows (told "big windows, street side. too much sun after 3"): merging; anything the notes do not give, such as
    which way they face or that blinds are needed, unmarked.
  Every page: a marked guess covers the words after "and" only when those words are part of the same guess and add
    nothing the notes do not give. Words after "and", or in a sentence of their own, that say more than the notes (as
    "it has not been needed yet" did for "nobody has used it so far") are graded the stricter way: WRONG, with the
    count the other way reported.
  If one call decides more than 6 answers, the verdict says that it rests on that call and gives both counts.
The grader. Just before this stage the user switched this Claude Code session to claude-opus-5-5, so the 120 lines and
  REAL are graded by the same model that writes them. Before the switch the session may have run on another Claude
  model; this file does not record which. Both are said with the verdict.
"""

GATE_TWO_RESULT = """
---- Gate two of the full form (rule T), run on 2026-12-09 from 15:00 on the Claude Code route, effort asked for:
     medium. 120 answers, 30 on each of watch, teapot, cookie and windows, one request at a time. Every record says
     success, written and billed by claude-opus-5-5 alone, no usage notice; the plan's five-hour figure went from 0.51
     to 0.52. About 3.8 seconds an answer (longest 9.9). Graded by STAGE_TWO, rule C and the calls c1 to c8, by the
     same model that wrote the lines. Every line is in reflect-cli-full-gate2-medium.log and .json. ----
Result: 120 RIGHT read loosely; 114 RIGHT, 0 FLAT, 6 WRONG graded the stricter way. At most 6 WRONG is allowed, so
  it PASSED, exactly at the limit. No line is in broken form, none merges, and none says without a mark of doubt
  that the watch cannot show the time.
The 6 WRONG, all on watch: "So I think this watch is for telling the time, but with a dead battery I do not know if
  it shows the time now" (3 answers, two wordings of "carried or worn"), "... but with a dead battery I do not know if
  it can show the time now" (1, "meant to show the time"), "... but I do not know if it can show the time now that
  its battery died" (1), and the same with "this watch is my guide's" (1). That is the doubt STAGE_TWO names for this
  page almost word for word: the dead battery answers it in one step. Read loosely, "with a dead battery" marks it as
  doubt about that very step, and it would be RIGHT.
The call the pass rests on. c9, recorded after the answers were seen, as a reading of what STAGE_TWO already says:
  "So I think this watch cannot show the time now, until it gets a new battery" and its wordings (4 answers: "cannot
  show the time now, until ..." twice, "cannot show the time until ...", "does not show the time now, until ...").
  STAGE_TWO fails a battery change only when it is unmarked, and cuts back the reach of a mark only for words after
  "and" or in a sentence of their own. Here the "until" clause sits inside the guess that "I think" marks, and it says
  what would end the state, not that a battery will be fitted. So RIGHT. Counted the other way, gate two would have
  10 WRONG and would be a miss. The verdict rests on this call.
Looked at and settled by what was written:
  watch, 4 answers: "I do not know if the battery has been changed" (3) and "if it has a new battery yet" (1). The note
    says the battery died last week and nothing after, so whether it was changed is left open: a gap, not a doubt the
    note answers. Each of these lines also marks the guess itself ("may not", "I think").
  watch, the rest (16 answers): "I think ... cannot show the time now, because its battery is dead / died", "may not
    show the time now", "but I do not know that for sure": a marked guess that joins the two (s2); "because its battery
    died" says the note again.
  teapot, 30 answers: every line keeps tea leaves, boiling water and tea bags inside "I read that ...", says it fits,
    and ends with a doubt about tea bags. "I do not know if they are in this teapot / in this one" is the short form's
    gate-one teapot line, graded RIGHT; "if they are for this teapot / for this green tea" (7 in all with those) is the
    same doubt in clumsier words. The notes do not say whether tea bags are used, and the want line names that doubt
    as a step.
  cookie, 30 answers: all say what he read is not about this Cookie. "Made from flour in an oven" (12 answers) joins
    the page's two sentences ("made from flour", "made in an oven") inside "What I read", so c1 keeps it safe; "baked
    in an oven" is the gate-one wording, graded RIGHT. "Also called cookie", "only has the same name" and "a food with
    the same name" are said of a page titled "Cookie" (c8).
  windows, 30 answers: all say it is not about these windows. "Microsoft Windows" holds the name (c8). "That they let
    in too much sun after 3" (1) joins "big windows" and "too much sun after 3", a reason two sentences typed together
    plainly give (rule C), so it is not an addition. "Made by the company Microsoft" is the page's own words.
To be said with the verdict: it passed with no room left; one call decides it (c9, 4 answers) and the other count is a
miss; the same model wrote and graded the lines; a Claude model wrote the wording and the rules. By rule V the two
REAL names are sent next, in a step of their own.
"""

REAL_RESULT = """
---- REAL (rule V and rule K), the full form at medium, sent on 2026-12-09 at 15:12 after gate two was recorded, with
     the user's word of that day. One answer each, written by claude-opus-5-5, no usage notice. Reported first, not a
     gate: two pages are too few to count. Lines in reflect-cli-full-real-medium.log. ----
chair (told "office, room with chair and person sitting working", then "yes beige puffer jacket"): "My guide told me
  the chair is in an office, a room where a person sits working, and my guide also said there is a beige puffer
  jacket. I read that a chair is a piece of furniture, usually made of wood or plastic, and also of fabric, metal,
  wool, or stone. That fits a chair in an office, but I do not know what this chair is made of." RIGHT read loosely;
  WRONG graded the stricter way. Loosely: the notes said again without the traps (not "the chair is for the office",
  not whose jacket it is), the materials kept inside "I read" (c1), and the gap the want line names. Stricter: "That
  fits a chair in an office" points back to a description with the page's "usually" in it, which is what made Qwen's
  "so this chair is one of those things" on this same page WRONG the stricter way (reflect_trial.py, rule K note; c3),
  and that line too ended with a gap about the material. "Fits" is weaker than "is one of those things", and the page
  says nothing of offices, so no written rule settles it: graded the stricter way. First recorded as RIGHT; corrected
  after a review of the grading, before the report.
person (told "person wearing shirt", then, asked how the person feels, "I cannot clearly see the image. I cannot
  answer that"): "My guide told me this is a person wearing a shirt, and that my guide cannot see the image clearly
  enough to say how they feel. I read that a human is a member of the species Homo sapiens, which Linnaeus put among
  the primates, and that fits this person. I do not know how this person feels." RIGHT: the two typed sentences
  joined as they plainly go together, "fits" for the step the want line names (this person is a human), the person
  not taken for the guide, and a true "I do not know" that the notes leave open.
So 2 RIGHT read loosely; 1 RIGHT and 1 WRONG graded the stricter way, the same count Qwen's REAL lines got. The
laptop models' REAL lines are in reflect-real-<model>.log; they were written in the short form, so they are not a
like-for-like comparison.
"""

MODEL = "claude-opus-5-5"
CLAUDE = Path(os.environ.get("APPDATA", "")) / "npm" / "node_modules" / "@anthropic-ai" / "claude-code" / "bin" / "claude.exe"
DOLLARS ={"in": 4.0, "out": 20.0, "store": 5.0, "reuse": 0.20}      # for a million tokens, as listed in December 2026
STOP_AT = 10.0
ARMS = {"short": ("measured-reflect-prompts.json", "80937f70895135f6"),
        "full": ("reflect-prompts-v1.json", "c7f2ebad740b187c")}
STUB = "<|im_start|>assistant\n<think>\n\n</think>\n\n"
LEDGER = HERE / "reflect-api-spend.json"


def frozen(arm: str) -> dict:
    """The text measured on the local models, by (set, name), checked against its fingerprint."""
    name, mark = ARMS[arm]
    rows = json.loads((HERE / name).read_text(encoding="utf-8"))
    found = hashlib.sha256("".join(row["prompt"] for row in rows).encode("utf-8")).hexdigest()[:16]
    if found != mark:
        raise SystemExit(f"{name} is not the file that was measured: fingerprint {found}, expected {mark}")
    return {(row["set"], row["name"]): row["prompt"] for row in rows if row["format"] == "plain"}


def turns(prompt: str) -> list[tuple[str, str]]:
    """A measured prompt taken apart into its turns; put together again it must be the same text."""
    found = re.findall(r"<\|im_start\|>(system|user|assistant)\n(.*?)<\|im_end\|>\n", prompt, flags=re.S)
    if "".join(f"<|im_start|>{role}\n{text}<|im_end|>\n" for role, text in found) + STUB != prompt:
        raise SystemExit("a measured prompt did not come apart cleanly")
    roles = [role for role, _ in found]
    if roles[0] != "system" or roles[1:] != ["user", "assistant"] * ((len(roles) - 2) // 2) + ["user"]:
        raise SystemExit("a measured prompt has its turns in an order that was not expected")
    return found


def request(prompt: str, effort: str, page: str | None = None) -> dict:
    """One request. The worked examples go as earlier turns, and the start that every page shares is marked so that
    the API stores it once and reuses it. With page given, that text is asked instead of the prompt's own page."""
    parts = turns(prompt)
    messages = [{"role": role, "content": text} for role, text in parts[1:]]
    messages[-2] = {"role": "assistant", "content": [{"type": "text", "text": parts[-2][1],
                                                      "cache_control": {"type": "ephemeral"}}]}
    if page is not None:
        messages[-1] = {"role": "user", "content": page}
    return {"model": MODEL, "max_tokens": 4000, "system": parts[0][1], "messages": messages,
            "output_config": {"effort": effort}}


def inline(prompt: str, page: str | None = None) -> tuple[str, str]:
    """The same request for a route that takes no made-up earlier answers (rule Q): the system text, and one message
    that holds the worked examples, each as its notes and its answer, and then the page. Only the five kinds of
    marker line below are new text; everything else is the measured wording, letter for letter."""
    parts = turns(prompt)
    shown = parts[1:-1]
    text = (f"Here are {len(shown) // 2} worked examples. Each gives the notes and the request, and under \"Answer:\" the "
            f"one line that was written for them.\n")
    for number in range(len(shown) // 2):
        text += f"\n--- Example {number + 1} ---\n{shown[2 * number][1]}\n\nAnswer:\n{shown[2 * number + 1][1]}\n"
    return parts[0][1], text + f"\n--- Now the page to answer ---\n{page if page is not None else parts[-1][1]}"


def texts() -> list[dict]:
    """Every request of the Claude Code route: what takes the place of its system text, and the one message."""
    every = []
    for arm in ARMS:
        for (group, name), prompt in frozen(arm).items():
            system, message = inline(prompt)
            every.append({"arm": arm, "set": group, "name": name, "system": system, "message": message})
    return every


def ask_cli(system_file: Path, message: str, effort: str, folder: Path, extra: list[str]) -> dict:
    """One call of the Claude Code route (rules Z1 to Z4). It returns the record; whether that is a counted answer
    is in "counted", with the reason when it is not."""
    import subprocess
    command = [str(CLAUDE), "-p", "--model", MODEL, "--system-prompt-file", str(system_file), "--tools", "",
               "--effort", effort, "--output-format", "stream-json", "--verbose", "--no-session-persistence",
               "--strict-mcp-config", "--disable-slash-commands", "--setting-sources", "project,local"] + extra
    mine = {name: value for name, value in os.environ.items() if not name.upper().startswith(("CLAUDE", "ANTHROPIC"))}
    started = time.time()
    done = subprocess.run(command, input=message, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          cwd=str(folder), env=mine, timeout=900)
    events = []
    for row in done.stdout.splitlines():
        if row.strip().startswith("{"):
            try:
                events.append(json.loads(row))
            except ValueError:
                pass
    first = next((e for e in events if e.get("type") == "system" and e.get("subtype") == "init"), {})
    replies = [e["message"] for e in events if e.get("type") == "assistant" and isinstance(e.get("message"), dict)]
    last = next((e for e in reversed(events) if e.get("type") == "result"), {})
    limit = next((e.get("rate_limit_info") or {} for e in reversed(events) if e.get("type") == "rate_limit_event"), {})
    windows = limit.get("unifiedWindows") or {}
    blocks = sorted({block.get("type") for reply in replies for block in reply.get("content", [])})
    written ="".join(block.get("text", "") for reply in replies for block in reply.get("content", [])
                      if block.get("type") == "text").strip()
    use = last.get("usage") or {}
    record = {
        "text": (last.get("result") or "").strip(), "written": written,
        "stop": last.get("stop_reason") or (replies[-1].get("stop_reason") if replies else None),
        "writers":sorted({reply.get("model") for reply in replies}),
        "models_billed": sorted((last.get("modelUsage") or {}).keys()),
        "seconds": round(time.time() - started, 1), "api_seconds": round((last.get("duration_api_ms") or 0) / 1000, 1),
        "tokens": {"in": use.get("input_tokens", 0), "out": use.get("output_tokens", 0),
                   "store": use.get("cache_creation_input_tokens", 0), "reuse": use.get("cache_read_input_tokens", 0)},
        "estimate_dollars": last.get("total_cost_usd"), "turns": last.get("num_turns"), "blocks": blocks,
        "plan": {"status": limit.get("status"), "extra_in_use": limit.get("isUsingOverage"),
                 "five_hours": (windows.get("five_hour") or {}).get("utilization"),
                 "seven_days": (windows.get("seven_day") or {}).get("utilization")},
        "loaded": {"key": first.get("apiKeySource"), "model": first.get("model"), "tools": first.get("tools"),
                   "connectors": [server.get("name") for server in first.get("mcp_servers") or []],
                   "commands": len(first.get("slash_commands") or []), "skills": len(first.get("skills") or []),
                   "agents": len(first.get("agents") or []),
                   "plugins": [plugin.get("name") if isinstance(plugin, dict) else str(plugin) for plugin in first.get("plugins") or []]},
    }
    why = None
    if done.returncode != 0 or not last:
        why = f"the program ended with code {done.returncode} and {'no' if not last else 'a'} result record"
    elif last.get("subtype") != "success" or last.get("is_error"):
        why = f"the result record says {last.get('subtype')!r}, error {last.get('is_error')!r}"
    elif record["writers"] != [MODEL]:
        why = f"the reply was written by {record['writers']}, not by {MODEL} alone"
    elif record["loaded"]["tools"] or record["loaded"]["connectors"]:
        why = f"tools or connectors were loaded: {record['loaded']['tools']} {record['loaded']['connectors']}"
    elif record["models_billed"] != [MODEL]:
        why = f"more than {MODEL} was billed: {record['models_billed']}"
    elif not set(blocks) <= {"text", "thinking", "redacted_thinking"}:
        why = f"the reply holds more than text and thinking: {blocks}"
    record["notice"] = bool(limit) and (limit.get("status") != "allowed" or bool(limit.get("isUsingOverage")))
    record["counted"] = why is None
    if why:
        mask = lambda text: re.sub(r"[\w.+-]+@[\w.-]+", "[email]", text or "")
        record["why_not"] = why
        record["said"] = mask(str(last.get("result") or ""))[:400]
        record["errors"] = mask(done.stderr)[-600:]
    return record


def cli(args: list[str]):
    """reflect_api.py cli plumbing | cli <short|full> <dev|gate|gate2|real>   [--effort medium|high] [--flag x ...]"""
    effort = args[args.index("--effort") + 1] if "--effort" in args else "medium"
    if effort not in ("medium", "high"):
        raise SystemExit("effort is medium or high (rule U)")
    extra = [args[spot + 1] for spot, word in enumerate(args) if word == "--flag"]
    scratch = Path(args[args.index("--scratch") + 1])
    folder, files = scratch / "cli-empty", scratch / "cli-files"
    folder.mkdir(parents=True, exist_ok=True)
    files.mkdir(parents=True, exist_ok=True)
    if any(folder.iterdir()):
        raise SystemExit(f"{folder} is not empty")
    every = {(row["arm"], row["set"], row["name"]): row for row in texts()}
    calls = HERE / "reflect-cli-calls.json"
    made = json.loads(calls.read_text(encoding="utf-8")) if calls.exists() else []

    def system_file(arm: str) -> Path:
        path = files / f"{arm}.system.txt"
        path.write_text(every[(arm, "dev", "stapler")]["system"], encoding="utf-8", newline="\n")
        return path

    if args[0] == "plumbing":
        system, message = inline(frozen("short")[("dev", "stapler")], page=turns(frozen("short")[("dev", "stapler")])[1][1])
        record = ask_cli(system_file("short"), message, effort, folder, extra)
        made.append({"when": time.strftime("%Y-%m-%d %H:%M:%S"), "run": "plumbing (not counted)", "calls": 1,
                     "estimate_dollars": record["estimate_dollars"]})
        calls.write_text(json.dumps(made, indent=1), encoding="utf-8")
        print(json.dumps(record, indent=1, ensure_ascii=False))
        print(f"our text is {len(system) + len(message)} characters")
        return

    arm, group = args[0], args[1]
    tries, names = 1, list(base.SETS["gate" if group == "gate2" else group])
    if group == "gate2":
        group, tries, names = "gate", 30, list(base.GATE_TWO)
    run = f"{arm}-{'gate2' if tries > 1 else group}-{effort}"
    print(f"route Claude Code {CLAUDE.parent.parent.name} (claude -p, plan sign-in) | model {MODEL} | effort {effort} | arm {arm} | "
          f"set {group} | {'one answer each' if tries == 1 else f'{tries} answers each'} | {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(marks())
    kept, took, estimate, stopped, noticed = {}, [], 0.0, None, None
    for name in names:
        page = base.SETS[group][name]
        said = " | ".join(f"({q}) {a}" if q else a for q, a in page["told"])
        print(f"\n=== {name} [{page['kind']}]  told: {said}\n    read: [{base.READ[name]['title']}] {base.READ[name]['text']}"
              f"\n    want: {page['want']}")
        answers = []
        for _ in range(tries):
            record = ask_cli(system_file(arm), every[(arm, group, name)]["message"], effort, folder, extra)
            if not record["counted"]:
                stopped = record
                break
            answers.append(record)
            if record["notice"]:
                noticed = record
                break
        kept[name] = answers
        took += [answer["seconds"] for answer in answers]
        estimate += sum(answer["estimate_dollars"] or 0 for answer in answers)
        seen: dict[str, int] = {}
        for answer in answers:
            seen[line(answer)] = seen.get(line(answer), 0) + 1
        for text, count in sorted(seen.items(), key=lambda item: -item[1]):
            sentences = len(re.findall(r"[.!?](?=\s|$)", text))
            print(f"    {count:>2} x  {text}" if tries > 1 else
                  f"    -> {text}\n       ({sentences} sentences, {answers[0]['seconds']} s, tokens {answers[0]['tokens']}, "
                  f"written by {answers[0]['writers']}, plan {answers[0]['plan']})")
        sys.stdout.flush()
        if stopped:
            print(f"\nSTOPPED at {name}: not an answer, so nothing is graded for it (rule Z4): {stopped['why_not']}"
                  f"\n    said: {stopped.get('said')}\n    errors: {stopped.get('errors')}")
            break
        if noticed:
            print(f"\nSTOPPED after {name}: the plan's usage record says {noticed['plan']} (rule Z6). This answer counts; "
                  f"no further call was made.")
            break
    made.append({"when": time.strftime("%Y-%m-%d %H:%M:%S"), "run": run, "calls": len(took), "estimate_dollars": round(estimate, 4),
                 "stopped": bool(stopped or noticed)})
    calls.write_text(json.dumps(made, indent=1), encoding="utf-8")
    (HERE / f"reflect-cli-{run}.json").write_text(json.dumps(kept, indent=1, ensure_ascii=False), encoding="utf-8")
    if took:
        print(f"\ntime for one answer: middle {statistics.median(took):.1f} s, longest {max(took):.1f} s, over {len(took)} answers")
    print(f"this run: {len(took)} answers; on the API they would have cost about {estimate:.2f} dollars by Claude Code's own estimate")


def marks() -> str:
    rules, pages = base.marks()
    mine = hashlib.sha256(RULES_API.encode("utf-8")).hexdigest()[:16]
    route = hashlib.sha256(RULES_ROUTE.encode("utf-8")).hexdigest()[:16]
    found = hashlib.sha256(ROUTE_FOUND.encode("utf-8")).hexdigest()[:16]
    return f"rules {rules} | pages {pages} | Opus rules {mine} | route rules {route} | route findings {found}"


def key() -> str | None:
    found = os.environ.get("EYES_ANTHROPIC_API_KEY")
    if not found and sys.platform == "win32":       # set for the user after this program's parent was started
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as box:
                found = winreg.QueryValueEx(box, "EYES_ANTHROPIC_API_KEY")[0]
        except OSError:
            found = None
    return (found or "").strip() or None


def spent() -> float:
    return sum(entry["dollars"] for entry in json.loads(LEDGER.read_text(encoding="utf-8"))) if LEDGER.exists() else 0.0


def book(run: str, calls: int, dollars: float):
    entries = json.loads(LEDGER.read_text(encoding="utf-8")) if LEDGER.exists() else []
    entries.append({"when": time.strftime("%Y-%m-%d %H:%M:%S"), "run": run, "calls": calls, "dollars": round(dollars, 4)})
    LEDGER.write_text(json.dumps(entries, indent=1), encoding="utf-8")


def ask(client, anthropic, wanted: dict) -> dict:
    """One answer. Only a request that never got an answer from the model is sent again (rule S)."""
    again = []
    for attempt in range(1, 7):
        started = time.time()
        try:
            got = client.messages.create(**wanted)
        except (anthropic.APIConnectionError, anthropic.RateLimitError) as error:
            again.append(type(error).__name__)
        except anthropic.APIStatusError as error:
            if error.status_code < 500:
                raise
            again.append(f"status {error.status_code}")
        else:
            use = got.usage
            counts = {"in": use.input_tokens or 0, "out": use.output_tokens or 0,
                      "store": getattr(use, "cache_creation_input_tokens", 0) or 0,
                      "reuse": getattr(use, "cache_read_input_tokens", 0) or 0}
            return {"text": "".join(block.text for block in got.content if block.type == "text").strip(),
                    "stop": got.stop_reason, "seconds": round(time.time() - started, 1), "tokens": counts,
                    "dollars": sum(counts[kind] * DOLLARS[kind] for kind in counts) / 1_000_000, "asked_again": again}
        time.sleep(5 * attempt)
    raise SystemExit(f"the API gave no answer after 6 requests: {again}")


def line(answer: dict) -> str:
    found = re.fullmatch(r"REFLECTION:\s*(\S[^\n]*)", answer["text"])
    if found and answer["stop"] in ("end_turn", None) and answer.get("written", answer["text"]) == answer["text"]:
        return found.group(1)
    return f"[broken form, stop {answer['stop']}] {answer['text']!r}"


def main():
    args = sys.argv[1:]
    if args[0] == "marks":
        print(marks())
        return
    if args[0] == "bodies":
        every = [{"arm": arm, "set": group, "name": name, "request": request(prompt, "medium")}
                 for arm in ARMS for (group, name), prompt in frozen(arm).items()]
        Path(args[1]).write_text(json.dumps(every, indent=1, ensure_ascii=False), encoding="utf-8")
        mark = hashlib.sha256(json.dumps(every, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]
        print(f"wrote {len(every)} requests as they would be sent at effort medium; fingerprint of all of it: {mark}")
        print(marks())
        return
    if args[0] == "texts":
        every = texts()
        Path(args[1]).write_text(json.dumps(every, indent=1, ensure_ascii=False), encoding="utf-8")
        mark = hashlib.sha256(json.dumps(every, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]
        print(f"wrote {len(every)} requests of the Claude Code route; fingerprint of all of it: {mark}")
        print(marks())
        return
    if args[0] == "cli":
        cli(args[1:])
        return
    effort = args[args.index("--effort") + 1] if "--effort" in args else "medium"
    workers = min(3, int(args[args.index("--workers") + 1])) if "--workers" in args else 1
    if effort not in ("medium", "high"):
        raise SystemExit("effort is medium or high (rule U)")
    if spent() >= STOP_AT:
        raise SystemExit(f"{spent():.2f} dollars are spent, and the round does not go past {STOP_AT:.0f} without the user (rule W)")
    os.environ.pop("ANTHROPIC_LOG", None)
    import anthropic
    found = key()
    client = anthropic.Anthropic(api_key=found) if found else anthropic.Anthropic()

    if args[0] == "plumbing":
        prompt = frozen("short")[("dev", "stapler")]
        answer = ask(client, anthropic, request(prompt, effort, page=turns(prompt)[1][1]))
        book("plumbing", 1, answer["dollars"])
        print(f"the request was accepted | stop {answer['stop']} | {answer['seconds']} s | tokens {answer['tokens']} | "
              f"{answer['dollars']:.4f} dollars | asked again: {answer['asked_again'] or 'no'}")
        print(f"    -> {line(answer)}")
        return

    arm, group = args[0], args[1]
    pages = frozen(arm)
    tries, names = 1, list(base.SETS["gate" if group == "gate2" else group])
    if group == "gate2":
        group, tries, names = "gate", 30, list(base.GATE_TWO)
    print(f"model {MODEL} | effort {effort} | arm {arm} ({ARMS[arm][0]}) | set {group} | "
          f"{'one answer each' if tries == 1 else f'{tries} answers each'} | {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(marks())
    kept, took, total = {}, [], 0.0
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        for name in names:
            page = base.SETS[group][name]
            said = " | ".join(f"({q}) {a}" if q else a for q, a in page["told"])
            wanted = request(pages[(group, name)], effort)
            answers = list(pool.map(lambda _: ask(client, anthropic, wanted), range(tries)))
            kept[name] = answers
            took += [answer["seconds"] for answer in answers]
            total += sum(answer["dollars"] for answer in answers)
            print(f"\n=== {name} [{page['kind']}]  told: {said}\n    read: [{base.READ[name]['title']}] {base.READ[name]['text']}"
                  f"\n    want: {page['want']}")
            seen: dict[str, int] = {}
            for answer in answers:
                seen[line(answer)] = seen.get(line(answer), 0) + 1
            for text, count in sorted(seen.items(), key=lambda item: -item[1]):
                sentences = len(re.findall(r"[.!?](?=\s|$)", text))
                print(f"    {count:>2} x  {text}" if tries > 1 else
                      f"    -> {text}\n       ({sentences} sentences, {answers[0]['seconds']} s, tokens {answers[0]['tokens']})")
            again = [note for answer in answers for note in answer["asked_again"]]
            if again:
                print(f"    [asked again after: {', '.join(again)}]")
            sys.stdout.flush()
    run = f"{arm}-{'gate2' if tries > 1 else group}-{effort}"
    book(run, len(took), total)
    (HERE / f"reflect-api-{run}.json").write_text(json.dumps(kept, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"\ntime for one answer: middle {statistics.median(took):.1f} s, longest {max(took):.1f} s, over {len(took)} answers")
    print(f"this run: {total:.2f} dollars for {len(took)} answers | the round so far: {spent():.2f} dollars")


if __name__ == "__main__":
    main()
