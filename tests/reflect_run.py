"""Runs a copy of eyes.py whose reflections go to a stand-in on this laptop instead of ollama.com. Every connection that
would leave the laptop is blocked, and the key is a made-up one: the real key is never read.

Usage: reflect_run.py <path to eyes.py> <port of the stand-in> <rest between his questions> <rest between two reflections>
                      <quiet before a reflection> [arguments for eyes.py ...]        all times in seconds
"""
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ollama_standin  # noqa: E402

ollama_standin.only_this_laptop()

program, port = Path(sys.argv[1]).resolve(), int(sys.argv[2])
questions, rest, settle = (float(text) for text in sys.argv[3:6])
sys.argv = [str(program)] + sys.argv[6:]
sys.path[:1] = [str(program.parent)]                    # his own files first, and nothing from this folder any more
spec = importlib.util.spec_from_file_location("eyes", program)
eyes = importlib.util.module_from_spec(spec)
sys.modules["eyes"] = eyes
spec.loader.exec_module(eyes)
import ollama_key  # noqa: E402

for module in (eyes.reflect, ollama_key):
    if Path(module.__file__).resolve().parent != program.parent:
        raise SystemExit(f"{module.__name__} does not come from the folder of the program")
ollama_standin.in_place(ollama_key, port)
eyes.MIND_REST_SECONDS, eyes.reflect.REST, eyes.reflect.SETTLE = questions, rest, settle
print(f"network blocked; ollama.com is a stand-in on port {port}; rests set to {questions}, {rest} and {settle} s", flush=True)
eyes.main()
print("END OF RUN: no line above starting with BLOCKED means no outgoing connection was tried", flush=True)
