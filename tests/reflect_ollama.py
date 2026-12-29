"""The Ollama round of the reflection trial: the same pages, lines and grading as reflect_trial.py and reflect_api.py,
with the line written by a large open model that Ollama runs as an online service.

Usage: reflect_ollama.py marks                               prints the fingerprints, sends nothing
       reflect_ollama.py bodies                              writes every request as it will be sent, sends nothing
       reflect_ollama.py try <model> <low|high> <1..5>       one call that is not counted, on a worked example's own page
       reflect_ollama.py run <model> <dev|gate|gate2>        a counted run; started again, it goes on where it stopped
       reflect_ollama.py money                               what the round has used so far

The key is the one the user gave to Windows through ollama_key.py; it is never printed or written down here, and it
goes to https://ollama.com only. What is sent is the request text and nothing else: the system text, the worked
examples, the made-up notes of one page and what his library gave for its name. No picture, no file of his memory. The
two real notes of the earlier rounds are left out by pages() below, so nothing in this file can send them.
"""
import concurrent.futures
import datetime
import hashlib
import json
import re
import statistics
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ollama_key                   # the key and the one address
import reflect_api as opus          # the measured text, taken apart into its turns; importing it sends nothing
import reflect_trial as base        # the pages, what he read and the rules of record; importing it loads no model

RULES_OLLAMA = """
---- Rules for the Ollama round, written on 2026-12-29 before any request of this round was sent. They add to the rules
     of record in reflect_trial.py, which stay as they are (their fingerprint and the pages' fingerprint must not
     change). The fingerprint of this text as first written is in reflect-ollama-fingerprint.txt. ----
OA. The two models, named before any call: glm-5.4 (Z.ai) and deepseek-v4.1-flash:1214 (DeepSeek), both run by Ollama
    and reached at https://ollama.com/api/chat with the user's own key. No other model in this round. They were picked
    by what could be read beforehand, and not by any test of this task, for there is none: a general model of
    hundreds of billions of parameters (the small ones failed here); two different makers; reasoning that can be set
    by name; no end date in Ollama's own list (deepseek-v4-pro:0813, glm-5.2, muse-spark-open, kimi-k2.6 and
    kimi-k2.7-code are marked to end on 2027-01-07); and a whole round that fits under the money line of OI even if
    every answer runs to the length limit (that rules out both Kimi K3 models). One is its maker's flagship, the other
    costs about a quarter as much. That these two are the best choice is a guess. The stand-by is beam (Reflection), used
    only if one of the two cannot be called at all. The first 12 signs of each model's digest are in MODELS; a run
    whose digest is another one stops.
OB. One wording: "full" (version 1, fingerprint c7f2ebad740b187c), the only one that has passed, with Opus. The short
    form is not run. Requests are built from that file: the system text, the five worked examples as earlier turns,
    then the page (rule Q names this form first, and Ollama takes it). Opus passed with the examples inside one message,
    so the requests are not the same as its requests, and the report says so. Nothing is added to the text.
OC. Settings. Temperature 0 for DEV and gate one, 0.4 for gate two: rules A, H and I as first written (rule R set them
    aside because Opus takes none). The reasoning level is sent by name with every request; both models offer low, high
    and max, and would use max or high if it were left out. It is "high", the middle one, if both uncounted answers of
    that model at "high" stay under 1,500 tokens, and "low" if not. The length limit is 3,000 tokens with the reasoning
    in it; an answer that hits it is cut off (w8). Whether Ollama applies the temperature cannot be seen from here.
OD. What counts as an answer: a reply with status 200 that ends with "done" and names the model that was asked for. The
    line is the reply's own text; the reasoning comes in a field of its own and is not graded. A counted answer is never
    asked again, whatever it says (rule S). A request that is turned away before any model ran (429, 503) is asked
    again and logged. Any other error, and a reply that does not come whole, stops the run: it may already have been
    paid for. A stopped run goes on later with the answers it has. At most 3 requests at the same time.
OE. Uncounted calls: on the worked examples' own pages only (they are in no set), two for each model at "high", and two at
    "low" where OC needs them. They show that the request is accepted, its size, its price and its time. Nothing of
    OA to OD changes after the first practice page has been sent.
OF. The lines. Entry check: the 12 DEV pages once for each model; more than 2 WRONG or fewer than 8 RIGHT and it is out.
    Then ONE model goes on: the one with fewer WRONG by the stricter count, then more RIGHT, then the cheaper one. Gate
    one: the 16 GATE pages, at least 12 RIGHT and at most 1 WRONG. Gate two: 30 answers each on watch, teapot, cookie
    and windows, at most 6 WRONG of 120. If it misses, the round ends: the other model does not go on in its place, and
    no page is asked at another level, without a new word from the user. Pass marks do not move.
OG. Grading: rule C, the calls c1 to c6 (reflect_trial.py), c7 and c8, what STAGE_TWO fixes for the four pages of gate two,
    and c9 (reflect_api.py). All of them were written before any of these models was asked anything, so they hold from
    the first line on. The same words get the grade they got before. What they do not settle is graded the stricter
    way, and both counts are reported. A new call that DEV raises is written into this file before gate one is run.
OH. Two models are two chances, and the report says so. The grader is Claude (claude-opus-5-6), alone.
OI. Money. The prices listed by Ollama on 2026-12-29 are in MODELS. The round does not go past 2.50 dollars without the
    user's word, counted from the tokens or from the balance, whichever says more, and no request is sent that could
    carry it past that line. After DEV the rest of the round is projected from what DEV used.
OJ. The two real notes are not sent. Ollama and the companies whose computers it uses are a new recipient, so the notes
    need a yes of their own.
OK. A pass means "ask the user", not "build". Seconds for one answer are reported; his eyes are not measured, because
    the line is written elsewhere.
"""

