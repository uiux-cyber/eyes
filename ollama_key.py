"""The Ollama key: the small window where the user gives it, and the way his reflections and the tests use it.

Windows keeps the key in its own password store (Control Panel, Credential Manager, Windows Credentials), for this
Windows account on this laptop only. It is never written to a file, never printed and never put in a setting that
other programs read. It is sent to one address only, https://ollama.com.

Usage: ollama_key.py            opens the window (paste the key, or remove it)
       ollama_key.py check      says whether a key is kept and whether Ollama accepts it; prints no part of it
       ollama_key.py remove     takes it out of the store

For the program (reflect.py) and the tests: read() gives the key or None, and send() makes one request to ollama.com
with it. Nothing else in the project should touch the key. Standard library only.
"""
import ctypes
import http.client
import json
import re
import ssl
import sys
import threading
import time
from ctypes import wintypes

HOST = "ollama.com"                 # the only address the key is ever sent to
NAME = "Eyes: Ollama key"           # what the entry is called in Windows' password store


# ---------------------------------------------------------------- Windows' password store

GENERIC, THIS_LAPTOP, NOT_FOUND = 1, 2, 1168


class _Credential(ctypes.Structure):
    _fields_ = [("Flags", wintypes.DWORD), ("Type", wintypes.DWORD), ("TargetName", wintypes.LPWSTR),
                ("Comment", wintypes.LPWSTR), ("LastWritten", wintypes.FILETIME),
                ("CredentialBlobSize", wintypes.DWORD), ("CredentialBlob", ctypes.POINTER(ctypes.c_ubyte)),
                ("Persist", wintypes.DWORD), ("AttributeCount", wintypes.DWORD), ("Attributes", ctypes.c_void_p),
                ("TargetAlias", wintypes.LPWSTR), ("UserName", wintypes.LPWSTR)]


_store = ctypes.WinDLL("advapi32", use_last_error=True)
_store.CredWriteW.argtypes = [ctypes.POINTER(_Credential), wintypes.DWORD]
_store.CredWriteW.restype = wintypes.BOOL
_store.CredReadW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                             ctypes.POINTER(ctypes.POINTER(_Credential))]
_store.CredReadW.restype = wintypes.BOOL
_store.CredDeleteW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD]
_store.CredDeleteW.restype = wintypes.BOOL
_store.CredFree.argtypes = [ctypes.c_void_p]
_store.CredFree.restype = None


def keep(key: str, name: str = NAME) -> None:
    """Gives the key to Windows to keep. Replaces the one kept under the same name."""
    raw = key.encode("utf-16-le")
    held = (ctypes.c_ubyte * len(raw)).from_buffer_copy(raw)
    entry = _Credential(Type=GENERIC, TargetName=name, Comment="Used by the Eyes project to reach ollama.com",
                        CredentialBlobSize=len(raw), CredentialBlob=ctypes.cast(held, ctypes.POINTER(ctypes.c_ubyte)),
                        Persist=THIS_LAPTOP, UserName="ollama")
    if not _store.CredWriteW(ctypes.byref(entry), 0):
        raise ctypes.WinError(ctypes.get_last_error())


def read(name: str = NAME) -> str | None:
    """The kept key, or None if there is none."""
    found = ctypes.POINTER(_Credential)()
    if not _store.CredReadW(name, GENERIC, 0, ctypes.byref(found)):
        error = ctypes.get_last_error()
        if error == NOT_FOUND:
            return None
        raise ctypes.WinError(error)
    try:
        entry = found.contents
        return ctypes.string_at(entry.CredentialBlob, entry.CredentialBlobSize).decode("utf-16-le")
    finally:
        _store.CredFree(found)


def remove(name: str = NAME) -> bool:
    """Takes the key out of the store. False if there was none."""
    if _store.CredDeleteW(name, GENERIC, 0):
        return True
    error = ctypes.get_last_error()
    if error == NOT_FOUND:
        return False
    raise ctypes.WinError(error)


# ---------------------------------------------------------------- ollama.com

def _connect(wait: float) -> http.client.HTTPConnection:
    return http.client.HTTPSConnection(HOST, timeout=wait, context=ssl.create_default_context())


def send(key: str | None, method: str, path: str, body: dict | None = None, wait: float = 30,
         most: float | None = None) -> tuple[int, bytes]:
    """One request to ollama.com: the status and the reply. Without a key (None) it asks what anyone may ask. `wait` is
    the longest silence he puts up with, `most` the longest time in all, both in seconds. http.client never follows a
    redirect, so the key cannot be carried to another address."""
    until = None if most is None else time.monotonic() + most
    line = _connect(wait)
    try:
        line.request(method, path, body=None if body is None else json.dumps(body).encode("utf-8"),
                     headers={**({"Authorization": "Bearer " + key} if key else {}), "Content-Type": "application/json",
                              "Accept": "application/json", "User-Agent": "python-http-client"})
        reply = line.getresponse()
        if until is None:
            return reply.status, reply.read()
        parts = []
        while part := reply.read1(1 << 16):      # piece by piece: a reply that only trickles in must not take forever
            parts.append(part)
            if time.monotonic() > until:
                raise TimeoutError("the reply took too long")
        return reply.status, b"".join(parts)
    finally:
        line.close()


