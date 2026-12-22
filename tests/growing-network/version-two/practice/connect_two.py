"""Changes the connected copy of version one into the one for version two."""
import sys; from pathlib import Path
p = Path(sys.argv[1]) / "eyes.py"; t = p.read_text(encoding="utf-8")
def mend(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
mend("            if any(any(cell.today) for cell in self.net.cells):      # he was closed before he could sleep on it\n",
     "            if self.net.unslept:             # he was closed before he could sleep on it\n")
mend('memory.note("noticed", what="everything", text="Almost nothing he expects is here")',
     'memory.note("noticed", what="everything", text="Almost nothing is where he expects it")')
p.write_text(t, encoding="utf-8", newline="\n"); print("ok")