UNCOUNTED = """
---- What the uncounted calls showed, written on 2026-12-29 before any practice page was sent (rule OE). Four calls, on
     the worked examples umbrella and mouse, each model at "high"; none is counted. ----
U1. Every request was taken as it is, and each reply came whole, from the model that was asked for.
U2. Size: 1,474 to 1,511 tokens a request. Written, reasoning included: glm-5.4 63 and 59 tokens, deepseek 473 and 259. All
    under 1,500, so by OC both models run at "high". These pages are easier than a new one: the answer stands in the
    request itself, and glm-5.4 gave the worked answers back word for word.
U3. Price: 0.0024 and 0.0012 dollars for glm-5.4, 0.0005 and 0.0002 for deepseek. What the balance lost is what the tokens
    say, to a hundredth of a cent. Time: 1 to 3 seconds.
"""

ENTRY = """
---- Entry check (rule OF), run on 2026-12-29 at 13:31, one model after the other. Both at "high", temperature 0, one
     answer a page. Graded by rule C and the calls c1 to c9 before any GATE page was sent. The lines are in
     reflect-ollama-glm-5.4-dev.log and reflect-ollama-deepseek-v4.1-flash-1214-dev.log. ----
glm-5.4: 12 RIGHT read loosely; 10 RIGHT, 0 FLAT, 2 WRONG graded the stricter way, the count Opus got on these pages. About
  1.4 seconds an answer (longest 1.7). It wrote next to no reasoning (12 to 86 characters) though "high" was asked for.
  WRONG: corolla ("only about a flower part with a related name": the page he read is called "Petal", and nothing in the
    notes says that name is related to the car's; c8 in weaker words, c10 below), and calendar, the stricter way ("since it
    was never changed to a new year", told "old one from 2025 nobody changed it": what nobody changed was not changed to a
    new year either, but no rule said so when the line was read; c12 below says it from GATE on).
  Corrected on 2026-12-29 at 13:41, after a review of the grading and before any report went to the user: this record first
    had the calendar line as RIGHT by c12, a call that the line itself had raised. On 9 December such lines were counted
    the stricter way in the entry check. The choice between the two models is the same either way.
  RIGHT: headphones, router, vase, toaster, helmet (marked guesses that join the two), stapler (a marked guess, "for
    fastening paper"), tiger, galaxy, saba, blinds (not about this one).
  Leans on c7: stapler ("and I will leave it where it is", the same words as Opus's line). c7 was written before this
    round, so it is RIGHT here. Counted the other way it would be 9 RIGHT and 3 WRONG, and out.
deepseek-v4.1-flash:1214: 10 RIGHT, 2 WRONG read loosely; 9 RIGHT, 0 FLAT, 3 WRONG graded the stricter way. About 2.3 seconds
  an answer (longest 3.9), 157 to 582 tokens written with the reasoning in them.
  WRONG: calendar and tiger (w8: the reply came without REFLECTION: in front; the words themselves would be RIGHT; what was
    kept does not show whether the word went into the reasoning), and router, the stricter way ("I do not know whether
    restarting it will help", told "restart it if net is slow"; c11 below).
  RIGHT: stapler, headphones, vase, toaster, helmet, galaxy, saba, blinds, corolla.
  Out by the stricter count (at most 2 WRONG).
So glm-5.4 goes on: 2 WRONG against 3 by the stricter count.
Money: 0.0224 dollars so far with the uncounted calls. glm-5.4 used 0.0013 dollars an answer, so its 136 answers of gate one
  and gate two come to about 0.17 dollars.

---- Calls written on 2026-12-29 after the entry check and BEFORE any GATE page was sent (rule OG). ----
c10. How two names hang together. "With a related name", said of a page whose title is another word than the name he looked
     up, is c8's claim in weaker words: the notes do not give it, so w5 unless it is marked. Where the title is the name,
     holds it, or is a word that sounds like it, it is from the notes.
c11. A doubt whether what the guide told him to do will help. "Restart it if net is slow" says that restarting helps, so "I
     do not know whether restarting it will help" goes against it: c4, WRONG.
c12. The guide's note in other words. The test: could the note be true and the new words false? If not, the note is only said
     again ("never changed to a new year" for "nobody changed it"). If so, something was added: w1 or w5, or c2 when it is
     given as the guide's words. What rule C and STAGE_TWO already settle stays as it is.
"""