def credits_left(found) -> str:
    """What Ollama says is left, in plain words. Older plans count in parts of a session and a week."""
    def number(box, name):
        value = box.get(name) if isinstance(box, dict) else None
        return value if isinstance(value, (int, float)) and not isinstance(value, bool) else None

    found = found if isinstance(found, dict) else {}
    included, bought, parts = found.get("included"), found.get("purchased"), []
    if number(included, "balance_usd") or number(included, "allowance_usd"):     # an account without a plan has neither
        parts.append(f"{number(included, 'balance_usd') or 0:.2f} dollars of your plan's monthly credits")
    for part, word in (("session", "session"), ("weekly", "week")):
        share = number(included.get(part) if isinstance(included, dict) else None, "remaining_percent")
        if share is not None:
            parts.append(f"{share:.0f}% of this {word}'s use")
    if number(bought, "balance_usd") is not None:
        parts.append(f"{number(bought, 'balance_usd'):.2f} dollars of bought credits")
    if not parts:
        return "It did not say how many credits are left."
    return f"You have {' and '.join([', '.join(parts[:-1])] * (len(parts) > 1) + parts[-1:])} left."


def check(key: str) -> tuple[bool | None, str]:
    """Whether Ollama accepts the key, and one plain sentence. None means that it could not be found out. This asks
    for the balance only; no model runs and nothing is spent."""
    try:
        status, raw = send(key, "GET", "/api/balance")
    except Exception:               # its text could hold the request, so it is not passed on
        return None, "Ollama could not be reached. Check the internet connection and try again."
    if status == 200:
        try:
            return True, credits_left(json.loads(raw))
        except ValueError:
            return True, credits_left(None)
    if status == 401:
        return False, "Ollama does not accept this key."
    if status == 403:
        return False, "Ollama refused this key. The account may be suspended."
    if status == 429:
        return None, "Ollama asks to wait. Try again in a minute."
    if status >= 500:
        return None, "Ollama cannot check keys right now. Try again in a minute."
    return None, f"Ollama gave an answer I did not expect (number {status})."


# ---------------------------------------------------------------- the window

def clean(text: str) -> str:
    """The key itself, if it was copied with its name, quotes or line ends around it."""
    text = text.strip()
    text = re.sub(r"^(?:export\s+|set\s+|\$env:)?OLLAMA_API_KEY\s*=\s*", "", text, flags=re.I)
    text = re.sub(r"^(?:Authorization:\s*)?Bearer\s+", "", text.strip("\"' "), flags=re.I)
    return text.strip("\"' ")


def odd(key: str) -> str | None:
    """What is wrong with the look of it, or None. Ollama decides whether it is a real key."""
    if not key:
        return "Paste your key first."
    if key.startswith("ssh-"):
        return "That is a device key (it starts with ssh-). The API key is the other kind."
    if not re.fullmatch(r"[\x21-\x7e]{12,512}", key):
        return "That does not look like an API key. It should be one long piece of text without spaces."
    return None


