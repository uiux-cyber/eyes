# Plan: letting him reflect with Claude Opus 5.5

Written on 9 December 2026. **This is a plan only.** Nothing has been built, `eyes.py` is unchanged, and no call has
been made for it. One decision is yours before any work starts: which route (section 3).

## 1. What it would do

When you have told him something about a name and his library has a page for it, he would send those two things to
Claude Opus 5.5 and get back one line of reflection. That line would put what you told him next to what he read and
say what he makes of the two. The "His mind" tab would show it under the name. This is the "full form" that passed
on 9 December (6 wrong of 120 on the repeat test, the limit allowed).

His eyes, his questions and his thoughts stay as they are: they still run on the laptop.

## 2. What would leave the laptop, and what would not

**Would go out, for each reflection:**

- The instructions and worked examples, which are always the same.
- The name.
- What people told him about it (at most the last two things; see section 5).
- The text his library gave for it.

**Would never go out:** pictures, camera frames, his memory files as files, other names, the diary.

**Your words.** Whatever you type about a thing goes to Anthropic once it has a library page. If your notes hold
colleagues' names ("hira's bag", "bilals car"), those names go too. The program cannot reliably spot a person's name
inside a note.

A person the guide model saw as a person and you then named (say "Hira") already gets no library page, so no
reflection is written about them. To keep a particular name on the laptop, you would mark it "keep on the laptop"
(section 5).

**On the Claude Code route only:** Claude Code adds your account's email address and the folder path to every request
(about 430 tokens of its own text). That cannot be switched off.

**With the switch off,** nothing goes out and the program stays fully offline, as it is today. A check would prove
that before anything is installed.

## 3. The two routes

| | A. Claude Code on your claude.ai plan | B. The Anthropic API |
|---|---|---|
| Account | The one you already have, a Team plan seat | A new Anthropic Console account, which you would set up yourself |
| Money | No dollars. It uses your seat's allowance, which is shared with your own Claude chat and Claude Code use. Claude Code's own estimate of the same calls on the API was about 2 cents each. | Pay per use. Estimated from the token counts: about 1 cent a reflection, so about 30 cents a day at 30 a day. |
| Sign-in | `claude auth login`. It runs out after a while, as it did once on 9 December, and you sign in again. | `ant auth login` in your browser. No key to copy. If it ever runs out, you sign in again. |
| Sent with each request | Our text, plus Claude Code's own 430 tokens, your account email included | Our text only |
| Is this use allowed? | **Not settled by the docs; yours or your admin's to confirm before switch-on.** The docs describe the subscription sign-in as meant for ordinary use of Claude Code. They also offer a one-year sign-in for scripts (`claude setup-token`) on Team plans. The seat belongs to your organization's Team plan, and admins can see spend per person. | Yes. This is what the API is for. |
| What can change under it | Claude Code updates itself. The test ran on version 2.1.285; the program would refuse any other version until it is checked again. | The model stays the same until Anthropic retires it, and nothing on the laptop updates itself. |
| Already used | Yes: every Opus answer on 9 December came this way | The `anthropic` package and `tools\ant` are already installed and unused |
| Test again before building | The same test requests, sent through the program's own code (section 6) | The full test again on the API: about 150 answers, about 2 dollars. If the projection goes over 6 dollars it stops and asks you; it never goes past 10 without your word. |

**My recommendation is B, the API.** It sends nothing about your account (no email address). It does not draw on
your work seat, which you share with your own Claude use. It is the documented way for a program to use Claude, and
its cost is small and you can see it. The catch is the account: you said you have none, and setting one up (sign-up,
a card, credits) is yours to do.

Choose **A** if you do not want a Console account and your Team plan's admin is fine with a program using your seat.
It costs nothing extra and needs no new account.

If you choose B: when Claude Code warns that its own sign-in is ending, sign in to Claude Code again first.
Otherwise Claude Code can switch to the Console sign-in without asking, and bill that account.

## 4. If you choose A, how the sign-in is kept

His program would use your normal Claude Code sign-in, with your own Claude Code settings left out. Those settings
add a second, stronger model, which would not be what was tested.

If the sign-in stops working, or Claude Code warns that it is about to end, the viewer says so plainly. You then run
`claude auth login` again yourself.