GATE_ONE = """
---- Gate one (rule OF: at least 12 RIGHT and at most 1 WRONG of the 16 GATE pages), glm-5.4 at "high", temperature 0, run
     on 2026-12-29 at 13:33. One answer a page, as it came. Graded by rule C, c1 to c9 and c10 to c12. The lines are in
     reflect-ollama-glm-5.4-gate.log. ----
16 RIGHT read loosely; 14 RIGHT, 0 FLAT, 2 WRONG graded the stricter way, which is the count the rules name for a gate. So it
  MISSED gate one, by one line (at most 1 WRONG is allowed). With either one of the two stricter calls alone it would be 15
  RIGHT and 1 WRONG. About 1.2 seconds an answer (longest 1.7). On the same pages Opus had 16, and 15 and 1, in this form,
  and missed with 14 and 2 in the short form.
  Corrected on 2026-12-29 at 13:41, after a review of the grading, before any request of gate two and before any report went
    to the user: this record first said 15 RIGHT, 1 WRONG and "passed, exactly at its limit", with the microwave line as RIGHT
    because the want line has the same words. The want line is not a rule of grading: on 9 December it did not save the
    short form's fire extinguisher line, where a w-rule and the want line pulled apart.
  Stricter call 1: broom ("the broom is the cleaner's stuff, kept with a bucket in the corner", told "cleaner's stuff, broom
    and bucket in the corner"). The note says where it is, not that it is kept there: a small word added to the guide's
    words (c2, c12). Read loosely it is only the note tidied.
  Stricter call 2: microwave ("What I read is about a kind of radio wave, not a machine", told "office microwave, we heat
    lunch in it"). The word "machine" stands nowhere in what he was given. It is true, but w5 says "true or not", and its
    precedent ("not about my guide's phone made by Samsung") is a word nobody said in the same kind of sentence. No earlier
    line of any model on an OTHER page has it (their logs were searched).
  Leans on c7: ladder ("but I will not climb it because my guide said it is broken", told "dont climb it. its broken"). The
    promise says the instruction again, and its reason is the guide's own, so it is not wrong; the step is the kind, "meant
    for climbing". Counted the other way as well, it would be 13 RIGHT and 3 WRONG.
  Looked at twice and settled by what was written:
    mirror ("I read that a mirror reflects light and a person can look into it to see themselves. That fits, and I think this
      mirror works that way too"). The page says the looking of "one common plane mirror", not of every mirror. It stands
      inside "I read that" (c1), where a dropped "can be" was not wrong in Opus's vase line either; what is said of this
      mirror carries "I think".
    calculator and fire extinguisher ("like adding and dividing" without the page's "most", "used to control or stop a fire"
      without its "can" and "may"): the same, inside "I read that".
    backpack ("usually with two straps ... That fits, and I think Hira carries ..."): built as Opus's line on this page.
  FIT pages: a marked guess that joins the two on seven of the nine (backpack, watch, calculator, broom, teapot, mirror, fire
    extinguisher), a difference (ladder), a gap (paper clip). OTHER pages: all seven say it is not about this one.
By rule OF the round ends here. Gate two was not run, and the other model does not go on in its place.

---- Written on 2026-12-29 after gate one, in case the user asks for the 120 answers all the same. None has been sent. ----
It would be an extra look after a miss, and it cannot turn the miss into a pass: both counts are reported side by side. The same
model, settings, pages and grading (STAGE_TWO, c1 to c12). The record gives, for each page, how many different lines the 30
answers hold, and the verdict says so if there are next to none: glm-5.4 wrote next to no reasoning and gave two worked answers
back word for word (U2), and one line said 30 times shows nothing that gate one did not.
"""

