"""Checks of ollama_key.py: the store, the one address, what each answer of Ollama leads to, and the window.

Usage: ollama_key_test.py            all checks, against a stand-in on this laptop; nothing is sent anywhere
       ollama_key_test.py leave      puts a made-up key in Windows' store under a test name
       ollama_key_test.py find       says whether that made-up key is there, and takes it out
       ollama_key_test.py real       one real question to ollama.com with a made-up key; it must be turned down

Every check uses a made-up key and a test name of its own. A real key is never read, changed or shown. The window is
built but never put on the screen, and the clipboard is a stand-in too.
"""
import contextlib
import http.client
import io
import json
import socket
import ssl
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ollama_key as ok

TEST = "Eyes: made-up key for a check"
MADE_UP = "made-up-key-0123456789abcdef.not-a-real-one"
DOLLARS = {"included": {"balance_usd": 72.5, "allowance_usd": 100, "period": {"from": "a", "until": "b"}},
           "purchased": {"balance_usd": 25}}
OLDER = {"included": {"session": {"remaining_percent": 75, "resets_at": "x"},
                      "weekly": {"remaining_percent": 40, "resets_at": "y"}}, "purchased": {"balance_usd": 25}}
NO_PLAN = {"included": {"balance_usd": 0, "allowance_usd": 0}, "purchased": {"balance_usd": 12.345}}

results = []


def see(what: str, fine: bool, found="") -> None:
    results.append(bool(fine))
    print(("pass  " if fine else "FAIL  ") + what + ("" if fine else f"   [{found}]"))


class StandIn:
    """A small web server on this laptop that gives one prepared answer and notes what it was asked."""

    def __init__(self):
        outer = self
        self.status, self.body, self.more, self.asked, self.slow = 200, b"{}", {}, [], 0

        class Reply(BaseHTTPRequestHandler):
            def do_GET(self):
                outer.asked.append((self.command, self.path, dict(self.headers)))
                time.sleep(outer.slow)
                self.send_response(outer.status)
                for name, value in outer.more.items():
                    self.send_header(name, value)
                self.send_header("Content-Length", str(len(outer.body)))
                self.end_headers()
                self.wfile.write(outer.body)

            def log_message(self, *_):
                pass

        self.server = HTTPServer(("127.0.0.1", 0), Reply)
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def give(self, status, body=b"{}", **more):
        self.status, self.more, self.asked, self.slow = status, more, [], 0
        self.body = body if isinstance(body, bytes) else json.dumps(body).encode()


