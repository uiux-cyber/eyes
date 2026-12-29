"""A stand-in for ollama.com on this laptop, for the checks of his reflections (reflect_test.py, reflect_drive.py).

only_this_laptop() blocks every connection that leaves the laptop. StandIn answers the way Ollama does: the list of its
models to anyone, and to a request for a line a reply in pieces, one JSON object to a row. in_place() puts it where the
program expects ollama.com, with a made-up key: the real one is never read. Standard library only.
"""
import http.client
import json
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MADE_UP = "made-up-key-0123456789abcdef.not-a-real-one"
MODEL, DIGEST = "kimi-k3.1-pro", "dae5e179170d" + "0" * 52
LOCAL = {"127.0.0.1", "localhost", "::1", "None", ""}


def only_this_laptop(also: str = "", say=print) -> list[str]:
    """From here on this program reaches nothing but this laptop, and the one place in `also` over its locked port. Every
    other try is said and goes on the list that is given back."""
    tried, let_in = [], set(LOCAL)
    connect, connect_ex = socket.socket.connect, socket.socket.connect_ex
    create, look_up = socket.create_connection, socket.getaddrinfo

    def place(address) -> tuple[str, int]:
        return (str(address[0]), int(address[1])) if isinstance(address, (tuple, list)) and len(address) > 1 else (str(address), 0)

    def allowed(address) -> bool:
        host, port = place(address)
        return host in LOCAL or (bool(also) and port == 443 and (host == also or host in let_in))

    def refuse(what: str):
        tried.append(what)
        say(f"BLOCKED: {what}", flush=True)
        raise OSError("network is blocked for this test")

    def guard(real, what):
        return lambda self, address, *a, **k: real(self, address, *a, **k) if allowed(address) else refuse(f"{what} {place(address)[0]}")

    def names(name, *a, **k):
        if str(name) not in LOCAL and not (also and str(name) == also):
            refuse(f"lookup {name}")
        found = look_up(name, *a, **k)
        if also and str(name) == also:
            let_in.update(str(row[4][0]) for row in found)
        return found

    socket.socket.connect, socket.socket.connect_ex = guard(connect, "connect"), guard(connect_ex, "connect_ex")
    socket.create_connection = lambda address, *a, **k: create(address, *a, **k) if allowed(address) else refuse(f"create_connection {place(address)[0]}")
    socket.getaddrinfo = names
    return tried


def in_place(ollama_key, port: int, key: str | None = MADE_UP) -> list[int]:
    """The program asks the stand-in instead of ollama.com. Gives back a list that grows each time it wants the key."""
    wanted = []

    def read(*_):
        wanted.append(1)
        return key

    ollama_key.read = read
    ollama_key._connect = lambda wait: http.client.HTTPConnection("127.0.0.1", port, timeout=wait)
    return wanted


def rows(text: str, model: str = MODEL, ended: str = "stop") -> list[dict]:
    """A whole reply: he thinks, then writes the text in two pieces, then says that he is done."""
    half = len(text) // 2
    return [{"model": model, "message": {"role": "assistant", "content": "", "thinking": "hm "}, "done": False},
            {"model": model, "message": {"role": "assistant", "content": text[:half]}, "done": False},
            {"model": model, "message": {"role": "assistant", "content": text[half:]}, "done": False},
            {"model": model, "message": {"role": "assistant", "content": ""}, "done": True, "done_reason": ended,
             "prompt_eval_count": 2200, "eval_count": 300}]


class StandIn:
    """`plan` and `models` hold what the next requests get, first come first served; with nothing planned all is well.
    A step is ("line", text), ("rows", rows), ("raw", bytes), ("status", number), ("onward", address), ("silent", seconds),
    ("trickle", seconds) or ("cut", rows): these rows, and then the line goes dead."""

    def __init__(self, slow=lambda: 0.0):
        self.asked: list[dict] = []         # what arrived: when, how, where, which key, and the words, as they came
        self.plan: list[tuple] = []
        self.models: list[tuple] = []
        self.on_arrival = None              # called when a request for a line has arrived, before it is answered
        self.slow = slow                    # how many seconds he takes over a line
        self.busy = 0                       # requests for a line that are being answered right now
        outer = self

        class Reply(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *_):
                pass

            def whole(self, status: int, raw: bytes, **more):
                self.send_response(status)
                for name, value in more.items():
                    self.send_header(name, value)
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def piece(self, raw: bytes):
                self.wfile.write(f"{len(raw):x}\r\n".encode() + raw + b"\r\n")
                self.wfile.flush()

            def in_pieces(self, pieces, end: bool = True):
                self.send_response(200)
                self.send_header("Content-Type", "application/x-ndjson")
                self.send_header("Transfer-Encoding", "chunked")
                self.end_headers()
                for row in pieces:
                    self.piece(json.dumps(row).encode() + b"\n")
                if end:
                    self.wfile.write(b"0\r\n\r\n")
                else:
                    self.close_connection = True

            def arrived(self) -> dict:
                body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                came = {"t": time.time(), "how": self.command, "where": self.path, "key": self.headers.get("Authorization"), "body": body}
                outer.asked.append(came)
                return came

            def give(self, step: tuple):
                kind, *what = step
                if kind == "status":
                    self.whole(what[0], b'{"error": "made to fail by the test"}')
                elif kind == "onward":
                    self.whole(302, b"", Location=what[0])
                elif kind == "raw":
                    self.whole(200, what[0])
                elif kind == "silent":
                    time.sleep(what[0])
                    self.close_connection = True
                elif kind == "trickle":
                    until = time.time() + what[0]

                    def drops():
                        while time.time() < until:
                            time.sleep(0.05)
                            yield rows("")[0]
                    self.in_pieces(drops())
                else:
                    self.in_pieces(rows(what[0]) if kind == "line" else what[0], end=kind != "cut")

            def do_GET(self):
                self.arrived()
                if self.path != "/api/tags":
                    return self.whole(404, b"{}")
                try:
                    if outer.models:
                        return self.give(outer.models.pop(0))
                    self.whole(200, json.dumps({"models": [{"name": "another-model", "digest": "0" * 64},
                                                           {"name": MODEL, "digest": DIGEST}]}).encode())
                except OSError:
                    self.close_connection = True

            def do_POST(self):
                came = self.arrived()
                if self.path != "/api/chat":
                    return self.whole(404, b"{}")
                if outer.on_arrival:
                    outer.on_arrival(came)
                outer.busy += 1
                try:
                    if outer.plan:
                        return self.give(outer.plan.pop(0))
                    name = json.loads(came["body"])["messages"][-1]["content"].split('"', 2)[1]
                    time.sleep(outer.slow())
                    self.give(("line", f"REFLECTION: My guide told me about the {name}. I read what a {name} is. I think the stand-in wrote this about the {name}."))
                except OSError:             # the program did not wait any longer
                    self.close_connection = True
                finally:
                    outer.busy -= 1

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Reply)
        self.server.daemon_threads = True
        self.port = self.server.server_address[1]
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def lines(self) -> list[dict]:
        """The requests for a line that arrived."""
        return [came for came in self.asked if came["how"] == "POST"]