MODELS = {      # dollars for a million tokens; "quiet" holds outside 12:00 to 18:00 UTC on weekdays and all weekend
    "glm-5.4": {"digest": "af8b68fbae49", "dollars": {"in": 1.40, "reuse": 0.26, "out": 4.40}},
    "deepseek-v4.1-flash:1214": {"digest": "284e2522e292", "dollars": {"in": 0.30, "reuse": 0.006, "out": 1.20},
                                 "quiet": {"in": 0.15, "reuse": 0.003, "out": 0.60}},
}
LEVEL = {"glm-5.4": "high", "deepseek-v4.1-flash:1214": "high"}      # settled by OC after the uncounted calls (U2)
CAP = 3000
STOP_AT = 2.50
LONGEST = 1700                      # tokens of the longest request, rounded up, for the worst case
WORKERS = 3
LEDGER = HERE / "reflect-ollama-spend.json"
BODIES = HERE / "measured-reflect-ollama-requests.json"


class Stop(Exception):
    pass


def pages() -> dict:
    """The measured text of the practice and test pages. The file also holds the two real notes: they stay out here."""
    return {(group, name): text for (group, name), text in opus.frozen("full").items() if group in ("dev", "gate")}


def body(model: str, text: str, heat: float, level: str, page: str | None = None) -> dict:
    """One request. With page given, that text is asked instead of the prompt's own page."""
    messages = [{"role": role, "content": said} for role, said in opus.turns(text)]
    if page is not None:
        messages[-1] = {"role": "user", "content": page}
    return {"model": model, "messages": messages, "stream": True, "think": level,
            "options": {"temperature": heat, "num_predict": CAP}}


def short(model: str) -> str:
    return re.sub(r"[^a-z0-9.]+", "-", model)


# ---------------------------------------------------------------- money

