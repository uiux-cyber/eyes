"""Checks that a failure inside his inner voice never stops his eyes: the two calls made from the looking loop
swallow whatever goes wrong and say so once, for his questions and for his thoughts. No camera, no models, no memory folder.
Usage: guard_test.py <folder that holds eyes.py>"""
import contextlib
import io
import queue
import sys

sys.path.insert(0, sys.argv[1])
import eyes  # noqa: E402

checks = []


def check(label, ok):
    checks.append(bool(ok))
    print(("PASS  " if ok else "FAIL  ") + label)


class BrokenMemory:
    """A memory whose every use fails, as a damaged page or a bug would."""
    def __getattr__(self, name):
        raise RuntimeError(f"memory.{name} is broken")


def boom(*args, **kwargs):
    raise ValueError("made to fail by the test")


# -- wonder(): called at every look ---------------------------------------------------------
mind = eyes.Mind(None, queue.Queue())
mind._wonder = boom
out = io.StringIO()
raised = None
with contextlib.redirect_stdout(out):
    try:
        for _ in range(3):
            mind.wonder(BrokenMemory(), [1, 2], 1000.0, 0)
    except Exception as error:  # noqa: BLE001
        raised = error
said = [line for line in out.getvalue().splitlines() if line.strip()]
check(f"a failure while looking for something to ask does not reach the looking loop ({raised!r})", raised is None)
check(f"it is said once, not at every look: {said}", len(said) == 1 and "inner voice" in said[0])

# -- wonder() with the real code and a memory that fails ------------------------------------
mind = eyes.Mind(None, queue.Queue())
out, raised = io.StringIO(), None
with contextlib.redirect_stdout(out):
    try:
        mind.wonder(BrokenMemory(), [1], 1000.0, 0)
        mind.wonder(BrokenMemory(), [1], 2000.0, 0)
    except Exception as error:  # noqa: BLE001
        raised = error
said = [line for line in out.getvalue().splitlines() if line.strip()]
check(f"the same with his own code running against a broken memory ({raised!r})", raised is None and len(said) == 1)

# -- took(): called between two looks when the language model has written something -----------
mind = eyes.Mind(None, queue.Queue())
mind.busy = True
out, raised = io.StringIO(), None
with contextlib.redirect_stdout(out):
    try:
        for _ in range(2):
            mind.took(eyes.Wondering(concept=1, signature="car|1", question="What is it for?", epoch=0), BrokenMemory(), 0, 1000.0)
    except Exception as error:  # noqa: BLE001
        raised = error
said = [line for line in out.getvalue().splitlines() if line.strip()]
check(f"a failure while taking in a question does not reach the looking loop ({raised!r})", raised is None)
check(f"it is said once: {said}", len(said) == 1 and "inner voice" in said[0])
check("and he is free to ask again afterwards", mind.busy is False)

# -- the same two calls, for his thoughts ------------------------------------------------------
mind = eyes.Mind(None, queue.Queue())
mind.state = "ready"                         # as if the language model were loaded: he now looks for a thought to write first
out, raised = io.StringIO(), None
with contextlib.redirect_stdout(out):
    try:
        mind.wonder(BrokenMemory(), [1], 1000.0, 0)
        mind.wonder(BrokenMemory(), [1], 2000.0, 0)
    except Exception as error:  # noqa: BLE001
        raised = error
said = [line for line in out.getvalue().splitlines() if line.strip()]
check(f"a failure while looking for something to think about does not reach the looking loop ({raised!r})",
      raised is None and len(said) == 1 and "inner voice" in said[0])

mind = eyes.Mind(None, queue.Queue())
mind.busy = True
out, raised = io.StringIO(), None
with contextlib.redirect_stdout(out):
    try:
        for _ in range(2):
            mind.took(eyes.Thinking(concept=1, basis="abc", thought="The car is my guide's.", epoch=0), BrokenMemory(), 0, 1000.0)
    except Exception as error:  # noqa: BLE001
        raised = error
said = [line for line in out.getvalue().splitlines() if line.strip()]
check(f"a failure while taking in a thought does not reach the looking loop ({raised!r})", raised is None)
check(f"it is said once: {said}", len(said) == 1 and "inner voice" in said[0])
check("and he is free to think again afterwards", mind.busy is False)

print(f"\n{sum(checks)} of {len(checks)} checks passed")
