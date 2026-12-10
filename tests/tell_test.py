"""Load a copy of his real memory (old format, no names) and put the naming logic through its paces."""
import json
import sys
import time
from pathlib import Path

dev, folder = sys.argv[1], Path(sys.argv[2])
sys.path.insert(0, dev)
import eyes  # noqa: E402
import torch  # noqa: E402

device = torch.device("cuda")
m = eyes.Memory(device, folder, 384)
if m.concepts:          # since 2026-12-08 his real memory holds names. These checks start from his things with none,
    m.concepts.clear()  # so the names, and what the guide model said of each thing, are taken off the copy first.
    for thing in m.things.values():
        for key in ("concept", "guess", "asks", "asked"):
            thing.pop(key, None)
    m.next_concept = 1
ids = sorted(m.things)
print(f"loaded old memory: {len(m.things)} things, {m.bank.shape[0]} fingerprints, {len(m.concepts)} concepts, protos {tuple(m.protos.shape)}")
a, b, c, d = ids[0], ids[1], ids[2], ids[3]
pages = folder / "pages"
listing = lambda: sorted(p.name for p in pages.glob("*")) if pages.exists() else []
checks = []


def check(label, ok):
    checks.append(ok)
    print(("PASS  " if ok else "FAIL  ") + label)


now = time.time()
check("name a thing", m.tell(a, "Mug", "", "Tester", now) and m.name_of(m.things[a]) == "Mug" and listing() == ["Mug.md"])
check("same name, other case and spacing -> one concept, one page",
      m.tell(b, "  mug ", "", "Tester", now + 1) and m.things[b]["concept"] == m.things[a]["concept"] and len(m.concepts) == 1 and listing() == ["Mug.md"])
check("tell him more without a new name", m.tell(a, "", "People drink coffee\nand tea from it.", "Tester", now + 2)
      and any(e["text"] == "People drink coffee and tea from it." for e in m.concepts[m.things[a]["concept"]]["told"]))
check("a part given another name moves alone", m.tell(b, "cup", "", "Tester", now + 3) and m.name_of(m.things[b]) == "cup"
      and m.concepts[m.things[a]["concept"]]["things"] == [a] and listing() == ["Mug.md", "cup.md"])
check("the old page drops the line that named the part that left",
      not any(e.get("thing") == b for e in m.concepts[m.things[a]["concept"]]["told"])
      and any(e["text"] == 'This is "cup", not "Mug".' for e in m.concepts[m.things[b]["concept"]]["told"]))
check("the only thing under a name is renamed, old page removed", m.tell(a, "Coffee mug", "", "Tester", now + 4)
      and m.name_of(m.things[a]) == "Coffee mug" and listing() == ["Coffee mug.md", "cup.md"])
check("merging the last thing of a name carries its notes over", m.tell(a, "CUP", "", "Tester", now + 5) and len(m.concepts) == 1
      and any("coffee" in e["text"] for e in next(iter(m.concepts.values()))["told"]) and listing() == ["cup.md"])
check("unknown thing refused", m.tell(999999, "x", "", "Tester", now) is False)
check("nothing said refused", m.tell(c, "   ", "", "Tester", now) is False)
check("more about a nameless thing refused", m.tell(c, "", "a note", "Tester", now) is False)

before = {p.resolve() for p in folder.parent.rglob("*") if p.is_file()}
odd = ["CON", "a/b:c*?\"<>|", "..\\..\\evil", "../../evil2", "x" * 200, "کپ", "café ☕", "nul.txt", "...", "A/B", "a b"]
ok = True
for i, name in enumerate(odd):
    ok &= m.tell(ids[4 + i], name, "", "Tester\x00\n<b>", now + 10 + i)
after = {p.resolve() for p in folder.parent.rglob("*") if p.is_file()}
outside = [str(p) for p in after - before if pages.resolve() not in p.parents]
check("odd names accepted", ok)
check("no file written outside the pages folder", not outside)
print("      pages now:", listing())
check("every concept has its own page", len(listing()) == len(m.concepts))
check("guide name cleaned of control characters", all("\x00" not in e["by"] and "\n" not in e["by"] for cpt in m.concepts.values() for e in cpt["told"]))

# -- the guide model's answers ------------------------------------------------
diary = lambda: [json.loads(line) for line in (folder / "diary.jsonl").read_text(encoding="utf-8").splitlines()]
g1, g2, g3, g4, g5 = ids[15:20]
m.guided(g1, "cat", "cat", "a tabby cat", 0.93, now + 20)
cat = m.concepts.get(m.things[g1].get("concept"))
check("the guide model names a nameless thing", cat is not None and cat["name"] == "cat")
check("its word is marked as the guide model's",
      cat.get("guide_only") is True and all(e.get("source") == "guide" for e in cat["told"])
      and m.things[g1]["guess"] == {"name": "cat", "line": "a tabby cat", "sure": 0.93}
      and diary()[-1].get("source") == "guide" and diary()[-1]["by"] == eyes.GUIDE_NAME)
m.guided(g2, "Cat", "Cat", "", 0.9, now + 21)
check("a second thing it names the same joins the first", m.things[g2].get("concept") == cat["id"] and cat["things"] == [g1, g2])
m.guided(g3, "", "boat", "sunset over a lake", 0.6, now + 22)
check("an unsure answer is kept as a guess, not a name",
      m.name_of(m.things[g3]) is None and m.things[g3]["guess"]["name"] == "boat" and m.things[g3]["asks"] == 1)