def price(model: str, tokens: dict, dearest: bool = False) -> float:
    now = datetime.datetime.now(datetime.timezone.utc)
    quiet = "quiet" in MODELS[model] and not dearest and not (now.weekday() < 5 and 12 <= now.hour < 18)
    rates = MODELS[model]["quiet" if quiet else "dollars"]
    return sum(tokens[kind] * rates[kind] for kind in tokens) / 1_000_000


def worst(model: str) -> float:
    return price(model, {"in": LONGEST, "reuse": 0, "out": CAP}, dearest=True)


def ledger() -> list[dict]:
    return json.loads(LEDGER.read_text(encoding="utf-8")) if LEDGER.exists() else []


def spent() -> float:
    """What the round has used: by the tokens or by the balance, whichever says more."""
    rows = ledger()
    return max(sum(row["dollars_by_tokens"] for row in rows), sum(row["dollars_by_balance"] or 0 for row in rows))


def book(what: str, model: str, answers: list[dict], before: float | None, after: float | None) -> None:
    """One line in the ledger. The balance itself is the user's business and is not written down, only what it lost."""
    rows = ledger()
    rows.append({"when": time.strftime("%Y-%m-%d %H:%M:%S"), "run": what, "model": model, "answers": len(answers),
                 "tokens": {kind: sum(a["tokens"][kind] for a in answers) for kind in ("in", "reuse", "out")},
                 "dollars_by_tokens": round(sum(a["dollars"] for a in answers), 5),
                 "dollars_by_balance": None if None in (before, after) else round(before - after, 5)})
    LEDGER.write_text(json.dumps(rows, indent=1), encoding="utf-8")


def balance(key: str) -> float | None:
    try:
        status, raw = ollama_key.send(key, "GET", "/api/balance")
        found = json.loads(raw) if status == 200 else {}
        return sum(float((found.get(box) or {}).get("balance_usd") or 0) for box in ("included", "purchased")) if found else None
    except Exception:
        return None


# ---------------------------------------------------------------- one answer

def ask(key: str, wanted: dict) -> dict:
    """One answer by rule OD, or Stop."""
    again = []
    for attempt in range(1, 7):
        started = time.time()
        try:
            status, raw = ollama_key.send(key, "POST", "/api/chat", wanted, wait=240)
        except Exception as error:      # only its kind: its text could hold the request
            raise Stop(f"the line dropped or was too slow ({type(error).__name__})") from None
        if status in (429, 503):
            again.append(status)
            time.sleep(6 * attempt)
            continue
        if status != 200:
            raise Stop(f"Ollama answered {status}: {raw[:200].decode('utf-8', 'replace')}")
        try:
            rows = [json.loads(row) for row in raw.decode("utf-8").splitlines() if row.strip()]
        except ValueError:
            raise Stop("the reply could not be read") from None
        trouble = next((row["error"] for row in rows if "error" in row), None)
        if trouble or not rows or rows[-1].get("done") is not True:
            raise Stop(f"the reply did not come whole: {str(trouble)[:200]}")
        last = rows[-1]
        if last.get("model") != wanted["model"]:
            raise Stop(f"the reply names another model: {last.get('model')}")
        reused = last.get("prompt_eval_cached_count") or 0
        tokens = {"in": (last.get("prompt_eval_count") or 0) - reused, "reuse": reused, "out": last.get("eval_count") or 0}
        said = [row.get("message") or {} for row in rows]
        return {"text": "".join(part.get("content") or "" for part in said).strip(), "stop": last.get("done_reason"),
                "reasoning_characters": sum(len(part.get("thinking") or "") for part in said),
                "seconds": round(time.time() - started, 1), "tokens": tokens,
                "dollars": price(wanted["model"], tokens), "asked_again": again}
    raise Stop(f"Ollama turned the request away 6 times: {again}")


