"""The Ollama key lives beside the program now, in ollama_key.py. This points there, so that the tests that import it from
this folder, and the command that opens the window, go on working."""
import importlib.util
import runpy
import sys
from pathlib import Path

REAL = Path(__file__).resolve().parent.parent / "ollama_key.py"

if __name__ == "__main__":
    runpy.run_path(str(REAL), run_name="__main__")
else:                       # whoever imports this gets the real one, not a copy: what a test changes in it counts everywhere
    spec = importlib.util.spec_from_file_location(__name__, REAL)
    sys.modules[__name__] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sys.modules[__name__])