check("the diary says it was unsure", diary()[-1]["event"] == "guide_unsure" and diary()[-1]["guess"] == "boat")
check("the guide model cannot rename what has a name",
      m.tell(a, "dog", "", eyes.GUIDE_NAME, now + 23, source="guide") is False and m.name_of(m.things[a]) == "cup")
m.guided(a, "dog", "dog", "", 0.99, now + 24)
check("nor through an answer that arrives late", m.name_of(m.things[a]) == "cup")
check("nor add notes to it", m.tell(a, "", "a note from the model", eyes.GUIDE_NAME, now + 24, source="guide") is False)
check("a person agreeing makes the name a person's word", m.tell(g1, " CAT ", "", "Tester", now + 25) and cat.get("guide_only") is False
      and any(e["text"] == 'Yes, this is "cat".' and "source" not in e for e in cat["told"]) and diary()[-1].get("confirmed") is True)
count = len(diary())
check("agreeing twice changes nothing", m.tell(g1, "cat", "", "Tester", now + 26) is True and len(diary()) == count)
check("a person renaming a part the guide model named moves it alone",
      m.tell(g2, "Tom", "", "Tester", now + 27) and m.name_of(m.things[g2]) == "Tom" and cat["things"] == [g1]
      and not m.concepts[m.things[g2]["concept"]].get("guide_only") and not any(e.get("thing") == g2 for e in cat["told"]))
m.guided(g4, "lamp", "lamp", "", 0.9, now + 28)
lamp = m.concepts[m.things[g4]["concept"]]
check("renaming the only part of a guide name makes it a person's",
      lamp.get("guide_only") is True and m.tell(g4, "desk lamp", "", "Tester", now + 29) and lamp["name"] == "desk lamp" and lamp.get("guide_only") is False)
m.guided(g5, "plant", "plant", "green leaves in a pot", 0.88, now + 30)
check("a made-up thing id is ignored", m.guided(999999, "x", "x", "", 0.99, now) is None)

m.save()
cat_page = (pages / "cat.md").read_text(encoding="utf-8")
print("\n--- cat.md ---\n" + cat_page)
check("the page keeps the guide model's words apart from people's",
      cat_page.index("## What he was told") < cat_page.index('by Tester: Yes, this is "cat".') < cat_page.index("## What the guide model said")
      < cat_page.index(f'about thing #{g1}: This is "cat".') < cat_page.index("## What he has seen")
      and 'The guide model describes it as "a tabby cat".' in cat_page)
check("a page with no guide words has no guide section", "guide model said" not in (pages / "cup.md").read_text(encoding="utf-8"))
(pages / "my notes.md").write_text("mine, not his", encoding="utf-8")
m2 = eyes.Memory(device, folder, 384)
plant = m2.concepts[m2.things[g5]["concept"]]
check("what the guide model said survives a restart",
      plant.get("guide_only") is True and m2.things[g5]["guess"]["line"] == "green leaves in a pot"
      and m2.concepts[m2.things[g1]["concept"]].get("guide_only") is False and m2.things[g3]["guess"]["name"] == "boat")
check("names survive a restart", len(m2.concepts) == len(m.concepts) and m2.name_of(m2.things[a]) == "cup" and m2.bank.shape[0] == m.bank.shape[0])
snap = json.loads(m2.snapshot())
check("snapshot carries concepts", len(snap["concepts"]) == len(m.concepts) and "concept" in next(t for t in snap["things"] if t["id"] == a))

# straight after a restart: he knows which pages are his, and tidies them when a name goes out of use
his = [n for n in listing() if n != "my notes.md"]
check("after a restart he knows the pages he wrote", sorted(m2.written) == his and len(his) == len(m2.concepts))
slash, spaced = ids[4 + odd.index("A/B")], ids[4 + odd.index("a b")]
old_spaced = [n for n in his if n.startswith("a b (")]
check("two names that make the same file name got two pages", "A B.md" in his and len(old_spaced) == 1)
check("rename straight after a restart", m2.tell(slash, "zebra", "", "Tester", now + 40))
after_rename = listing()
print("      pages now:", after_rename)
check("the old page is gone, the new one is there", "zebra.md" in after_rename and "A B.md" not in after_rename)
check("the other page took the freed file name and was not lost",
      "a b.md" in after_rename and old_spaced[0] not in after_rename and (pages / "a b.md").read_text(encoding="utf-8").startswith("# a b"))
check("still one page per name", len([n for n in after_rename if n != "my notes.md"]) == len(m2.concepts))
check("a file of yours in the pages folder is left alone", (pages / "my notes.md").read_text(encoding="utf-8") == "mine, not his")

diary_lines = lambda: len((folder / "diary.jsonl").read_text(encoding="utf-8").splitlines())
count = diary_lines()
check("telling him what he already knows is accepted but adds no diary line",
      m2.tell(a, " CUP ", "", "Tester", now + 50) is True and diary_lines() == count)
check("a note with the same name is kept, and the diary calls it more, not a new name",
      m2.tell(a, "cup", "It has a handle.", "Tester", now + 51) and diary_lines() == count + 1
      and json.loads((folder / "diary.jsonl").read_text(encoding="utf-8").splitlines()[-1]).get("renamed") is False)
print("\n--- cup.md ---\n" + (pages / "cup.md").read_text(encoding="utf-8"))
m2.forget()
kept = [p for p in (folder / "forgotten").rglob("pages") if p.is_dir()]
check("forget moves the pages too", not pages.exists() and len(kept) == 1 and len(m2.concepts) == 0)
print("\nALL PASS" if all(checks) else "\nSOME FAILED")