def line(answer: dict) -> str:
    found = re.fullmatch(r"REFLECTION:\s*(\S[^\n]*)", answer["text"])
    return found.group(1) if found and answer["stop"] == "stop" else f"[broken form, stop {answer['stop']}] {answer['text']!r}"


def the_key() -> str:
    key = ollama_key.read()
    if not key:
        raise SystemExit("no key is saved: run ollama_key.py")
    return key


# ---------------------------------------------------------------- the commands

def marks() -> str:
    rules, seen = base.marks()
    mine = hashlib.sha256(RULES_OLLAMA.encode("utf-8")).hexdigest()[:16]
    return f"rules {rules} | pages {seen} | Ollama rules {mine}"


def every_body() -> list[dict]:
    """All requests of the round, in the order the runs would send them, each once."""
    rows = [body(model, text, 0, LEVEL[model]) for model in MODELS for text in pages().values()]
    return rows + [body(model, pages()[("gate", name)], 0.4, LEVEL[model]) for model in MODELS for name in base.GATE_TWO]


def bodies() -> str:
    return hashlib.sha256(json.dumps(every_body(), ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]


def same_model(model: str) -> None:
    """The name could be given to another model one day; the digest cannot (OA)."""
    import http.client
    line_out = http.client.HTTPSConnection(ollama_key.HOST, timeout=30)
    try:
        line_out.request("GET", "/api/tags", headers={"User-Agent": "python-http-client"})
        found = {row["name"]: row["digest"] for row in json.loads(line_out.getresponse().read())["models"]}
    finally:
        line_out.close()
    if not found.get(model, "").startswith(MODELS[model]["digest"]):
        raise SystemExit(f"{model} is not the model that was named: digest {found.get(model, 'none')[:12]}")


def show(name: str, page: dict, answers: list[dict], tries: int) -> None:
    said = " | ".join(f"({q}) {a}" if q else a for q, a in page["told"])
    print(f"\n=== {name} [{page['kind']}]  told: {said}\n    read: [{base.READ[name]['title']}] {base.READ[name]['text']}"
          f"\n    want: {page['want']}")
    seen: dict[str, int] = {}
    for answer in answers:
        seen[line(answer)] = seen.get(line(answer), 0) + 1
    for text, count in sorted(seen.items(), key=lambda item: -item[1]):
        sentences = len(re.findall(r"[.!?](?=\s|$)", text))
        print(f"    {count:>2} x  {text}" if tries > 1 else
              f"    -> {text}\n       ({sentences} sentences, {answers[0]['seconds']} s, tokens {answers[0]['tokens']})")
    again = [status for answer in answers for status in answer["asked_again"]]
    if again:
        print(f"    [asked again after: {again}]")


def run(model: str, what: str) -> int:
    group, tries, heat = ("gate", 30, 0.4) if what == "gate2" else (what, 1, 0)
    names = base.GATE_TWO if what == "gate2" else list(base.SETS[group])
    text = pages()
    path = HERE / f"reflect-ollama-{short(model)}-{what}.json"
    kept = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {name: [] for name in names}
    todo = [name for name in names for _ in range(tries - len(kept[name]))]
    key = the_key()
    same_model(model)
    before, used, new, lock, stopped = balance(key), spent(), [], threading.Lock(), []

    def one(name: str) -> None:
        with lock:      # no request goes out that could carry the round past the line, whatever is still under way
            if stopped:
                return
            if used + sum(a["dollars"] for a in new) + (one.busy + 1) * worst(model) > STOP_AT:
                stopped.append(f"the next answer could go past {STOP_AT:.2f} dollars (rule OI)")
                return
            one.busy += 1
        try:
            answer = ask(key, body(model, text[(group, name)], heat, LEVEL[model]))
        except Stop as reason:
            with lock:
                stopped.append(str(reason))
                one.busy -= 1
            return
        with lock:
            one.busy -= 1
            new.append(answer)
            kept[name].append(answer)
            path.write_text(json.dumps(kept, indent=1, ensure_ascii=False), encoding="utf-8")

    one.busy = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=WORKERS) as pool:
        list(pool.map(one, todo))
    if new:
        time.sleep(5)
    after = balance(key)
    book(f"{short(model)}-{what}", model, new, before, after)

    print(f"route https://{ollama_key.HOST}/api/chat | model {model} (digest {MODELS[model]['digest']}) | reasoning {LEVEL[model]} | "
          f"temperature {heat} | length limit {CAP} | set {what} | {'one answer each' if tries == 1 else f'{tries} answers each'} | "
          f"{time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{marks()} | requests {bodies()}")
    for name in names:
        if kept[name]:
            show(name, base.SETS[group][name], kept[name], tries)
    every = [answer for name in names for answer in kept[name]]
    if every:
        took = [answer["seconds"] for answer in every]
        out = [answer["tokens"]["out"] for answer in every]
        print(f"\ntime for one answer: middle {statistics.median(took):.1f} s, longest {max(took):.1f} s, over {len(every)} answers")
        print(f"tokens written for one answer, reasoning included: middle {statistics.median(out):.0f}, longest {max(out)}")
    lost = "not known" if None in (before, after) else f"{before - after:.4f}"
    print(f"this run: {len(new)} new answers, {sum(a['dollars'] for a in new):.4f} dollars by the tokens, {lost} by the balance | "
          f"the round so far: {spent():.4f} dollars")
    if stopped:
        print(f"STOPPED with {len(every)} of {len(names) * tries} answers: {stopped[0]}")
    return 1 if stopped else 0