class Window:
    PLAIN, GOOD, BAD = "#3d3d3d", "#17692f", "#b3261e"

    def __init__(self, name: str = NAME):
        import tkinter as tk
        from tkinter import font, ttk
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)      # sharp letters on a scaled screen
        except (AttributeError, OSError):
            pass
        self.tk, self.name, self.answer, self.busy = tk, name, None, False
        root = self.root = tk.Tk()
        root.withdraw()                                         # nothing is seen until show()
        root.title("Eyes: Ollama key")
        root.resizable(False, False)
        root.configure(bg="white")
        size = root.winfo_fpixels("1i") / 96

        def px(n):
            return round(n * size)

        font.nametofont("TkDefaultFont").configure(family="Segoe UI", size=10)
        font.nametofont("TkTextFont").configure(family="Segoe UI", size=10)
        style = ttk.Style(root)
        style.configure("TButton", padding=(px(12), px(4)))
        style.configure("White.TFrame", background="white")
        page = ttk.Frame(root, style="White.TFrame", padding=(px(24), px(20), px(24), px(20)))
        page.grid()

        def words(text, row, below, **more):
            label = tk.Label(page, text=text, bg="white", fg=self.PLAIN, justify="left", anchor="nw",
                             wraplength=px(440), **more)
            label.grid(row=row, column=0, columnspan=2, sticky="ew", pady=(0, px(below)))
            return label

        words("Your Ollama key", 0, 4, font=("Segoe UI Semibold", 15))
        words("Windows keeps it in its own password store on this laptop. It is only sent to ollama.com.", 1, 16)
        words("API key", 2, 4, font=("Segoe UI Semibold", 10))
        self.text = tk.StringVar(root)
        self.text.trace_add("write", self.changed)
        self.field = ttk.Entry(page, show="\u2022", width=44, textvariable=self.text)
        self.field.grid(row=3, column=0, sticky="ew", ipady=px(3))
        self.paste_button = ttk.Button(page, text="Paste", command=self.paste)
        self.paste_button.grid(row=3, column=1, padx=(px(8), 0))
        page.columnconfigure(0, weight=1)
        self.status = words("", 4, 16, height=3)
        self.status.grid_configure(pady=(px(10), px(8)))
        row = ttk.Frame(page, style="White.TFrame")
        row.grid(row=5, column=0, columnspan=2, sticky="e")
        self.remove_button = ttk.Button(row, text="Remove key", command=self.take_out)
        self.remove_button.grid(row=0, column=0, padx=(0, px(8)))
        self.save_button = ttk.Button(row, text="Save key", command=self.save, default="active")
        self.save_button.grid(row=0, column=1)
        self.field.bind("<Return>", lambda _: self.save_button.invoke())
        root.bind_class("TButton", "<Return>", lambda event: event.widget.invoke())
        root.bind("<Escape>", lambda _: root.destroy())

        if read(self.name):
            self.say("A key is already saved. Saving a new one replaces it.")
        else:
            self.say("No key is saved yet.")
            self.remove_button.state(["disabled"])

    def show(self) -> None:
        root = self.root
        root.update_idletasks()
        wide, high = root.winfo_reqwidth(), root.winfo_reqheight()
        root.geometry(f"+{(root.winfo_screenwidth() - wide) // 2}+{(root.winfo_screenheight() - high) // 3}")
        root.deiconify()
        root.attributes("-topmost", True)                       # in front of the window it was started from
        root.after(600, lambda: root.attributes("-topmost", False))
        root.focus_force()
        self.field.focus_set()
        root.mainloop()

    def say(self, text: str, colour: str = PLAIN) -> None:
        self.status.configure(text=text, fg=colour)

    def paste(self) -> None:
        try:
            text = self.root.clipboard_get()
        except self.tk.TclError:
            self.say("There is no text to paste. Copy your key first.", self.BAD)
            return
        self.text.set(clean(text))
        self.say("Pasted. Now press Save key.")

    def changed(self, *_) -> None:
        """Back to saving, after a key was saved and another one is given."""
        if self.text.get():
            self.save_button.configure(text="Save key", command=self.save)

    def wait_for(self, on: bool) -> None:
        self.busy = on
        for part in (self.save_button, self.paste_button, self.field):
            part.state(["disabled" if on else "!disabled"])
        self.remove_button.state(["!disabled" if not on and read(self.name) else "disabled"])

    def save(self) -> None:
        if self.busy:
            return
        key = clean(self.text.get())
        trouble = odd(key)
        if trouble:
            self.say(trouble, self.BAD)
            return
        self.wait_for(True)
        self.say("Asking Ollama whether it accepts this key\u2026")
        self.answer = None
        threading.Thread(target=self._ask, args=(key,), daemon=True).start()
        self.root.after(100, self._look)

    def _ask(self, key: str) -> None:
        self.answer = (key, *check(key))

    def _look(self) -> None:
        if self.answer is None:
            self.root.after(100, self._look)
            return
        (key, accepted, sentence), self.answer = self.answer, None
        if accepted:
            try:
                keep(key, self.name)
            except OSError:
                accepted, sentence = None, "Ollama accepts this key, but Windows could not store it."
        self.wait_for(False)
        if not accepted:                                        # kept only if Ollama accepts it
            self.say(f"{sentence} Nothing was saved.", self.BAD)
            return
        self.text.set("")
        self.forget_copy(key)
        self.say(f"Saved. Ollama accepts this key. {sentence}", self.GOOD)
        self.save_button.configure(text="Close", command=self.root.destroy)
        self.save_button.focus_set()

    def forget_copy(self, key: str) -> None:
        """Empties the clipboard if the key is still in it, so that the next paste, in a chat perhaps, is not the key."""
        try:
            if clean(self.root.clipboard_get()) == key:
                self.root.clipboard_clear()
                self.root.update()
        except self.tk.TclError:
            pass

    def take_out(self) -> None:
        remove(self.name)
        self.wait_for(False)
        self.say("Removed from this laptop. To switch the key off everywhere, delete it on ollama.com.")


def main() -> int:
    what = sys.argv[1:]
    if what == ["check"]:
        key = read()
        if not key:
            print("No key is saved.")
            return 1
        accepted, sentence = check(key)
        print(f"Ollama accepts the saved key. {sentence}" if accepted else sentence)
        return 0 if accepted else 1
    if what == ["remove"]:
        print("Removed." if remove() else "No key was saved.")
        return 0
    if what:
        print(__doc__)
        return 2
    Window().show()
    print("A key is saved." if read() else "No key is saved.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
