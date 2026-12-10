"""Runs a copy of eyes.py with every outgoing connection blocked and a shorter rest between his questions.
Usage: mind_run.py <path to eyes.py> <rest seconds> [arguments for eyes.py ...]
Connections to this computer itself (the viewer page) are let through. Every blocked attempt is printed at once."""
import importlib.util
import socket
import sys

LOCAL = {"127.0.0.1", "localhost", "::1", "None", ""}
real_connect, real_connect_ex = socket.socket.connect, socket.socket.connect_ex
real_create, real_lookup = socket.create_connection, socket.getaddrinfo


def host(address) -> str:
    return str(address[0]) if isinstance(address, (tuple, list)) and address else str(address)


def refuse(what: str):
    print(f"BLOCKED: {what}", flush=True)
    raise OSError("network is blocked for this test")


def connect(self, address, *args, **kwargs):
    return real_connect(self, address, *args, **kwargs) if host(address) in LOCAL else refuse(f"connect {host(address)}")


def connect_ex(self, address, *args, **kwargs):
    return real_connect_ex(self, address, *args, **kwargs) if host(address) in LOCAL else refuse(f"connect_ex {host(address)}")


def create_connection(address, *args, **kwargs):
    return real_create(address, *args, **kwargs) if host(address) in LOCAL else refuse(f"create_connection {host(address)}")


def lookup(name, *args, **kwargs):
    return real_lookup(name, *args, **kwargs) if str(name) in LOCAL else refuse(f"lookup {name}")


socket.socket.connect, socket.socket.connect_ex = connect, connect_ex
socket.create_connection, socket.getaddrinfo = create_connection, lookup

program, rest = sys.argv[1], float(sys.argv[2])
sys.argv = [program] + sys.argv[3:]
spec = importlib.util.spec_from_file_location("eyes", program)
eyes = importlib.util.module_from_spec(spec)
sys.modules["eyes"] = eyes
spec.loader.exec_module(eyes)
eyes.MIND_REST_SECONDS = rest
print(f"network blocked; rest between his questions set to {rest} s", flush=True)
eyes.main()
print("END OF RUN: no line above starting with BLOCKED means no outgoing connection was tried", flush=True)