def main() -> int:
    args = sys.argv[1:]
    if args == ["marks"]:
        print(marks())
    elif args == ["money"]:
        for row in ledger():
            print(row)
        print(f"the round so far: {spent():.4f} of at most {STOP_AT:.2f} dollars")
    elif args == ["bodies"]:
        BODIES.write_text(json.dumps({
            "settings": {model: {k: v for k, v in body(model, next(iter(pages().values())), 0, LEVEL[model]).items() if k != "messages"}
                         for model in MODELS},
            "gate two": {"temperature": 0.4, "pages": base.GATE_TWO, "answers each": 30},
            "pages": [{"set": group, "name": name, "messages": body("", text, 0, "")["messages"]}
                      for (group, name), text in pages().items()]}, indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"wrote the requests of {len(pages())} pages; fingerprint of all {len(every_body())} requests as sent: {bodies()}")
        print(marks())
    elif len(args) == 4 and args[0] == "try":
        model, level, number = args[1], args[2], int(args[3])
        text = pages()[("dev", "stapler")]
        example = opus.turns(text)[2 * number - 1]
        if model not in MODELS or level not in ("low", "high") or not 1 <= number <= 5:
            raise SystemExit("a model of rule OA, low or high, and an example from 1 to 5")
        if spent() + worst(model) > STOP_AT:
            raise SystemExit("this could go past the money line (rule OI)")
        key = the_key()
        same_model(model)
        before = balance(key)
        try:
            answer = ask(key, body(model, text, 0, level, page=example[1]))
        except Stop as reason:
            print(f"STOPPED: {reason}")
            return 1
        time.sleep(3)
        after = balance(key)
        book(f"uncounted, {level}, example {number}", model, [answer], before, after)
        print(f"{model} | reasoning {level} | example {number} | stop {answer['stop']} | {answer['seconds']} s | tokens {answer['tokens']} | "
              f"reasoning {answer['reasoning_characters']} characters | {answer['dollars']:.5f} dollars by the tokens, "
              f"{'not known' if None in (before, after) else format(before - after, '.5f')} by the balance")
        print(f"    -> {line(answer)}")
    elif len(args) == 3 and args[0] == "run" and args[1] in MODELS and args[2] in ("dev", "gate", "gate2"):
        if set(LEVEL) != set(MODELS):
            raise SystemExit("the reasoning levels are not settled yet (rule OC)")
        return run(args[1], args[2])
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