def all_checks() -> None:
    real_there = ok.read() is not None              # only whether there is one

    print("\nThe address")
    line = ok._connect(5)
    see("the key can only go to ollama.com", ok.HOST == "ollama.com" and line.host == "ollama.com" and line.port == 443,
        (ok.HOST, line.host, line.port))
    see("over a locked line whose certificate is checked", isinstance(line, http.client.HTTPSConnection)
        and line._context.verify_mode == ssl.CERT_REQUIRED and line._context.check_hostname)

    print("\nWindows' password store")
    ok.remove(TEST)
    see("nothing kept: gives None", ok.read(TEST) is None)
    see("nothing kept: removing says so", ok.remove(TEST) is False)
    ok.keep("first-" + MADE_UP, TEST)
    see("kept and read back the same", ok.read(TEST) == "first-" + MADE_UP)
    ok.keep(MADE_UP, TEST)
    see("a new one replaces the old one", ok.read(TEST) == MADE_UP)
    see("removed", ok.remove(TEST) is True and ok.read(TEST) is None)

    print("\nWhat was pasted")
    for text in (f"  {MADE_UP}\r\n", f'"{MADE_UP}"', f"OLLAMA_API_KEY={MADE_UP}", f'export OLLAMA_API_KEY="{MADE_UP}"',
                 f"$env:OLLAMA_API_KEY = '{MADE_UP}'", f"Bearer {MADE_UP}", f"Authorization: Bearer {MADE_UP}"):
        see(f"taken as the key alone: {text.strip().replace(MADE_UP, '(key)')}", ok.clean(text) == MADE_UP)
    see("a good-looking key passes", ok.odd(MADE_UP) is None)
    for text, word in (("", "first"), ("ssh-ed25519 AAAAC3Nza", "device key"), ("two words that are long", "spaces"),
                       ("short", "does not look"), ("ключ-ключ-ключ-ключ", "does not look"), ("x" * 600, "does not look")):
        see(f"refused with a reason: {text[:24] or '(nothing)'}", word in (ok.odd(text) or ""), ok.odd(text))

    print("\nWhat Ollama answers")
    here, elsewhere = StandIn(), StandIn()
    ok._connect = lambda wait: http.client.HTTPConnection("127.0.0.1", here.port, timeout=wait)
    for name, status, body, wanted, word in (
            ("accepted, with dollars", 200, DOLLARS, True,
             "You have 72.50 dollars of your plan's monthly credits and 25.00 dollars of bought credits left."),
            ("accepted, an older plan", 200, OLDER, True,
             "You have 75% of this session's use, 40% of this week's use and 25.00 dollars of bought credits left."),
            ("accepted, no plan", 200, NO_PLAN, True, "You have 12.35 dollars of bought credits left."),
            ("accepted, nothing left", 200, {"included": None, "purchased": {"balance_usd": 0}}, True,
             "You have 0.00 dollars of bought credits left."),
            ("accepted, odd answer", 200, [1, 2], True, "did not say"),
            ("accepted, not readable", 200, b"<html>", True, "did not say"),
            ("wrong key", 401, {"error": "x"}, False, "does not accept"),
            ("pay first", 402, {"error": "x"}, None, "402"),
            ("suspended", 403, {"error": "x"}, False, "refused"),
            ("asked too often", 429, {"error": "x"}, None, "wait"),
            ("out of order", 503, {"error": "x"}, None, "right now")):
        here.give(status, body)
        accepted, sentence = ok.check(MADE_UP)
        see(f"{name} ({status})", accepted is wanted and word in sentence, (accepted, sentence))
    here.give(200, DOLLARS)
    ok.check(MADE_UP)
    see("it asks once, for the balance only, with the key in the header", len(here.asked) == 1
        and here.asked[0][:2] == ("GET", "/api/balance") and here.asked[0][2].get("Authorization") == "Bearer " + MADE_UP)
    here.give(302, b"", Location=f"http://127.0.0.1:{elsewhere.port}/steal")
    accepted, sentence = ok.check(MADE_UP)
    see("sent on to another address: it does not go there", accepted is None and "302" in sentence
        and not elsewhere.asked, (accepted, sentence, elsewhere.asked))
    with socket.socket() as free:
        free.bind(("127.0.0.1", 0))
        closed = free.getsockname()[1]
    connect = ok._connect
    ok._connect = lambda wait: http.client.HTTPConnection("127.0.0.1", closed, timeout=2)
    accepted, sentence = ok.check(MADE_UP)
    see("no connection", accepted is None and "could not be reached" in sentence, (accepted, sentence))
    ok._connect = connect

    print("\nThe window (never shown)")
    window = ok.Window(TEST)
    root, board = window.root, {"text": None}

    def board_get():
        if board["text"] is None:
            raise window.tk.TclError("empty")
        return board["text"]

    root.clipboard_get, root.clipboard_clear = board_get, lambda: board.update(text=None)
    shown = lambda: window.status.cget("text")
    off = lambda part: "disabled" in part.state()

    def press_save():
        window.save_button.invoke()
        until = time.time() + 8
        while (window.busy or window.answer) and time.time() < until:
            root.update()
            time.sleep(0.01)

    see("opens saying that no key is saved", "No key is saved yet" in shown() and off(window.remove_button), shown())
    see("the key is hidden while it is typed", window.field.cget("show") == "\u2022")
    window.save_button.invoke()
    see("saving nothing: asks for a key", "Paste your key first" in shown(), shown())
    window.paste_button.invoke()
    see("nothing to paste: says so", "no text to paste" in shown(), shown())
    board["text"] = f" {MADE_UP}\n"
    window.paste_button.invoke()
    see("pasting fills the field", window.text.get() == MADE_UP and "Now press Save" in shown(), shown())
    here.give(401, {"error": "x"})
    press_save()
    see("wrong key: says so and keeps nothing", "does not accept" in shown() and "Nothing was saved" in shown()
        and ok.read(TEST) is None and board["text"] is not None, shown())
    here.give(503, {"error": "x"})
    press_save()
    see("Ollama out of order: keeps nothing", "right now" in shown() and ok.read(TEST) is None, shown())
    here.give(200, DOLLARS)
    here.slow = 0.5
    window.save_button.invoke()
    root.update()
    see("while it asks, nothing can be pressed", all(off(b) for b in (window.save_button, window.paste_button,
                                                                      window.field, window.remove_button)))
    press_save()
    see("right key: saved, with the credits", shown().startswith("Saved. Ollama accepts this key. You have 72.50")
        and ok.read(TEST) == MADE_UP, shown())
    see("the field and the clipboard are emptied", window.text.get() == "" and board["text"] is None)
    see("the button now closes the window", window.save_button.cget("text") == "Close")
    board["text"] = "second-" + MADE_UP
    window.paste_button.invoke()
    see("another key can be given", window.save_button.cget("text") == "Save key")
    board["text"] = "something else the user copied"
    here.give(200, OLDER)
    press_save()
    see("the new key replaces the old one", ok.read(TEST) == "second-" + MADE_UP and "75%" in shown(), shown())
    see("other copied text is left alone", board["text"] == "something else the user copied")
    window.text.set("third-" + MADE_UP)
    here.give(401, {"error": "x"})
    press_save()
    see("a wrong new key does not lose the old one", ok.read(TEST) == "second-" + MADE_UP and not off(window.remove_button))
    window.remove_button.invoke()
    see("Remove key takes it out", ok.read(TEST) is None and "Removed" in shown() and off(window.remove_button), shown())
    root.destroy()
    ok.keep(MADE_UP, TEST)
    window = ok.Window(TEST)
    see("opened again with a key saved: says so, shows nothing of it", "already saved" in window.status.cget("text")
        and window.text.get() == "" and not off(window.remove_button))
    window.root.destroy()
    ok.remove(TEST)

    print("\nAfterwards")
    see("the real entry was not touched", (ok.read() is not None) == real_there)


def main() -> int:
    what = sys.argv[1:]
    if what == ["leave"]:
        ok.keep(MADE_UP, TEST)
        print("The made-up key was put in the store.")
        return 0
    if what == ["find"]:
        found = ok.read(TEST) == MADE_UP
        ok.remove(TEST)
        print("The made-up key was found and taken out." if found else "The made-up key is not there.")
        return 0 if found else 1
    if what == ["real"]:
        accepted, sentence = ok.check(MADE_UP)
        print(accepted, sentence)
        return 0 if accepted is False else 1

    class Both(io.StringIO):
        def write(self, text):
            out.write(text)
            return super().write(text)

    out, said = sys.stdout, Both()
    with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        all_checks()
    see("no part of a key was printed", MADE_UP not in said.getvalue() and MADE_UP[:12] not in said.getvalue())
    print(f"\n{sum(results)} of {len(results)} pass")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