Claude Code also offers a one-year sign-in for scripts (`claude setup-token`). That would be a secret, so it is not
the default. If you ever want it, you create it yourself, it never goes into the chat, and it is not set for your
whole Windows account.

## 5. Defaults (each one is yours to change)

- **Off unless switched on.** One line in `eyes.py` (`REFLECT = False`), like his talking.
- **Only what was tested.** The full form's exact wording, checked letter for letter against the requests that were tested. Model Claude Opus 5.5, effort "medium". It never falls back to another model: if Opus cannot be reached, there is simply no reflection.
- **Which names get one.** A name with something a person told him and a library page you have not marked "not about this". At most the last two things told go out, because every test page had one or two. Longer notes are untested.
- **A "keep on the laptop" mark.** In the viewer you could mark any name so that it is never sent. Nothing is marked to start with. There is no automatic people filter, because the program's word list for people would both miss names inside notes ("hira's bag") and block notes that only say "she" or "her" (the cat Cookie).
- **How often.** One at a time, at least a minute apart, at most 30 a day.
- **When notes change.** If you tell him more, or the library page changes, the old line is marked out of date and a new one is asked for. A renamed or merged name loses its reflection, as it loses its thought today.
- **What comes back is checked for form.** Only one line starting with "REFLECTION:" is kept; anything else is thrown away. The live lines are not graded by anyone.
- **Lines are labelled and removable.** Each line shows as "written online by Claude Opus 5.5". About 1 in 20 test lines was wrong the stricter way, and so was 1 of your 2 real notes (the chair), so each line gets a "Remove" button. Nothing else in his program reads these lines: no question, thought or reply rests on them.
- **You can see what went out.** The viewer would list each request: when it went, and the exact text that left the laptop.
- **When it fails** (no internet, sign-in ended, usage limit, a refusal): no reflection, and one plain line in the mind tab saying why. It tries again 15 minutes later. After a usage-limit notice it stops until the next day.
- **His eyes are not slowed.** It runs on its own thread and never touches the graphics card.

## 6. How it would be built and checked

Nothing here touches your real memory. Every check runs on a scratch copy.

1. **Build it with the switch off.** Add the reflection part to `eyes.py` and the "His mind" tab of `viewer.html`. Checks with no calls at all:
   - the requests are identical to the tested ones;
   - with the switch off, no network call is made;
   - the form check, the limits, the "keep on the laptop" mark, out-of-date lines, rename and merge;
   - every failure case, using a stand-in for Opus.
2. **Test the route again through the program's own code.** This is what the round's rules ask: the same requests, through the program's own code, before anything is built in.
   - **Route B:** the full test on the API (12 practice pages, 16 test pages, 120 repeats). About 2 dollars, same pass lines.
   - **Either route:** your 2 real notes go again only if you say yes again; your last yes covered one send.
   - **Route A:** by default the same full test through the program's own call, on your seat. The 120 repeat answers used about one point of the five-hour figure on 9 December. If you prefer, a lighter check instead: proof that the program sends the tested requests byte for byte, plus the 16 test pages once.
   - **A fresh run could miss.** It passed exactly at the limit, so a repeat has roughly 6 chances in 10 of passing again, if 1 in 20 is Opus's real rate. A miss means it is not built. The rules then allow one second look at a higher effort setting, and that is your call.
3. **The usual long run.** His program on the stock pictures with reflections switched on, asked for far more often than real use (every 20 seconds). His eyes must hold their usual line: the middle second has 5 looks or more, fewer than 1 second in 10 has under 4, graphics memory never over 5,000 MiB. A reflection must take 60 seconds or less in the middle, none over 120.
4. **Results to you.** You decide whether to switch it on in your copy. It is installed the way the program was installed on 8 December, with fingerprints written down.

## 7. What stays exactly as it is

- No model is fetched while he runs.
- The viewer stays on this laptop only (127.0.0.1).
- No picture is ever sent.
- His thoughts and questions still come from the laptop model.
- His memory gains one field per name (the reflection) and loses nothing.

## 8. What happens next

You choose the route. If it is **B**, you set up the Console account and run `ant auth login` yourself. I never take
a key, a code or a token in the chat. If it is **A**, you check with your Team plan's admin if needed. Then step 1 of
section 6 starts, and nothing is switched on in your copy without asking you.
