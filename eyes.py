"""Eyes: he looks through the laptop camera and tags what is new and what he has seen before.
When a thing stays or comes back he asks what it is. A guide model on this laptop answers when it
is sure, and a guide (you, on the viewer page) can click any thing to name or correct it.
Once a thing has a name from you he asks you about it, and keeps your answers on its page.
From what you tell him about a name he writes one short thought of his own.
He looks the name up in his library (Wikipedia as text, kept on this laptop) and reads the first lines.
The viewer page has a view into his mind: what the language model was handed, what it wrote, what he kept.

Everything runs on this laptop, and nothing is sent anywhere unless you switch his reflections on, on the viewer page.
Then some text goes to ollama.com: a name, the last things you told him about it, and what he read. Never a picture.

Start:   .venv\\Scripts\\python.exe eyes.py --open
Viewer:  http://127.0.0.1:8765
"""
from __future__ import annotations

import argparse
import base64
import bz2
import copy
import hashlib
import html
import json
import math
import os
import queue
import re
import shutil
import sqlite3
import sys
import threading
import time
import webbrowser
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
MEMORY_DIR = ROOT / "memory"
MODELS_DIR = ROOT / "models"

# Keep the models inside this folder, and stay offline once the vision model is here.
os.environ.setdefault("HF_HOME", str(MODELS_DIR))
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
if any(Path(os.environ["HF_HOME"]).glob("hub/models--timm--*/snapshots/*/model.safetensors")):
    os.environ.setdefault("HF_HUB_OFFLINE", "1")

import cv2  # noqa: E402
import numpy as np  # noqa: E402
import timm  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reflect  # noqa: E402
from experience import FIELDS, FIELDS_X, FIELDS_Y, MOMENT, Experience, apart, day_of  # noqa: E402

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
MODEL_NAME = "vit_small_patch14_reg4_dinov2.lvd142m"
PATCH = 14
GRID_W, GRID_H = 46, 26            # he sees the view as 46 x 26 patches (644 x 364 pixels)
CAMERA_W, CAMERA_H = 1280, 720
VIEW_W, VIEW_H = 960, 540          # size of the picture sent to the viewer page
HOST, PORT = "127.0.0.1", 8765     # this machine only, never reachable from the network

# Measured on this laptop's camera: patches he has already seen score 0.84 or more against
# his memory, and pictures he has never seen score 0.30 to 0.60. The line sits between the two.
NEW_BELOW = 0.65          # a patch less similar than this to everything in memory is new
GROUP_ABOVE = 0.50        # new patches this similar to each other belong to the same thing
SAME_THING_ABOVE = 0.85   # a new-looking region this close to a known thing is another view of it
TRACK_ABOVE = 0.80        # how alike a region must stay, look to look, to count as the same one
MIN_PATCHES = 6           # smaller regions are ignored
MAX_GROUPS = 24           # the most separate things he will cut one look into
LOOK_SECONDS = 1.5        # how long he looks at something new before it becomes known
AWAY_SECONDS = 20.0       # gone this long and then back counts as "seen again"
STEADY_LOOKS = 5          # a known thing must be in view this many looks in a row to count
MAX_PRINTS_PER_THING = 1500
MAX_PRINTS = 150_000
SAVE_EVERY = 5.0          # seconds between writes of his memory to disk
SAVE_LAST = 10.0          # when he closes his eyes and a file of his is shut by another program: how long he keeps trying
OUTLINE_SCALE = 8         # outlines are drawn at 8x the patch grid, then smoothed

# What he asks about. Most of what he keeps is a passing scrap: only a thing that stays, or comes back,
# earns the question "what is this?". The guide model answers it if it can; otherwise he asks you.
ASK_AFTER_SECONDS = 6.0   # in view this long in all, or back after being away, and the thing has lasted
ASK_MIN_PATCHES = 12      # how big it must be in view at the moment he asks the guide model
GUIDE_MODEL = "florence-community/Florence-2-large"
GUIDE_NAME = "the guide model"
# The score is a weak signal. Objects it made up for an empty lake scored up to 0.78 and most right names
# 0.84 or more, but wrong names scored as high: the road under a car as "car" 0.89, snow as "ski" 0.93.
# A skier it rightly called "person" scored only 0.63 to 0.75.
GUIDE_SURE = 0.80         # the guide model's answer becomes the name only when it is at least this sure
GUIDE_TRIES = 2          # how many times he asks the guide model about one thing
GUIDE_RETRY_SECONDS = 60.0
# The guide model's words for a person are folded into one, so he does not sort people by how they look.
# On the one photo of a person tried so far it said "person" itself, so this has only run on made-up answers.
PERSON_WORDS = {"man", "woman", "boy", "girl", "lady", "gentleman", "human", "people", "men", "women", "guy"}
# A description that mentions a person is never shown to the language model, so his questions are not about looks.
PEOPLE_WORDS = PERSON_WORDS | {"person", "persons", "boys", "girls", "child", "children", "kid", "kids", "baby",
                               "he", "she", "his", "her"}
# What the guide model calls someone, or an animal. A name a person gives to such a thing is taken for its own name
# ("Omar", "Mimi") and is not looked up in his library, unless the name is the guide model's own word for it.
SOMEONE_WORDS = PEOPLE_WORDS - {"he", "she", "his", "her"}
ANIMAL_WORDS = {"animal", "pet", "cat", "dog", "bird", "fish", "horse", "rabbit", "hamster", "parrot", "turtle", "tortoise",
                "kitten", "puppy", "cow", "sheep", "goat", "duck", "chicken", "pig", "monkey", "lizard", "snake", "frog",
                "squirrel", "pigeon"}

# What he expects (see Noticer). Parts of a person, and what a person wears, count as that person.
WORN_WORDS = {"hand", "hands", "face", "head", "hair", "arm", "arms", "finger", "fingers", "thumb", "wrist", "elbow", "leg", "legs",
              "knee", "foot", "feet", "ear", "ears", "eye", "eyes", "nose", "mouth", "chin", "forehead", "neck", "shoulder",
              "shoulders", "body", "skin", "beard", "tie", "shirt", "sleeve", "collar", "jacket", "sweater", "hoodie", "coat",
              "dress", "skirt", "trousers", "pants", "jeans", "shorts", "suit", "uniform", "clothing", "clothes", "hat", "cap",
              "scarf", "glove", "gloves", "glasses", "sunglasses", "eyeglasses", "necklace", "bracelet", "earring", "earrings"}
# Other words for someone. The list cannot be complete: a word that is missing here would get a cell.
ROLE_WORDS = {"skier", "player", "driver", "rider", "worker", "runner", "swimmer", "dancer", "singer", "student", "teacher",
              "doctor", "nurse", "actor", "actress", "artist", "athlete", "soldier", "officer", "pilot", "chef", "waiter",
              "waitress", "farmer", "cyclist", "surfer", "skater", "snowboarder", "hiker", "climber", "pedestrian", "tourist",
              "bride", "groom", "couple", "crowd", "family", "friend", "friends", "adult", "teenager", "toddler", "infant",
              "someone", "somebody", "male", "female", "mother", "father", "brother", "sister", "son", "daughter", "wife",
              "husband", "colleague", "colleagues", "boss", "figure", "model", "portrait", "selfie"}
SEEN_SHARE = 0.25         # a thing counts for a minute when it was steadily in view for this share of it
HIDDEN_SHARE = 0.4        # someone, or something new, fills this share of a part of the view: he cannot tell what is behind
QUESTION_WAITS = 900.0    # a question about something he noticed waits this long for its turn, and then he lets it go
PATCH_X = np.tile((np.arange(GRID_W) + 0.5) / GRID_W, GRID_H)
PATCH_Y = np.repeat((np.arange(GRID_H) + 0.5) / GRID_H, GRID_W)
PATCH_FIELD = (PATCH_X * FIELDS_X).astype(int) + FIELDS_X * (PATCH_Y * FIELDS_Y).astype(int)
FIELD_SIZE = np.bincount(PATCH_FIELD, minlength=FIELDS)

# His questions. Once a person has named a thing he asks about it: first a set question, then questions that a small
# language model on this laptop writes from his notes. Your answers go on the thing's page.
MIND_MODEL = "MiniCPM5-2B-Q4_K_M.gguf"    # in models\mind, and never fetched while he runs
MIND_OPEN_AT_ONCE = 3     # the most questions he leaves waiting for you
MIND_PER_NAME = 4         # the most questions he asks about one name, skipped ones included
MIND_REST_SECONDS = 45.0  # the least time between two new questions
MIND_TRIES = 3            # how often the language model may try for one usable question

# His thoughts. From what people have told him about a name, the same language model writes one short thought.
# The wording further down and the 6 here were measured (see the README), so change them only with a new measurement.
MIND_THOUGHT_ENTRIES = 6  # a thought rests on the last 6 things people told him about a name
MIND_THOUGHT_REST = 5.0   # the least time between two thoughts

# Talking with him, and the view into his mind on the viewer page.
MIND_TRACE = 200          # how many lines the view into his mind keeps while he runs
TALK_WAITING = 4          # the most things said to him that may wait for an answer at once
TALK_NAMES = 3            # he is handed his page for at most this many of the names in what was said
TALK_KEPT = 40            # how many lines of earlier talk the viewer page shows again after a restart
# He does not talk yet. Neither language model on this laptop passed the test for it (tests\talk_trial.py holds the
# rules, the pages and both results). While this is False nothing typed to him is taken in, and the page has no box.
TALK = False

# His library: Wikipedia as text, on this laptop. library\fetch_wikipedia.bat brings the files and
# library\build_library.py lists their titles. He looks up the names people give him and reads the first lines.
LIBRARY_DIR = ROOT / "library"
# Where he looks. Only the Simple English Wikipedia for now: the whole English one ("en", which he would try second)
# failed its reading trial on 2026-12-08 (tests\library_pilot.py) and stays out until it passes one.
LIBRARY_WIKIS = ("simple",)
WIKI_NAMES = {"simple": "Simple English Wikipedia", "en": "English Wikipedia"}
LIBRARY_WAIT = 90.0       # how long a new name waits for the guide model's look at the thing before he reads about it
LIBRARY_REST = 6.0        # the least time between two lookups
LIBRARY_LETTERS = 320     # the most letters of a page he keeps
LIBRARY_LINKS = 6         # how many words linked in what he read he notes down
LIBRARY_MET = 2           # how many of those words he looks up as well

# His reflections (reflect.py): a line that joins what you told him with what he read, written on someone else's
# computers. Off until you switch them on. The switch has a file of its own, so a copy of his memory comes up switched off.
SENT_KEPT = 200           # how many of the requests that went out the viewer page can show; sent.jsonl keeps them all

GPU_TURN = threading.Lock()   # the guide model and the language model take turns on the graphics card


# ---------------------------------------------------------------------------
# The eye: one camera frame in, one fingerprint per patch out
# ---------------------------------------------------------------------------
class Eye:
    """The vision model. It describes each patch of the view as a fingerprint, without naming anything."""

    def __init__(self, device: torch.device):
        self.device = device
        self.size = (GRID_H * PATCH, GRID_W * PATCH)
        model = timm.create_model(MODEL_NAME, pretrained=True, num_classes=0, img_size=self.size)
        self.model = model.eval().to(device)
        cfg = timm.data.resolve_model_data_config(model)
        self.mean = torch.tensor(cfg["mean"], device=device).view(3, 1, 1)
        self.std = torch.tensor(cfg["std"], device=device).view(3, 1, 1)
        self.skip = model.num_prefix_tokens      # class and register tokens come before the patches
        self.dim = model.num_features

    @torch.inference_mode()
    def fingerprints(self, frame: np.ndarray) -> torch.Tensor:
        """Returns (GRID_H * GRID_W, dim) fingerprints, each of length 1."""
        small = cv2.resize(frame, (self.size[1], self.size[0]), interpolation=cv2.INTER_AREA)
        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        x = torch.from_numpy(rgb).to(self.device).permute(2, 0, 1).float().div_(255)
        x = ((x - self.mean) / self.std).unsqueeze(0)
        on_gpu = self.device.type == "cuda"
        with torch.autocast(self.device.type, dtype=torch.float16, enabled=on_gpu):
            tokens = self.model.forward_features(x)
        return F.normalize(tokens[0, self.skip:].float(), dim=-1)


# ---------------------------------------------------------------------------
# Memory: fingerprints of everything he has seen, kept on disk between runs
# ---------------------------------------------------------------------------
RESERVED_FILE_NAMES = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}
PAGE_MARK = "*Written by his eyes. To change it, tell him on the viewer page. Edits made here are overwritten.*"


def clean(text, limit: int) -> str:
    """Tidies something a person typed: one line, no control characters, not too long."""
    text = "".join(" " if ord(ch) < 32 or 127 <= ord(ch) < 160 else ch for ch in str(text or ""))
    return " ".join(text.split())[:limit].strip()


def fold(name: str) -> str:
    """Two names are the same name if they match once case and spacing are ignored."""
    return " ".join(name.split()).casefold()


def when(t: float) -> str:
    return datetime.fromtimestamp(t).strftime("%Y-%m-%d %H:%M")


class Memory:
    def __init__(self, device: torch.device, folder: Path, dim: int):
        self.device = device
        self.dtype = torch.float16 if device.type == "cuda" else torch.float32
        self.folder = folder
        self.dim = dim
        self.lock = threading.Lock()
        self.recent = deque(maxlen=60)       # the newest diary lines, for the viewer
        self.talk = deque(maxlen=TALK_KEPT)  # the newest lines of talk with him, for the viewer
        self.sent = deque(maxlen=SENT_KEPT)  # the newest requests for a reflection that went out, for the viewer
        self.version = 0                     # goes up whenever the list of things changes
        self.failed = 0                      # how many saves in a row did not go through
        self.trouble = ""                    # why the last one did not
        self._blank()
        self.load()

    def _blank(self):
        self.bank = torch.empty((0, self.dim), device=self.device, dtype=self.dtype)
        self.owner = torch.empty((0,), device=self.device, dtype=torch.long)
        self.things: dict[int, dict] = {}
        self.concepts: dict[int, dict] = {}      # what he has been told: one entry per name
        self.proto_ids: list[int] = []
        self.protos = torch.empty((0, self.dim), device=self.device)
        self.next_id = 1
        self.next_concept = 1
        self.written: dict[str, str] = {}        # page file name -> the text last written to it
        self.unwritten: dict[str, list[str]] = {}    # file name -> lines that could not be added to it yet
        self.reflects = False                    # may he send text out for a reflection? only if a person has said so
        self.unswitched: bool | None = None      # the switch as it should be, while its file still says otherwise
        self.dirty = False
        self.saved_at = time.time()

    # -- disk ---------------------------------------------------------------
    def load(self):
        prints, things = self.folder / "fingerprints.npz", self.folder / "things.json"
        if prints.exists() and things.exists():
            data = np.load(prints)
            self.bank = torch.from_numpy(data["bank"]).to(self.device, self.dtype)
            self.owner = torch.from_numpy(data["owner"].astype(np.int64)).to(self.device)
            saved = json.loads(things.read_text(encoding="utf-8"))
            self.things = {int(t["id"]): t for t in saved["things"]}
            self.next_id = int(saved["next_id"])
            self.concepts = {int(c["id"]): c for c in saved.get("concepts", [])}
            self.next_concept = int(saved.get("next_concept", 1))
            self._agree()
            for thing_id in self.things:
                self._refresh_proto(thing_id)
        pages = self.folder / "pages"
        if pages.is_dir():                       # the pages he wrote before, so one whose name goes out of use is removed
            for path in pages.glob("*.md"):
                try:
                    text = path.read_text(encoding="utf-8")
                except (OSError, UnicodeDecodeError):
                    continue
                if PAGE_MARK in text:
                    self.written[path.name] = text
        diary = self.folder / "diary.jsonl"
        if diary.exists():
            for line in diary.read_text(encoding="utf-8").splitlines()[-self.recent.maxlen:]:
                try:
                    self.recent.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
        talk = self.folder / "talk.jsonl"
        if talk.exists():
            for line in talk.read_text(encoding="utf-8").splitlines()[-self.talk.maxlen:]:
                try:
                    self.talk.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
        sent = self.folder / "sent.jsonl"
        if sent.exists():
            for line in sent.read_text(encoding="utf-8", errors="replace").splitlines()[-self.sent.maxlen:]:
                try:
                    line = json.loads(line)
                    datetime.fromtimestamp(line["t"])
                    self.sent.append({"t": line["t"], "name": str(line["name"]), "text": str(line["text"])})
                except (ValueError, KeyError, TypeError, OverflowError, OSError):
                    pass                         # damaged: a time that is none counts for nothing
        try:                                     # no file, or one he cannot read: off
            self.reflects = json.loads((self.folder / "reflect.json").read_text(encoding="utf-8")).get("on") is True
        except (OSError, ValueError, AttributeError):
            self.reflects = False

    def _agree(self):
        """Makes the two files agree. A save cut short can leave fingerprints of a thing that is not on the list:
        those are let go, or he would stumble over them the moment he sees that thing."""
        listed = torch.tensor(sorted(self.things), device=self.device, dtype=torch.long)
        known = torch.isin(self.owner, listed)
        if not bool(known.all()):
            self.bank, self.owner = self.bank[known], self.owner[known]
            self.dirty = True
        kept = torch.bincount(self.owner, minlength=max(self.things, default=0) + 1).tolist()
        for thing_id, thing in self.things.items():
            if thing["prints"] != kept[thing_id]:
                thing["prints"] = kept[thing_id]
                self.dirty = True

    def said(self, who: str, text: str, now: float, by: str = ""):
        """Keeps one line of a talk with him ("guide" spoke, or "him"), in a file of its own.

        Talk is kept apart from what he was told about a name: it is no part of any page, and no thought rests on it.
        """
        line = {"t": now, "who": who, "text": text, **({"by": by} if by else {})}
        self._add_line("talk.jsonl", line)
        with self.lock:
            self.talk.append(line)

    def _add_line(self, file: str, line: dict):
        """Adds one line to the end of a file of his. While another program keeps that file shut, the line waits."""
        self.unwritten.setdefault(file, []).append(json.dumps(line) + "\n")
        try:
            self._write_lines(file)
        except OSError:
            self.dirty = True                    # it goes in with the next save

    def _write_lines(self, file: str):
        if self.unwritten.get(file):
            self.folder.mkdir(parents=True, exist_ok=True)
            with open(self.folder / file, "a", encoding="utf-8") as f:
                f.write("".join(self.unwritten[file]))
            self.unwritten[file].clear()

    def save(self) -> bool:
        """Writes down what he knows. When a file cannot be written (another program has it open, or the disk is full)
        he keeps everything in mind, goes on looking and tries again at the next save. Gives back whether all went through."""
        with self.lock:
            text = json.dumps({"next_id": self.next_id, "things": list(self.things.values()),
                               "next_concept": self.next_concept, "concepts": list(self.concepts.values())}, indent=1)
            pages = self._pages()
        problem = None
        for write in (lambda: self._write_memory(text), lambda: self._write_pages(pages),
                      lambda: self._write_lines("diary.jsonl"), lambda: self._write_lines("talk.jsonl"),
                      self._write_switch):
            try:                                 # each on its own: a page that is open elsewhere must not hold up the rest
                write()
            except OSError as error:
                problem = problem or error
        self.dirty = problem is not None
        self.saved_at = time.time()
        if problem:
            self.failed += 1
            name = Path(str(problem.filename2 or problem.filename or self.folder)).name
            self.trouble = (f"another program seems to have {name} open" if isinstance(problem, PermissionError)
                            else f"{problem.strerror or problem}: {name}")
            if self.failed == 2:                 # the first time may be a virus scanner passing by: gone in a moment
                print(f"He cannot write everything down at the moment: {self.trouble}. He keeps it in mind and tries "
                      f"again every {SAVE_EVERY:.0f} seconds.", flush=True)
        else:
            if self.failed >= 2:
                print("Everything is written down again.", flush=True)
            self.failed, self.trouble = 0, ""
        return problem is None

    def save_at_last(self) -> bool:
        """The save when he closes his eyes. There is no next one, so he keeps trying for a while."""
        until = time.time() + SAVE_LAST
        try:
            while not self.save():
                if time.time() > until:
                    return False
                time.sleep(0.5)
        except KeyboardInterrupt:                # you do not want to wait
            self.trouble = self.trouble or "he was stopped while writing"
            return False
        return True

    def _write_memory(self, text: str):
        """Both files are written in full beside the old ones and then put in their place, the list of things first:
        a thing without fingerprints does no harm, but fingerprints of a thing that is not on the list would."""
        self.folder.mkdir(parents=True, exist_ok=True)
        prints, things = self.folder / "fingerprints.tmp.npz", self.folder / "things.tmp.json"
        np.savez(prints, bank=self.bank.cpu().numpy().astype(np.float16),
                 owner=self.owner.cpu().numpy().astype(np.int32))
        things.write_text(text, encoding="utf-8")
        os.replace(things, self.folder / "things.json")
        os.replace(prints, self.folder / "fingerprints.npz")

    # -- concept pages: one small file per name he has been told -----------------
    def _pages(self) -> dict[str, str]:
        """The text every page should hold right now, by file name."""
        pages, taken = {}, set()
        for concept in sorted(self.concepts.values(), key=lambda c: c["id"]):
            stem = re.sub(r'[<>:"/\\|?*]', " ", concept["name"])
            stem = " ".join(stem.split()).strip(". ")[:60].strip(". ")
            if not stem or stem.split(".")[0].upper() in RESERVED_FILE_NAMES:
                stem = f"thing {concept['id']}"
            if stem.casefold() in taken:
                stem = f"{stem} ({concept['id']})"
            taken.add(stem.casefold())
            people = [entry for entry in concept["told"] if entry.get("source") != "guide"]
            model = [entry for entry in concept["told"] if entry.get("source") == "guide"]
            lines = [f"# {concept['name']}", "", PAGE_MARK, "", "## What he was told", ""]
            lines += [(f"- {when(entry['t'])}, he asked: {entry['q']} {entry['by']} answered: {entry['text']}" if entry.get("q")
                       else f"- {when(entry['t'])}, by {entry['by']}: {entry['text']}") for entry in people] or ["Nothing yet."]
            if model:                                # kept apart: a model's word is not a person's
                lines += ["", "## What the guide model said", ""]
                lines += [f"- {when(entry['t'])}, about thing #{entry['thing']}: {entry['text']}" for entry in model]
            lines += ["", "## What he has seen", ""]
            for thing_id in concept["things"]:
                thing = self.things.get(thing_id)
                if thing:
                    times = thing["times_seen"]
                    seen = (f"- Thing #{thing_id}: first seen {when(thing['first_seen'])}, "
                            f"seen {times} time{'' if times == 1 else 's'}, {thing['prints']} fingerprints kept.")
                    described = (thing.get("guess") or {}).get("line")
                    if described:
                        seen += f' The guide model describes it as "{described}".'
                    lines += [seen, "", f"  ![thing {thing_id}](../thumbs/{thing_id}.jpg)", ""]
            waiting = [q for q in concept.get("questions", []) if q["state"] == "open"]
            if waiting:
                lines += ["## What he wants to know", ""] + [f"- {q['q']}" for q in waiting] + [""]
            lines += ["## What he thinks", ""]
            thought = concept.get("thought")
            if thought:                              # an older thought stays, marked as older, until a new one replaces it
                older = "" if thought.get("about") == self.basis(concept) else ", before the last thing he was told"
                lines += [thought["text"], "", f"*Written {when(thought['t'])}{older}.*", ""]
            else:
                lines += ["Nothing yet. He writes a thought once a person has told him something about this.", ""]
            line = concept.get("reflection") or {}
            if line.get("text"):
                page = self.reflection_page(concept)
                older = "" if page and page[1] == line.get("about") else ", before the last change in what he knows"
                lines += ["## What he reflects", "", line["text"], "",
                          f"*Written online by {line['by']}, {when(line['t'])}{older}. It can be wrong.*", ""]
            read = concept.get("read") or {}
            if read.get("text") and read.get("for") == fold(concept["name"]):   # about the word, not about this very thing
                lines += ["## What he read about the word", "", read["text"], "",
                          f"*{WIKI_NAMES.get(read['wiki'], 'His library')}, page \"{read['title']}\".*", ""]
                for word in read.get("met", []):
                    lines += [f"A word he met there, \"{word['name']}\": {word['text']}", "",
                              f"*{WIKI_NAMES.get(word['wiki'], 'His library')}, page \"{word['title']}\".*", ""]
            pages[f"{stem}.md"] = "\n".join(lines)
        return pages

    def _write_pages(self, pages: dict[str, str]):
        folder = self.folder / "pages"
        problem, still_there = None, set()
        # First remove pages he wrote whose name is no longer used. Doing this before writing matters on
        # Windows, where "A b.md" and "a b.md" are one file.
        for name in set(self.written) - set(pages):
            try:
                (folder / name).unlink(missing_ok=True)
                del self.written[name]
            except OSError as error:             # open in another program: it goes at the next save
                problem = problem or error
                still_there.add(name.casefold())
        if pages:
            folder.mkdir(parents=True, exist_ok=True)
        for name, text in pages.items():
            path = folder / name
            if (self.written.get(name) != text and name.casefold() not in still_there
                    and path.resolve().parent == folder.resolve()):
                try:
                    path.write_text(text, encoding="utf-8")
                    self.written[name] = text
                except OSError as error:
                    problem = problem or error
        if problem:
            raise problem

    def save_if_due(self):
        if self.dirty and time.time() - self.saved_at > SAVE_EVERY:
            self.save()

    def note(self, event: str, **details):
        """Adds one line to his diary."""
        line = {"t": time.time(), "event": event, **details}
        self._add_line("diary.jsonl", line)
        with self.lock:
            self.recent.append(line)
            self.version += 1

    def forget(self):
        """Sets everything he knows aside in a dated folder and starts again from nothing."""
        if self.folder.exists():
            keep = self.folder / "forgotten" / datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            keep.mkdir(parents=True, exist_ok=True)
            for name in ("fingerprints.npz", "things.json", "diary.jsonl", "talk.jsonl", "network.npz", "network.damaged.npz", "thumbs",
                         "pages", "sent.jsonl", "reflect.json"):
                if (self.folder / name).exists():
                    shutil.move(str(self.folder / name), str(keep / name))
        with self.lock:
            self._blank()
            self.recent.clear()
            self.talk.clear()
            self.sent.clear()
            self.version += 1

    # -- recognising ----------------------------------------------------------
    def match(self, prints: torch.Tensor):
        """For each patch: how familiar it is (0 to 1) and which known thing it most resembles."""
        count = prints.shape[0]
        if self.bank.shape[0] == 0:
            return (torch.zeros(count, device=self.device),
                    torch.full((count,), -1, device=self.device, dtype=torch.long))
        familiar, nearest = (prints.to(self.dtype) @ self.bank.T).max(dim=1)
        return familiar.float(), self.owner[nearest]

    def _refresh_proto(self, thing_id: int):
        rows = self.bank[self.owner == thing_id]
        if rows.shape[0] == 0:
            return
        proto = F.normalize(rows.float().mean(0), dim=0)
        if thing_id in self.proto_ids:
            self.protos[self.proto_ids.index(thing_id)] = proto
        else:
            self.proto_ids.append(thing_id)
            self.protos = torch.cat([self.protos, proto[None]])

    def learn(self, prints: torch.Tensor, now: float):
        """Keeps the fingerprints of a region he has looked at.

        Returns (thing id, is it a new thing), or (None, False) when his memory is full.
        """
        if self.bank.shape[0] >= MAX_PRINTS:
            return None, False
        proto = F.normalize(prints.mean(0), dim=0)
        thing_id, is_new = None, True
        if self.proto_ids:
            alike = self.protos @ proto
            best = int(alike.argmax())
            if float(alike[best]) >= SAME_THING_ABOVE:      # another view of something he knows
                thing_id, is_new = self.proto_ids[best], False
                if self.things[thing_id]["prints"] >= MAX_PRINTS_PER_THING:
                    thing_id, is_new = None, True           # that thing is full: keep this view on its own
        with self.lock:
            if thing_id is None:
                thing_id = self.next_id
                self.next_id += 1
                self.things[thing_id] = {"id": thing_id, "first_seen": now, "last_seen": now,
                                         "times_seen": 1, "prints": 0}
            thing = self.things[thing_id]
            room = min(MAX_PRINTS_PER_THING - thing["prints"], MAX_PRINTS - self.bank.shape[0])
            if prints.shape[0] > room:
                prints = prints[torch.randperm(prints.shape[0], device=self.device)[:room]]
            self.bank = torch.cat([self.bank, prints.to(self.dtype)])
            self.owner = torch.cat([self.owner, torch.full((prints.shape[0],), thing_id,
                                                           device=self.device, dtype=torch.long)])
            thing["prints"] += int(prints.shape[0])
            self._refresh_proto(thing_id)
            self.version += 1
            self.dirty = True
        return thing_id, is_new

    def tell(self, thing_id: int, name: str, note: str, by: str, now: float, source: str = "person",
             home: bool | None = None) -> bool:
        """A guide says what a thing is, and perhaps more about it.

        Things given the same name become one concept with one page, which is how a guide
        joins up the parts he sees separately (a face and a body, two sides of a mug).
        What the guide model says is marked as such, and it never renames a thing that has a name.
        `home`: the person has set or taken off the mark that keeps what is said about it on this laptop.
        """
        name, note, by = clean(name, 60), clean(note, 500), clean(by, 40) or "someone"
        thing = self.things.get(thing_id)
        if thing is None or not (name or note):
            return False
        mark = {} if source == "person" else {"source": source}
        renamed = confirmed = joined = False
        with self.lock:
            concept = self.concepts.get(thing.get("concept"))
            if concept is None and not name:
                return False                                  # more about it needs a name first
            if concept is not None and source != "person":
                return False                                  # a name he already has is not the guide model's to change
            touched = [concept] if concept else []
            if name and (concept is None or fold(name) != fold(concept["name"])):
                target = next((c for c in self.concepts.values() if fold(c["name"]) == fold(name)), None)
                if concept is not None and target is None and concept["things"] == [thing_id]:
                    # the only thing under this name gets a better name
                    concept["told"].append({"t": now, "by": by, "thing": thing_id, "naming": True, **mark,
                                            "text": f'This is "{name}", not "{concept["name"]}".'})
                    concept["name"] = name
                    concept.pop("thought", None)              # his thought used the old name
                    concept.pop("reflection", None)
                    if concept.get("questions"):              # a question still waiting was about the old name
                        concept["questions"] = [q for q in concept["questions"] if q["state"] != "open"]
                else:
                    joined = target is not None
                    if target is None:
                        target = {"id": self.next_concept, "name": name, "told": [], "things": []}
                        if concept is not None and concept.get("home"):
                            target["home"] = True             # part of something that stays on this laptop: so does this
                        self.concepts[target["id"]] = target
                        self.next_concept += 1
                    said = f'This is "{name}".'
                    if concept is not None:                   # this part belongs under another name
                        said = f'This is "{name}", not "{concept["name"]}".'
                        concept["things"].remove(thing_id)
                        # the old page no longer says this part goes by its name
                        concept["told"] = [entry for entry in concept["told"]
                                           if not (entry.get("naming") and entry.get("thing") == thing_id)]
                        if not concept["things"]:             # nothing left under the old name
                            target["told"] += concept["told"]
                            target.pop("thought", None)       # two names became one: he thinks about it afresh
                            target.pop("reflection", None)
                            if concept.get("home"):           # what was told under the old name was to stay here
                                target["home"] = True
                            del self.concepts[concept["id"]]
                    target["things"].append(thing_id)
                    target["told"].append({"t": now, "by": by, "thing": thing_id, "naming": True, **mark, "text": said})
                    thing["concept"] = target["id"]
                    concept = target
                renamed = True
            elif name:                                        # the name he already has for it
                said = [entry for entry in concept["told"] if entry.get("naming") and entry.get("thing") == thing_id]
                if said and all(entry.get("source") == "guide" for entry in said):
                    # so far only the guide model had said so: now a person agrees
                    concept["told"].append({"t": now, "by": by, "thing": thing_id, "naming": True,
                                            "text": f'Yes, this is "{concept["name"]}".'})
                    confirmed = True
            marked = bool(home) or (home is False and not joined)     # taking it off counts for this name, not for one it joins
            if marked:
                self._mark_home(concept, home)
            if not (renamed or note or confirmed or marked):
                return True                                   # he already knew exactly this
            if note:
                concept["told"].append({"t": now, "by": by, "thing": thing_id, **mark, "text": note})
            concept["told"].sort(key=lambda entry: entry["t"])
            for each in touched + [concept]:                  # is the guide model the only one who has named it?
                if self.concepts.get(each["id"]) is each:
                    each["guide_only"] = bool(each["told"]) and not any(
                        entry.get("naming") and entry.get("source") != "guide" for entry in each["told"])
            told_name = concept["name"]
            self.dirty = True
        if renamed or note or confirmed:
            self.note("told", thing=thing_id, name=told_name, by=by, renamed=renamed, more=bool(note),
                      **({"confirmed": True} if confirmed else {}), **mark)
        if source == "person":               # a person's word is written down at once; the rest waits for the next save
            self.save()
        return True

    def guided(self, thing_id: int, name: str, guess: str, line: str, sure: float, now: float):
        """Takes in the guide model's answer about a thing he asked about.

        `name` is an answer it is sure of, and becomes the thing's name unless a person has named
        it meanwhile. Otherwise `guess` is kept as a guess, and the thing waits for a person.
        """
        name, guess, line = clean(name, 60), clean(guess, 60), clean(line, 200)
        thing = self.things.get(thing_id)
        if thing is None:
            return
        with self.lock:
            thing["asked"] = now
            thing["asks"] = thing.get("asks", 0) + 1
            if name or guess or line:
                thing["guess"] = {"name": name or guess, "line": line, "sure": round(float(sure), 2)}
            named = thing.get("concept") in self.concepts
            first = thing["asks"] == 1
            self.version += 1
            self.dirty = True
        if named:
            return
        if name:
            self.tell(thing_id, name, "", GUIDE_NAME, now, source="guide")
        elif first:
            self.note("guide_unsure", thing=thing_id, guess=guess)

    # -- his questions --------------------------------------------------------
    def signature(self, concept: dict) -> str:
        """Changes when what people have told him about a name changes. A question written before that is dropped."""
        people = sum(1 for entry in concept["told"] if entry.get("source") != "guide")
        return f"{fold(concept['name'])}|{people}"

    def ask(self, concept_id: int, question: str, signature: str | None, now: float, noticed: bool = False) -> bool:
        """He asks his guide a question about a name. Only one question per name waits at a time.
        `noticed`: it is about something that surprised him, and does not count towards the questions he has for each name."""
        question = clean(question, 160)
        with self.lock:
            concept = self.concepts.get(concept_id)
            if concept is None or not question or concept.get("guide_only"):
                return False
            if signature is not None and signature != self.signature(concept):
                return False                      # what he knows about it changed while the question was being written
            questions = concept.setdefault("questions", [])
            if any(q["state"] == "open" for q in questions):
                return False
            questions.append({"t": now, "q": question, "state": "open", **({"noticed": True} if noticed else {})})
            name = concept["name"]
            self.dirty = True
        self.note("asked", name=name, question=question)
        return True

    def answer(self, concept_id: int, text: str, by: str, now: float, home: bool | None = None) -> bool:
        """A guide answers the question that is waiting about a name, or sets it aside by saying nothing."""
        text, by = clean(text, 500), clean(by, 40) or "someone"
        with self.lock:
            concept = self.concepts.get(concept_id)
            waiting = next((q for q in concept.get("questions", []) if q["state"] == "open"), None) if concept else None
            if waiting is None:
                return False
            if home is not None:
                self._mark_home(concept, home)
            waiting["state"] = "answered" if text else "skipped"
            if text:
                concept["told"].append({"t": now, "by": by, "q": waiting["q"], "text": text})
                concept["told"].sort(key=lambda entry: entry["t"])
            name, question = concept["name"], waiting["q"]
            self.dirty = True
        if text:
            self.note("answered", name=name, question=question, by=by)
        else:
            self.note("skipped_question", name=name, question=question)
        self.save()
        return True

    # -- his thoughts ---------------------------------------------------------
    @staticmethod
    def known(concept: dict) -> list[tuple[str, str]]:
        """What a thought about a name may rest on: the last things people told him, as (his question or "", their words)."""
        people = [entry for entry in concept["told"] if entry.get("source") != "guide" and not entry.get("naming")]
        return [(entry.get("q", ""), entry["text"]) for entry in people[-MIND_THOUGHT_ENTRIES:]]

    def basis(self, concept: dict) -> str:
        """A fingerprint of a name and of what people told him about it. A thought belongs to the basis it was written from."""
        return hashlib.sha256(json.dumps([concept["name"], self.known(concept)]).encode("ascii")).hexdigest()[:16]

    def think(self, concept_id: int, text: str, basis: str, now: float) -> bool:
        """Keeps a thought his inner voice wrote about a name, unless what he was told changed while it was being written."""
        text = clean(text, 500)
        with self.lock:
            concept = self.concepts.get(concept_id)
            if concept is None or not text or concept.get("guide_only") or not self.known(concept):
                return False
            if basis != self.basis(concept):
                return False
            concept["thought"] = {"t": now, "text": text, "about": basis}
            name = concept["name"]
            self.dirty = True
        self.note("thought", name=name, text=text)
        return True

    # -- his library ----------------------------------------------------------
    def read(self, concept_id: int, name: str, page: dict | None, why: str, now: float) -> bool:
        """Keeps what he read in his library under a name, or that there was nothing for him to read.

        It is kept apart from what he was told about the name: it is about the word, and no thought rests on it.
        """
        with self.lock:
            concept = self.concepts.get(concept_id)
            if concept is None or fold(concept["name"]) != fold(name):
                return False                      # the name changed while he was reading
            if page:
                concept["read"] = {"for": fold(name), "t": now, "title": page["title"], "wiki": page["wiki"],
                                   "text": page["text"], "links": page["links"][:LIBRARY_LINKS], "tried": 0, "met": []}
            else:
                concept["read"] = {"for": fold(name), "t": now, "none": why}
            shown = concept["name"]
            self.dirty = True
        if page:
            self.note("read", name=shown, title=page["title"])
        return True

    def met(self, concept_id: int, name: str, word: str, page: dict | None, now: float) -> bool:
        """Keeps what he read about a word he met on the page of a name. With no page, only that he has tried the word."""
        with self.lock:
            concept = self.concepts.get(concept_id)
            read = concept.get("read") if concept else None
            if not read or read.get("for") != fold(name) or "text" not in read:
                return False
            read["tried"] = read.get("tried", 0) + 1
            self.dirty = True
            have = {fold(read["title"])} | {fold(other["title"]) for other in read.get("met", [])}
            if not page or fold(page["title"]) in have:
                return False                      # nothing there, or a page he has already read
            read.setdefault("met", []).append({"name": word, "t": now, "title": page["title"], "wiki": page["wiki"],
                                               "text": page["text"]})
            shown = concept["name"]
        self.note("read", name=word, title=page["title"], **{"from": shown})
        return True

    def unread(self, concept_id: int, now: float) -> str:
        """A person says the page he read is not about this. He lets it go, with the words he met there, and does not
        look the name up again. Gives back the name, or "" if there was no such page."""
        with self.lock:
            concept = self.concepts.get(concept_id)
            read = concept.get("read") if concept else None
            if not read or "text" not in read or read.get("for") != fold(concept["name"]):
                return ""
            title, shown = read["title"], concept["name"]
            concept["read"] = {"for": read["for"], "t": now, "none": "wrong"}
            concept.pop("reflection", None)       # it rested on that page
            self.dirty = True
        self.note("unread", name=shown, title=title)
        self.save()                               # a person's word is written down at once
        return shown

    # -- his reflections (reflect.py asks for them) -----------------------------
    def reflection_page(self, concept: dict) -> tuple[str, str] | None:
        """The notes a reflection on a name rests on, exactly as they would go out, and a fingerprint of them. None when there
        is nothing to reflect on: a person has to have named it and told him something, and he must have read its page.
        This wording was measured as well: change it only with a new measurement. Called with the memory locked."""
        read, known = concept.get("read") or {}, self.known(concept)[-reflect.TOLD:]
        if concept.get("guide_only") or not known or not read.get("text") or read.get("for") != fold(concept["name"]):
            return None
        notes = (f'{Mind._told(concept["name"], known)}\n\n'
                 f'What I read in my library when I looked up "{Mind._quote(concept["name"])}" '
                 f'(the page is called "{Mind._quote(read["title"])}"):\n- "{Mind._quote(read["text"], 400)}"')
        return notes, hashlib.sha256(notes.encode("utf-8")).hexdigest()[:16]

    def _unreflected(self, unusable: dict[int, str]):
        """The names he may send and has no reflection for as they stand now. Called with the memory locked."""
        for concept in self.concepts.values():
            page = None if concept.get("home") else self.reflection_page(concept)
            if page and page[1] not in ((concept.get("reflection") or {}).get("about"), unusable.get(concept["id"])):
                yield concept, page

    @staticmethod
    def _told_at(concept: dict) -> float:
        """When a person last said something about a name, naming it included."""
        return max((entry["t"] for entry in concept["told"] if entry.get("source") != "guide"), default=0.0)

    def waiting_to_reflect(self, unusable: dict[int, str]) -> int:
        with self.lock:
            return sum(1 for _ in self._unreflected(unusable))

    def to_reflect(self, now: float, unusable: dict[int, str]) -> tuple[int, str, str, str] | None:
        """The next name to reflect on, as (its number, the fingerprint of the notes, the name, the notes). The one he was
        told about last goes first, once nothing has been said or read about it for a while."""
        best = None
        with self.lock:
            for concept, (notes, basis) in self._unreflected(unusable):
                last = self._told_at(concept)
                if 0 <= now - max(last, concept["read"]["t"]) < reflect.SETTLE:
                    continue
                if best is None or last > best[0]:
                    best = (last, (concept["id"], basis, Mind._quote(concept["name"]), notes))
        return best and best[1]

    def reflect(self, concept_id: int, text: str, basis: str, now: float) -> bool:
        """Keeps a reflection, unless what it was written from has changed, or the person has changed their mind."""
        text = clean(text, 500)
        with self.lock:
            concept = self.concepts.get(concept_id)
            page = self.reflection_page(concept) if concept and self.reflects and not concept.get("home") else None
            if not text or page is None or page[1] != basis:
                return False
            concept["reflection"] = {"t": now, "text": text, "about": basis, "by": reflect.WRITER}
            name = concept["name"]
            self.dirty = True
        self.note("reflected", name=name, text=text)
        return True

    def unreflect(self, concept_id: int, now: float) -> bool:
        """A person removes a reflection. He asks for no other one until what he knows about the name changes."""
        with self.lock:
            concept = self.concepts.get(concept_id)
            line = concept.get("reflection") if concept else None
            if not line or not line.get("text"):
                return False
            concept["reflection"] = {"t": now, "none": "removed", "about": line["about"]}
            name = concept["name"]
            self.dirty = True
        self.note("unreflected", name=name)
        self.save()                               # a person's word is written down at once
        return True

    def _mark_home(self, concept: dict, home: bool):
        """Marks a name to stay on this laptop, or takes the mark off. Called with the memory locked."""
        if home:
            concept["home"] = True
        else:
            concept.pop("home", None)
        self.version += 1
        self.dirty = True

    def keep_home(self, concept_id: int, home: bool) -> bool:
        with self.lock:
            concept = self.concepts.get(concept_id)
            if concept is None:
                return False
            self._mark_home(concept, home)
        self.save()
        return True

    def switch_reflections(self, on: bool, now: float) -> bool:
        """A person switches his reflections on or off. Off counts at once, even while the file cannot be written. On counts
        only once it is written down."""
        self.reflects, self.unswitched = False, on
        try:
            self._write_switch()
        except OSError:
            if on:
                self.unswitched = None
                return False
            self.dirty = True                     # it goes in with the next save
        self.reflects = on
        self.note("reflections", on=on)
        return True

    def _write_switch(self):
        if self.unswitched is not None:
            self.folder.mkdir(parents=True, exist_ok=True)
            fresh = self.folder / "reflect.tmp.json"
            fresh.write_text(json.dumps({"on": self.unswitched}), encoding="utf-8")
            os.replace(fresh, self.folder / "reflect.json")
            self.unswitched = None

    def sent_today(self, now: float) -> tuple[int, float]:
        """How many requests went out today, and when the last one of all went."""
        with self.lock:
            times = [line["t"] for line in self.sent]
        day = datetime.fromtimestamp(now).date()
        return sum(1 for t in times if datetime.fromtimestamp(t).date() == day), max(times, default=0.0)

    def sending(self, name: str, text: str, now: float) -> bool:
        """Puts a request on the list of what went out, before it goes. False if that is not on the disk: then it must not go."""
        line = {"t": now, "name": name, "text": text}
        try:
            self.folder.mkdir(parents=True, exist_ok=True)
            with open(self.folder / "sent.jsonl", "ab+") as f:
                f.seek(0, os.SEEK_END)
                cut = f.tell() > 0 and (f.seek(-1, os.SEEK_END), f.read(1))[1] != b"\n"      # a line that was cut off
                f.write((b"\n" if cut else b"") + json.dumps(line).encode("ascii") + b"\n")
                f.flush()
                os.fsync(f.fileno())
        except OSError:
            return False
        with self.lock:
            self.sent.append(line)
        return True

    def reflection_names(self, unusable: dict[int, str]) -> tuple[list[dict], list[dict]]:
        """For the viewer page: every name that has something to send, the one that goes first on top, and what went out before."""
        with self.lock:
            names = []
            for concept in sorted(self.concepts.values(), key=self._told_at, reverse=True):
                page, line = self.reflection_page(concept), concept.get("reflection") or {}
                if page:
                    state = ("home" if concept.get("home") else ("removed" if line.get("none") else "written") if line.get("about") == page[1]
                             else "unusable" if unusable.get(concept["id"]) == page[1] else "waits")
                    names.append({"id": concept["id"], "name": Mind._quote(concept["name"]), "notes": page[0], "state": state})
            return names, list(self.sent)[::-1]

    def save_thumb(self, thing_id: int, frame: np.ndarray, mask: np.ndarray):
        """Keeps a small picture of the thing, so you can see what each number refers to."""
        rows, cols = np.nonzero(mask)
        sx, sy = frame.shape[1] / GRID_W, frame.shape[0] / GRID_H
        x0, x1 = int(cols.min() * sx), int((cols.max() + 1) * sx)
        y0, y1 = int(rows.min() * sy), int((rows.max() + 1) * sy)
        pad_x, pad_y = int((x1 - x0) * 0.06), int((y1 - y0) * 0.06)
        crop = frame[max(0, y0 - pad_y):y1 + pad_y, max(0, x0 - pad_x):x1 + pad_x]
        scale = 220 / max(crop.shape[:2])
        if scale < 1:
            crop = cv2.resize(crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
        thumbs = self.folder / "thumbs"
        thumbs.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(thumbs / f"{thing_id}.jpg"), crop, [cv2.IMWRITE_JPEG_QUALITY, 85])

    def snapshot(self) -> str:
        """Everything the viewer page lists, as JSON text."""
        with self.lock:
            return json.dumps({"version": self.version,
                               "things": sorted(self.things.values(), key=lambda t: -t["last_seen"]),
                               "concepts": list(self.concepts.values()),
                               # the names whose thought was written before the last thing he was told
                               "stale": [concept["id"] for concept in self.concepts.values() if concept.get("thought")
                                         and concept["thought"].get("about") != self.basis(concept)],
                               # and those whose reflection was written before the last change in what he knows about them
                               "stale_reflections": [concept["id"] for concept in self.concepts.values()
                                                     if (concept.get("reflection") or {}).get("text")
                                                     and (self.reflection_page(concept) or ("", ""))[1] != concept["reflection"]["about"]],
                               "diary": list(self.recent)[::-1]})

    def name_of(self, thing: dict) -> str | None:
        concept = self.concepts.get(thing.get("concept"))
        return concept["name"] if concept else None


# ---------------------------------------------------------------------------
# Looking: decide what is new, what is known, and what to keep
# ---------------------------------------------------------------------------
@dataclass(eq=False)
class Looking:
    """Something new that he is in the middle of looking at."""
    proto: torch.Tensor
    age: float
    seen: float


def outline(mask: np.ndarray):
    """Turns a patch-grid mask into smooth outlines and a spot for its tag (all in 0 to 1 coordinates)."""
    width, height = GRID_W * OUTLINE_SCALE, GRID_H * OUTLINE_SCALE
    up = cv2.resize(mask.astype(np.float32), (width, height), interpolation=cv2.INTER_LINEAR)
    up = (cv2.GaussianBlur(up, (0, 0), OUTLINE_SCALE * 0.35) > 0.5).astype(np.uint8)
    contours, _ = cv2.findContours(up, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    polys = []
    for contour in contours:
        if cv2.contourArea(contour) < OUTLINE_SCALE * OUTLINE_SCALE * 1.5:     # skip specks and pinholes
            continue
        contour = cv2.approxPolyDP(contour, 1.2, True)
        if len(contour) >= 3:
            polys.append([[round(x / width, 4), round(y / height, 4)] for x, y in contour[:, 0, :].tolist()])
    if not polys:                                   # too small to survive smoothing: use its box
        rows, cols = np.nonzero(mask)
        x0, x1 = cols.min() / GRID_W, (cols.max() + 1) / GRID_W
        y0, y1 = rows.min() / GRID_H, (rows.max() + 1) / GRID_H
        return [[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]], [(x0 + x1) / 2, (y0 + y1) / 2]
    padded = cv2.copyMakeBorder(up, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
    _, _, _, deepest = cv2.minMaxLoc(cv2.distanceTransform(padded, cv2.DIST_L2, 3))
    return polys, [round((deepest[0] - 1) / width, 4), round((deepest[1] - 1) / height, 4)]


class Looker:
    def __init__(self, eye: Eye, memory: Memory):
        self.eye, self.memory = eye, memory
        self.guide: Guide | None = None      # the guide model, if there is one
        self.mind: Mind | None = None        # his inner voice, which asks about the things that have a name
        self.noticer: Noticer | None = None  # what he has come to expect
        self.epoch = 0                       # goes up when he forgets everything, so late answers are dropped
        self.reset()

    def reset(self):
        self.looking: list[Looking] = []
        self.streak: dict[int, int] = {}
        self.waiting: dict[int, float] = {}  # things he has put to the guide model, and when
        self.epoch += 1
        self.full_noted = False
        self.known_owner: np.ndarray | None = None    # which known thing each patch shows, in the last look
        self.new_patches: np.ndarray | None = None
        self.last = 0.0
        self.took_ms = 0.0
        self.rate = 0.0

    def _group(self, new: np.ndarray, prints: torch.Tensor) -> list[np.ndarray]:
        """Cuts the new patches into regions: patches that look alike and touch belong together."""
        where = np.flatnonzero(new)
        if where.size < MIN_PATCHES:
            return []
        P = prints[torch.from_numpy(where).to(prints.device)]
        alike = (P @ P.T) >= GROUP_ABOVE
        # Pick the patch with the most look-alikes, set it and its look-alikes aside, repeat.
        free = torch.ones(P.shape[0], dtype=torch.bool, device=P.device)
        centres = []
        while len(centres) < MAX_GROUPS and bool(free.any()):
            crowd = (alike & free).sum(1).masked_fill(~free, -1)
            members = alike[int(crowd.argmax())] & free
            centres.append(F.normalize(P[members].mean(0), dim=0))
            free &= ~members
        C = torch.stack(centres)
        for _ in range(2):                                   # settle every patch on its closest centre
            sums = torch.zeros_like(C).index_add_(0, (P @ C.T).argmax(1), P)
            C = F.normalize(torch.where(sums.abs().sum(1, keepdim=True) > 0, sums, C), dim=1)
        group = np.full(GRID_H * GRID_W, -1, np.int32)
        group[where] = (P @ C.T).argmax(1).cpu().numpy()
        group = group.reshape(GRID_H, GRID_W)

        region_of = np.full((GRID_H, GRID_W), -1, np.int32)   # which region each patch ended up in
        total = 0
        for k in range(C.shape[0]):
            count, labels, stats, _ = cv2.connectedComponentsWithStats((group == k).astype(np.uint8), connectivity=8)
            for i in range(1, count):
                if stats[i, cv2.CC_STAT_AREA] >= MIN_PATCHES:
                    region_of[labels == i] = total
                    total += 1
        # Leftover scraps that still touch each other form regions of their own.
        rest = (new & (region_of < 0)).astype(np.uint8)
        if rest.sum() >= MIN_PATCHES:
            count, labels, stats, _ = cv2.connectedComponentsWithStats(rest, connectivity=8)
            for i in range(1, count):
                if stats[i, cv2.CC_STAT_AREA] >= MIN_PATCHES:
                    region_of[labels == i] = total
                    total += 1
        # Single stray patches join the region they touch most.
        for _ in range(2):
            for r, c in zip(*np.nonzero(new & (region_of < 0))):
                around = region_of[max(r - 1, 0):r + 2, max(c - 1, 0):c + 2].ravel()
                around = around[around >= 0]
                if around.size:
                    region_of[r, c] = np.bincount(around).argmax()
        return [region_of == i for i in range(total)]

    def step(self, frame: np.ndarray, now: float) -> dict:
        started = time.perf_counter()
        gap = min(now - self.last, 0.25) if self.last else 0.0
        if self.last and now > self.last:
            self.rate = 0.9 * self.rate + 0.1 / (now - self.last) if self.rate else 1 / (now - self.last)
        self.last = now
        memory = self.memory
        if self.waiting:                     # an answer that never came is not waited for forever
            self.waiting = {thing_id: asked for thing_id, asked in self.waiting.items() if now - asked < 30}

        prints = self.eye.fingerprints(frame)
        familiar, owner = memory.match(prints)
        new = (familiar < NEW_BELOW).view(GRID_H, GRID_W).cpu().numpy()
        owner_grid = owner.view(GRID_H, GRID_W).cpu().numpy()
        regions = self._group(new, prints)

        # -- new things: he looks at each for a moment, then it becomes known ----
        region_prints = [prints[torch.from_numpy(np.flatnonzero(mask)).to(prints.device)] for mask in regions]
        protos = [F.normalize(p.mean(0), dim=0) for p in region_prints]
        holder: dict[int, Looking] = {}      # region number -> what he was already looking at
        if self.looking and regions:
            alike = (torch.stack([item.proto for item in self.looking]) @ torch.stack(protos).T).cpu().numpy()
            taken: set[int] = set()
            for flat in np.argsort(-alike, axis=None):
                i, j = divmod(int(flat), len(regions))
                if alike[i, j] < TRACK_ABOVE:
                    break
                if i not in taken and j not in holder:
                    taken.add(i)
                    holder[j] = self.looking[i]
        for j, proto in enumerate(protos):
            item = holder.get(j)
            if item is None:
                item = holder[j] = Looking(proto, 0.0, now)
                self.looking.append(item)
            else:
                item.age += gap
                item.seen = now
                item.proto = F.normalize(0.7 * item.proto + 0.3 * proto, dim=0)
        self.looking = [item for item in self.looking if now - item.seen < 0.5]

        shown_new = []
        for j, mask in enumerate(regions):
            item = holder[j]
            if item.age >= LOOK_SECONDS:
                thing_id, is_new = memory.learn(region_prints[j], now)
                if thing_id is None and not self.full_noted:
                    self.full_noted = True
                    memory.note("memory_full")
                if is_new:
                    memory.save_thumb(thing_id, frame, mask)
                    memory.note("first_saw", thing=thing_id)
                self.looking.remove(item)
            polys, at = outline(mask)
            shown_new.append({"polys": polys, "at": at, "progress": round(min(item.age / LOOK_SECONDS, 1.0), 2)})

        # -- known things in view -------------------------------------------------
        # Things that share a name are drawn as one: the guide has said they belong together.
        in_view, groups = [], {}
        known_owner = np.where(new, -1, owner_grid)
        self.known_owner, self.new_patches = known_owner, new
        ids, counts = np.unique(known_owner, return_counts=True)
        for thing_id, total in zip(ids.tolist(), counts.tolist()):
            if thing_id < 0 or total < MIN_PATCHES:
                continue
            count, labels, stats, _ = cv2.connectedComponentsWithStats(
                (known_owner == thing_id).astype(np.uint8), connectivity=8)
            blobs = [i for i in range(1, count) if stats[i, cv2.CC_STAT_AREA] >= MIN_PATCHES]
            if not blobs:
                continue
            thing = memory.things.get(thing_id)
            if thing is None:
                continue
            concept = memory.concepts.get(thing.get("concept"))
            name = concept["name"] if concept else None
            group = groups.setdefault(fold(name) if name else thing_id,
                                      {"id": thing_id, "name": name, "things": [], "mask": np.zeros_like(new),
                                       "guide": bool(concept and concept.get("guide_only")),   # only the guide model's word so far
                                       "lasting": bool(thing.get("lasting"))})
            group["things"].append(thing_id)
            group["mask"] |= np.isin(labels, blobs)
            in_view.append(thing_id)
            streak = self.streak.get(thing_id, 0) + 1
            self.streak[thing_id] = streak
            if streak == STEADY_LOOKS and now - thing["last_seen"] > AWAY_SECONDS:
                away = now - thing["last_seen"]
                with memory.lock:
                    thing["times_seen"] += 1
                memory.note("saw_again", thing=thing_id, away=round(away))
            if streak >= STEADY_LOOKS:
                thing["last_seen"] = now
                thing["seconds"] = round(thing.get("seconds", 0.0) + gap, 2)
                memory.dirty = True
                if not thing.get("lasting") and (thing["seconds"] >= ASK_AFTER_SECONDS or thing["times_seen"] >= 2):
                    with memory.lock:                # it stayed, or came back: worth asking about
                        thing["lasting"] = True
                        memory.version += 1
                if name is None and thing.get("lasting"):
                    self._ask(thing, frame, stats, blobs, now)
        for thing_id in list(self.streak):
            if thing_id not in in_view:
                del self.streak[thing_id]
        if self.mind:                        # he may think about what he was told, or ask about a named thing steadily in view
            self.mind.wonder(memory, [i for i in in_view if self.streak[i] >= STEADY_LOOKS], now, self.epoch)
        if self.noticer:                     # once a minute his network learns what was there, and may be surprised
            self.noticer.look(memory, [i for i in in_view if self.streak[i] >= STEADY_LOOKS], known_owner, new, now, self.mind)
        shown_known = []
        for group in groups.values():
            polys, at = outline(group.pop("mask"))
            shown_known.append({**group, "polys": polys, "at": at})

        took = (time.perf_counter() - started) * 1000
        self.took_ms = 0.9 * self.took_ms + 0.1 * took if self.took_ms else took
        return {"state": "seeing", "new": shown_new, "known": shown_known, "in_view": in_view,
                "version": memory.version, "rate": round(self.rate, 1), "ms": round(self.took_ms, 1),
                "things": len(memory.things), "prints": int(memory.bank.shape[0]),
                "guide": self.guide.state if self.guide else "none",
                "mind": self.mind.state if self.mind else "off"}

    def _ask(self, thing: dict, frame: np.ndarray, stats: np.ndarray, blobs: list[int], now: float):
        """Puts a lasting, nameless thing to the guide model, if there is one and it is free."""
        guide, thing_id = self.guide, thing["id"]
        if guide is None or guide.state != "ready" or thing_id in self.waiting:
            return
        if thing.get("asks", 0) >= GUIDE_TRIES or now - thing.get("asked", 0) < GUIDE_RETRY_SECONDS:
            return
        biggest = max(blobs, key=lambda i: stats[i, cv2.CC_STAT_AREA])
        if stats[biggest, cv2.CC_STAT_AREA] < ASK_MIN_PATCHES:
            return
        left, top = int(stats[biggest, cv2.CC_STAT_LEFT]), int(stats[biggest, cv2.CC_STAT_TOP])
        right, bottom = left + int(stats[biggest, cv2.CC_STAT_WIDTH]), top + int(stats[biggest, cv2.CC_STAT_HEIGHT])
        box = (left / GRID_W, top / GRID_H, right / GRID_W, bottom / GRID_H)
        if guide.ask(thing_id, frame, box, self.epoch):
            self.waiting[thing_id] = now

    def thing_at(self, x: float, y: float) -> dict:
        """What is at this point of the view (0 to 1 across and down), as of the last look."""
        owner, new = self.known_owner, self.new_patches
        if owner is None:
            return {"thing": None, "new": False}
        row = min(max(int(y * GRID_H), 0), GRID_H - 1)
        col = min(max(int(x * GRID_W), 0), GRID_W - 1)
        thing_id = int(owner[row, col])
        if thing_id < 0:                 # outlines are smoothed, so a click near an edge may just miss
            around = owner[max(row - 1, 0):row + 2, max(col - 1, 0):col + 2].ravel()
            around = around[around >= 0]
            thing_id = int(np.bincount(around).argmax()) if around.size else -1
        return {"thing": thing_id if thing_id >= 0 else None, "new": bool(new[row, col])}


# ---------------------------------------------------------------------------
# What he expects: a small network of his own that grows from what he sees (experience.py)
# ---------------------------------------------------------------------------
class Noticer:
    """Tells his network once a minute what was in view and where, and turns what surprises it into a line in his diary
    and, about a thing a person has named, a question.

    People get no cell, and neither does what is part of them or worn by them: he would otherwise keep a record of who
    is in the room and when. For the same reason a thing gets none until the guide model has said what kind of thing it
    is, also when a person has given it a name, and none when its description mentions a person. People, and what may be
    one, count only as something that stands in front of a part of the view.
    It works on the looking thread. Whatever goes wrong in here, his eyes stay open and his memory is written down.
    """

    def __init__(self, memory: Memory):
        self.folder = memory.folder
        self.net = Experience()
        self.failed = ""
        self.shut = False                    # his network's file cannot be opened at the moment: nothing is written over it
        self.last = self.tried = 0.0
        self._clear()
        self._open()

    def _open(self):
        """Opens what he has come to expect. While another program has the file open he notices nothing, leaves the file
        as it is and tries again every minute. A file that cannot be read is put aside, and he starts afresh."""
        waited, self.shut, useless = self.shut, True, False
        try:
            self.net = Experience.load(self.folder)
            self.shut = False
        except OSError as error:
            self._complain("cannot be opened just now. He notices nothing and tries again every minute", error)
        except Exception as error:  # noqa: BLE001
            self._complain("could not be read and is put aside. He starts afresh", error)
            useless = True
        if useless:                          # not until here: before this the file is still in his own hands
            try:
                os.replace(self.folder / "network.npz", self.folder / "network.damaged.npz")
                self.shut = False
            except OSError:
                pass                         # he tries again in a minute
        elif waited and not self.shut:
            print(f"His network is open now: {len(self.net.cells)} cells.", flush=True)
        if self.net.unslept:                 # he was closed before he could sleep on it
            self._sleep()

    def _sleep(self):
        """He goes through the day once more. When something goes wrong in that, he goes on as he was before it."""
        before = copy.deepcopy(self.net)
        try:
            self.net.sleep()
        except Exception as error:  # noqa: BLE001
            self.net = before
            self._complain("could not go through the day", error)

    def _clear(self):
        self.began = self.sampled = 0.0
        self.samples = 0
        self.spots: dict[int, list] = {}     # thing id -> [samples it was steadily in view, sum of x, sum of y]
        self.hidden = np.zeros(FIELDS)       # samples in which someone, or something new, filled this part of the view
        self.words: dict[int, str | None] = {}       # thing id -> its key in this minute, None for what gets no cell
        self.pending: tuple | None = None    # a question that waits for its turn: (concept id, question, since)

    def reset(self):
        """He forgets everything, this too. The file itself is moved away with the rest of his memory."""
        self.net, self.shut = Experience(), False
        self._clear()

    def _complain(self, what: str, error: Exception):
        if what != self.failed:
            self.failed = what
            print(f"His network {what}: {type(error).__name__}: {error}", flush=True)

    # -- which things count -----------------------------------------------------
    @staticmethod
    def _someone(memory: Memory, thing: dict) -> bool:
        """Is this a person, part of one, or worn by one? In doubt, yes."""
        concept = memory.concepts.get(thing.get("concept"))
        things = [memory.things[i] for i in concept["things"] if i in memory.things] if concept else [thing]
        guesses = [g for g in ((each.get("guess") or {}).get("name") or "" for each in things) if g]
        words = set(re.findall(r"[a-z]+", " ".join(guesses + ([concept["name"]] if concept else [])).lower()))
        if not guesses:                      # the guide model has not said what kind of thing it is: "Omar" may be someone
            return True
        if words & (PEOPLE_WORDS | WORN_WORDS | ROLE_WORDS) or any(word.endswith(("man", "woman", "men", "person")) for word in words):
            return True
        return any(mentions_person((each.get("guess") or {}).get("line") or "") for each in things)

    def _key(self, memory: Memory, thing_id: int) -> str | None:
        thing = memory.things.get(thing_id)
        if thing is None or not thing.get("lasting") or self._someone(memory, thing):
            return None
        if thing.get("concept") in memory.concepts:
            return f"c{thing['concept']}"
        return f"t{thing_id}" if (thing.get("guess") or {}).get("name") else None

    def _follow(self, memory: Memory):
        """Names are given, parts are joined under one name, and a thing may turn out to be a person: the cells follow."""
        for key in list(self.net.at):
            number = int(key[1:])
            if key[0] == "t":
                now = self._key(memory, number)
                if now is None:
                    self.net.drop(key)
                elif now != key:
                    self.net.join(key, now)
            elif number not in memory.concepts or not any(self._key(memory, i) for i in memory.concepts[number]["things"]):
                self.net.drop(key)

    # -- once a second, and once a minute -----------------------------------------
    def look(self, memory: Memory, steady: list[int], owner: np.ndarray, new: np.ndarray, now: float, mind: "Mind | None"):
        if now - self.sampled < 1.0 and now >= self.sampled:
            return
        if self.shut:
            if not 0 <= now - self.tried < MOMENT:
                self.tried = now
                self._open()
            return
        try:
            self._look(memory, steady, owner, new, now, mind)
        except Exception as error:  # noqa: BLE001
            self._complain("stumbled and skips this minute", error)
            self._clear()

    def _look(self, memory, steady, owner, new, now, mind):
        if not 0 <= now - self.last < 3 * MOMENT:        # his eyes were shut, or the clock was set: nothing is 'lately'
            self.net.awake()
            self._clear()
        self.last = self.sampled = now
        self.began = self.began or now
        self.samples += 1
        for thing_id in steady:
            if thing_id not in self.words:
                self.words[thing_id] = self._key(memory, thing_id)
        someone = [i for i in steady if self.words[i] is None and i in memory.things and self._someone(memory, memory.things[i])]
        blocked = (new | np.isin(owner, someone)).ravel()
        self.hidden += np.bincount(PATCH_FIELD, weights=blocked, minlength=FIELDS) >= HIDDEN_SHARE * FIELD_SIZE
        flat = owner.ravel()
        known = flat >= 0
        if known.any():
            count = np.bincount(flat[known])
            across, down = (np.bincount(flat[known], weights=at[known]) for at in (PATCH_X, PATCH_Y))
            for thing_id in steady:
                if self.words[thing_id] and thing_id < len(count) and count[thing_id]:
                    spot = self.spots.setdefault(thing_id, [0, 0.0, 0.0])
                    spot[0] += 1
                    spot[1] += across[thing_id] / count[thing_id]
                    spot[2] += down[thing_id] / count[thing_id]
        if self.pending:
            self._ask(memory, mind, now)
        if now - self.began >= MOMENT:
            self._minute(memory, now)

    def _minute(self, memory: Memory, now: float):
        if self.net.unslept and self.net.days[-1] != day_of(now):
            self._sleep()                    # a day is over and nobody closed him: he goes through it now, just as if
            self.net.awake()                 # he had been closed at the end of it and opened again
        self._follow(memory)
        places: dict[str, list[int]] = {}
        for thing_id, (count, x, y) in self.spots.items():
            key = self._key(memory, thing_id)
            if key and count >= SEEN_SHARE * self.samples:
                places.setdefault(key, []).append(int(x / count * FIELDS_X) + FIELDS_X * int(y / count * FIELDS_Y))
        seen = {}
        for key, fields in places.items():   # of several parts with one name, the one nearest to where it usually is
            home = self.net.cells[self.net.at[key]].home if key in self.net.at else -1
            seen[key] = min(fields, key=lambda f: (apart(f, home) if home >= 0 else 0, f))
        covered = {int(f) for f in np.flatnonzero(self.hidden >= 0.5 * self.samples)}
        pending = self.pending
        self._clear()
        self.pending, self.began, self.sampled = pending, now, now
        surprise = self.net.moment(now, seen, covered)
        if surprise:
            self._noticed(memory, surprise, now)
        self.save()                          # every minute: closing the window gives him no time to do it at the end

    # -- what he makes of a surprise ------------------------------------------------
    def _noticed(self, memory: Memory, surprise, now: float):
        if surprise.kind == "everything":
            memory.note("noticed", what="everything", text="Almost nothing is where he expects it")
            return
        number = int(surprise.key[1:])
        concept = memory.concepts.get(number) if surprise.key[0] == "c" else None
        name = concept["name"] if concept else (memory.things[number].get("guess") or {}).get("name") or ""
        text = {"missing": f'"{name}" is not here, although he expected it',
                "moved": f'"{name}" is not in its usual place',
                "odd": f'"{name}" is here, although it never is at this time'}[surprise.kind]
        memory.note("noticed", what=surprise.kind, name=name, text=text, expected=round(surprise.expected, 2))
        if concept is None or concept.get("guide_only"):
            return                           # he asks only about what a person has named
        before = [q["state"] for q in concept.get("questions", []) if q.get("noticed")]
        if before[-2:] == ["skipped", "skipped"]:
            return                           # twice set aside: his guide does not want to be asked this
        question = {"missing": f'I expected "{name}" to be here now, but it is not. Where is it?',
                    "moved": f'"{name}" is not in its usual place. Why was it moved?',
                    "odd": f'"{name}" is never here at this time, but now it is. Why?'}[surprise.kind]
        self.pending = (number, question, now)

    def _ask(self, memory: Memory, mind: "Mind | None", now: float):
        concept_id, question, since = self.pending
        concept = memory.concepts.get(concept_id)
        if mind is None or concept is None or concept.get("guide_only") or now - since > QUESTION_WAITS:
            self.pending = None              # it no longer matters, or he was started with --no-mind and asks nothing
            return
        waiting = sum(1 for each in memory.concepts.values() if any(q["state"] == "open" for q in each.get("questions", [])))
        if waiting >= MIND_OPEN_AT_ONCE or now - mind.asked < MIND_REST_SECONDS:
            return                           # its turn has not come: the same limits as for his other questions
        if memory.ask(concept_id, question, None, now, noticed=True):
            self.pending = None
            mind.asked = now
            mind.mark("kept", what="question", name=concept["name"], text=question, set=True)

    # -- disk -------------------------------------------------------------------
    def save(self) -> bool:
        if self.shut:
            return False
        try:
            self.folder.mkdir(parents=True, exist_ok=True)
            self.net.save(self.folder)
            return True
        except OSError as error:             # another program has the file open: he tries again at the next save
            self._complain("could not be written down just now", error)
            return False

    def close(self, memory: Memory):
        """He closes his eyes and goes through the day once more. The day is written down before that too: when he is cut
        off in the middle, or something goes wrong, that is what he finds, and he goes through it when he is opened again."""
        if self.shut:
            return
        try:
            self._follow(memory)
            self.save()
            self._sleep()
            for _ in range(5):
                if self.save():
                    return
                time.sleep(0.5)
        except KeyboardInterrupt:            # you do not want to wait
            pass
        except Exception as error:  # noqa: BLE001
            self._complain("could not go through the day", error)


# ---------------------------------------------------------------------------
# The guide model: answers "what is this?" when you are not there to
# ---------------------------------------------------------------------------
class Guide:
    """A vision model that can name a region of a picture (Florence-2). It works on its own thread.

    It is read from the models folder and never fetched while he runs. If it is not there,
    he runs without it and asks you instead.
    """

    def __init__(self, folder: Path, device: torch.device, answers: queue.Queue, log: bool = False):
        self.folder, self.device, self.answers, self.log = folder, device, answers, log
        self.state = "loading"               # then "ready", or "failed"
        self.jobs: queue.Queue = queue.Queue(maxsize=6)
        self.complained = False
        threading.Thread(target=self._run, daemon=True).start()

    @staticmethod
    def find(models: Path) -> Path | None:
        """Where the guide model sits on this laptop, or None if it has not been put there."""
        snapshots = models / "hub" / ("models--" + GUIDE_MODEL.replace("/", "--")) / "snapshots"
        if snapshots.is_dir():
            for folder in sorted(snapshots.iterdir()):
                if (folder / "model.safetensors").exists() and (folder / "config.json").exists():
                    return folder
        return None

    def ask(self, thing_id: int, frame: np.ndarray, box: tuple, epoch: int) -> bool:
        """Queues the question "what is this thing?". False if the guide model is busy or not ready."""
        if self.state != "ready":
            return False
        try:
            self.jobs.put_nowait((thing_id, frame, box, epoch))
        except queue.Full:
            return False
        return True

    def _run(self):
        try:
            from PIL import Image
            from transformers import AutoProcessor, Florence2ForConditionalGeneration
            from transformers.utils import logging as quiet
            quiet.set_verbosity_error()
            quiet.disable_progress_bar()
            self.dtype = torch.float16 if self.device.type == "cuda" else torch.float32
            self.model = Florence2ForConditionalGeneration.from_pretrained(
                self.folder, local_files_only=True, dtype=self.dtype).to(self.device).eval()
            self.processor = AutoProcessor.from_pretrained(self.folder, local_files_only=True)
            self.Image = Image
        except Exception as error:  # noqa: BLE001  whatever goes wrong, his eyes stay open
            self.state = "failed"
            print(f"The guide model could not be loaded ({type(error).__name__}: {error}). He will ask you instead.", flush=True)
            return
        self.state = "ready"
        print("The guide model is ready.", flush=True)
        while True:
            thing_id, frame, box, epoch = self.jobs.get()
            try:
                with GPU_TURN:
                    name, guess, line, sure = self._answer(frame, box)
            except Exception as error:  # noqa: BLE001
                name, guess, line, sure = "", "", "", 0.0
                if not self.complained:
                    self.complained = True
                    print(f"The guide model could not answer ({type(error).__name__}: {error}).", flush=True)
            if self.log:
                print(f"guide: thing {thing_id} box {tuple(round(v, 2) for v in box)} -> name {name!r} "
                      f"guess {guess!r} sure {sure:.2f} line {line!r}", flush=True)
            self.answers.put(Telling(thing_id, name, line, GUIDE_NAME, source="guide", guess=guess, sure=sure, epoch=epoch))

    @torch.inference_mode()
    def _say(self, image, task: str, where: str = "", tokens: int = 40):
        """One question to the model. Returns its parsed answer and how sure it was (0 to 1)."""
        inputs = self.processor(text=task + where, images=image, return_tensors="pt").to(self.device, self.dtype)
        out = self.model.generate(**inputs, max_new_tokens=tokens, num_beams=3, do_sample=False,
                                  output_scores=True, return_dict_in_generate=True)
        raw = self.processor.batch_decode(out.sequences, skip_special_tokens=False)[0]
        answer = self.processor.post_process_generation(raw, task=task, image_size=image.size)[task]
        return answer, math.exp(float(out.sequences_scores[0]))

    def _answer(self, frame: np.ndarray, box: tuple):
        """Returns (a name it is sure of or "", its best guess, a short description, how sure).

        It is shown the whole view and asked about the thing's box, so it sees the thing in its surroundings.
        """
        small = cv2.resize(frame, (VIEW_W, VIEW_H), interpolation=cv2.INTER_AREA)
        image = self.Image.fromarray(cv2.cvtColor(small, cv2.COLOR_BGR2RGB))
        where = "".join(f"<loc_{max(0, min(999, int(v * 1000)))}>" for v in box)
        category, sure = self._say(image, "<REGION_TO_CATEGORY>", where)
        described, _ = self._say(image, "<REGION_TO_DESCRIPTION>", where)

        def tidy(text) -> str:
            text = clean(re.sub(r"<[^>]*>", " ", str(text or "")), 200)
            return "person" if fold(text) in PERSON_WORDS else text

        category, described = tidy(category), tidy(described).rstrip(". ")
        if fold(described) == fold(category):
            described = ""
        return (category if sure >= GUIDE_SURE else ""), category, described, sure


# ---------------------------------------------------------------------------
# His inner voice: asks his guide about the things that have a name
# ---------------------------------------------------------------------------
OWN_WORDS = re.compile(r"\b(my guide's|my guide|i asked|i have seen|i saw|i see|i know|i do not know|told me|showed me)\b", re.I)
FIRST_PERSON = re.compile(r"\b(i|my|me|mine|myself|we|our|us)\b", re.I)
# Words that carry no subject of their own. Two questions are compared by the other words they use.
FUNCTION_WORDS = {"what", "which", "who", "whose", "where", "when", "why", "how", "is", "are", "was", "were", "be", "does",
                  "do", "did", "can", "could", "will", "would", "has", "have", "had", "the", "a", "an", "this", "that",
                  "these", "those", "it", "its", "of", "to", "in", "on", "at", "and", "or", "my", "guide", "guide's",
                  "there", "any", "he", "she", "they", "his", "her", "their"}


def slips(text: str) -> bool:
    """Has the language model taken the guide's "I" or "my" for his own? Any first person beyond a few set phrases counts."""
    return bool(FIRST_PERSON.search(OWN_WORDS.sub(" ", text))) or "guide's name" in text.lower()


def mentions_person(text: str) -> bool:
    return any(word in PEOPLE_WORDS for word in re.findall(r"[a-z]+", text.lower()))


# What a guide typed about themself, said back about the guide. The program does this word for word before the
# language model sees it, because the model kept taking a guide's "I", "my" and "we" for its own. This list is part of
# what was measured. Only the forms with an apostrophe are taken for "we're", "I'll" and "I'd": "were", "ill" and "id" are words.
GUIDE_WORDS = {
    "i": "my guide", "me": "my guide", "myself": "my guide", "my": "my guide's", "mine": "my guide's",
    "i'm": "my guide is", "im": "my guide is", "i've": "my guide has", "ive": "my guide has",
    "i'll": "my guide will", "i'd": "my guide would",
    "we": "my guide and others", "us": "my guide and others", "ourselves": "my guide and others",
    "our": "my guide and others'", "ours": "my guide and others'",
    "we're": "my guide and others are", "we've": "my guide and others have", "we'll": "my guide and others will",
}
GUIDE_WORD = re.compile(r"(?<![\w'])(" + "|".join(sorted((re.escape(w) for w in GUIDE_WORDS), key=len, reverse=True)) + r")(?![\w'])", re.I)


def about_guide(text: str) -> str:
    """ "my phone, dont touch it" -> "my guide's phone, dont touch it" """
    text = text.replace("’", "'")

    def swap(found):
        new = GUIDE_WORDS[found.group(1).lower()]
        start = found.start() == 0 or text[:found.start()].rstrip().endswith((".", "!", "?"))
        return new[0].upper() + new[1:] if start else new

    return GUIDE_WORD.sub(swap, text)


# What a guide types to him when they talk, said in his own inner voice before the language model sees it: the
# guide's "you" is he, and the guide's "I" is the guide. Done word for word by the program, like the list above,
# because the model kept answering "who am I?" about itself. This list is part of what was measured.
INNER_WORDS = {
    **GUIDE_WORDS,
    "am i": "is my guide", "i am": "my guide is", "do i": "does my guide", "have i": "has my guide", "i have": "my guide has",
    "are you": "am I", "are u": "am I", "you are": "I am", "u are": "I am", "u r": "I am", "you're": "I am", "youre": "I am",
    "were you": "was I", "you were": "I was", "you": "I", "u": "I", "your": "my", "ur": "my", "yours": "mine",
    "yourself": "myself", "tell me about": "what do I know about", "tell me": "my guide wants to know",
}
INNER_WORD = re.compile(r"(?<![\w'])(" + "|".join(sorted((re.escape(w).replace(r"\ ", r"\s+") for w in INNER_WORDS), key=len, reverse=True))
                        + r")(?![\w'])", re.I)
# after one of these the guide's "you" is "me", not "I": "what did I tell you" -> "what did my guide tell me"
YOU_AS_ME = {"tell", "told", "show", "showed", "shown", "ask", "asked", "give", "gave", "given", "see", "saw", "about", "to",
             "for", "with", "of", "at", "from", "by", "on", "like", "call", "called", "name", "named", "teach", "taught",
             "help", "helped", "thank", "love", "hear", "heard", "know", "knew", "made", "make", "than", "and"}


def to_inner(text: str) -> str:
    """ "who am i" -> "who is my guide", "what do you see" -> "what do I see", "can you see me" -> "can I see my guide" """
    text = text.replace("’", "'")

    def swap(found):
        key = re.sub(r"\s+", " ", found.group(1).lower())
        if key in ("you", "u"):
            before = re.findall(r"[a-z']+", text[:found.start()].lower())
            if before and before[-1] in YOU_AS_ME:
                return "me"
        return INNER_WORDS[key]

    return INNER_WORD.sub(swap, text)


class Mind:
    """A small language model that writes his questions and his thoughts (MiniCPM5, run by llama.cpp). It works on its own thread.

    It is read from the models folder and never fetched while he runs. Without it he still asks his first
    question about each name, which is a set one, and nothing after that.
    """

    # This wording is the one that was measured (see the README), so change it only with a new measurement.
    # The model is asked for a thought as well as a question because that is the form it was tested in.
    # That thought is not kept: on 12 pages it had not seen, 4 of those thoughts were wrong. The thought he keeps
    # comes from a request of its own, further down.
    SYSTEM = ("You are the inner voice of a young mind that sees through a camera. Everything you know is in the notes "
              "you are given. Your guide is a person who tells you things, and what your guide says is true. "
              "A guide model also names things, and its words are only guesses.\n\n"
              'Speak as "I", in short plain sentences. Say only what follows from the notes. When your guide says "I" '
              'or "my", that means your guide, not you. Do not describe how a person looks.')
    ASK = ("Write exactly two lines and nothing else.\n"
           'THOUGHT: In one or two sentences, say what I know about "{name}" from the notes. What my guide said comes first.\n'
           'QUESTION: Ask my guide one short, specific question about "{name}" that the notes do not answer yet.')
    EXAMPLES = [
        ("lamp",
         'Notes about "lamp"\n\nWhat my guide said:\n- My guide named it "lamp".\n'
         '- My guide said: "It is the lamp on my desk. I switch it on when it gets dark."\n\n'
         'What the guide model guessed:\n- Its guess for the name was "lamp".\n\n'
         'What I have seen:\n- First seen yesterday. Seen 5 times, for 400 seconds in all.\n- In view at the same time: "desk".',
         "THOUGHT: The lamp stands on my guide's desk. My guide switches it on when it gets dark.\n"
         "QUESTION: What does the lamp do when it is switched on?"),
        ("chair",
         'Notes about "chair"\n\nWhat my guide said:\n- My guide named it "chair".\n'
         '- My guide said: "It is my chair. I sit on it when I work."\n\n'
         'What the guide model guessed:\n- Its guess for the name was "chair".\n\n'
         'What I have seen:\n- First seen today. Seen 2 times, for 150 seconds in all.\n- In view at the same time: "desk".',
         "THOUGHT: This chair belongs to my guide. My guide sits on it when working.\n"
         "QUESTION: Does anyone else sit on this chair?"),
        ("Sam",
         'Notes about "Sam"\n\nWhat my guide said:\n- My guide named it "Sam".\n'
         '- My guide said: "He is my brother. He visits me on Fridays."\n\n'
         'What the guide model guessed:\n- Its guess for the name was "person".\n\n'
         "What I have seen:\n- First seen today. Seen 1 time, for 60 seconds in all.",
         "THOUGHT: Sam is my guide's brother. He visits my guide on Fridays.\n"
         "QUESTION: Where does Sam live?"),
        ("box",
         'Notes about "box"\n\nWhat my guide said:\n- Nothing yet.\n\n'
         'What the guide model guessed:\n- It guessed the name "box" for 2 parts of what I saw.\n\n'
         "What I have seen:\n- First seen today. Seen 1 time, for 12 seconds in all.",
         "THOUGHT: My guide has not said anything about this yet. The guide model guesses it is a box.\n"
         "QUESTION: Is this really a box, and what is kept in it?"),
    ]

    # His thoughts: a request of their own, which sees only the name and what people said about it. This wording was
    # measured too. On 12 pages the model had not seen, 12 of its 12 thoughts were right, and of 120 further tries
    # none was wrong (see the README). Change it only with a new measurement, on pages it has not seen.
    THINK_SYSTEM = ("You are the inner voice of a young mind that sees through a camera. Your guide is a person who tells "
                    "you things, and what your guide says is true.\n\n"
                    "You rewrite the notes as your own thought, in short plain sentences. Keep every fact exactly as the "
                    "notes give it: who owns what, who does what, and when. Do not add places, reasons or anything else. "
                    'Always write "my guide" for your guide, never "he" or "she". When my guide tells me to do or not to do '
                    'something, write "My guide told me to" or "My guide told me not to".')
    THINK_ASK = ("Write exactly one line and nothing else.\n"
                 'THOUGHT: In one or two sentences, say what my guide told me about "{name}". Add nothing my guide did not say.')
    THINK_EXAMPLES = [       # a name, what a guide said about it as (his question or "", their words), and the thought
        ("lamp", [("", "It is the lamp on my desk. I switch it on when it gets dark.")],
         "THOUGHT: The lamp is on my guide's desk. My guide switches it on when it gets dark."),
        ("kitchen", [("", "we eat lunch here"), ("", "our fridge is always full")],
         "THOUGHT: My guide and others eat lunch here. Their fridge is always full."),
        ("Sam", [("", "he is our accountant"), ("", "comes on fridays")],
         "THOUGHT: Sam is the accountant of my guide and others. He comes on Fridays."),
        ("Lina", [("", "Lina is the cleaner. She comes at 6.")],
         "THOUGHT: Lina is the cleaner. She comes at 6."),
        ("stapler", [("", "my stapler, dont move it")],
         "THOUGHT: The stapler is my guide's. My guide told me not to move it."),
        ("umbrella", [("Whose is it?", "mine"), ("Who uses it?", "me, and Zara when it rains")],
         "THOUGHT: The umbrella is my guide's. My guide uses it, and Zara uses it when it rains."),
        ("radiator", [("", "gets hot in winter")],
         "THOUGHT: The radiator gets hot in winter."),
    ]

    # Talking with him: a request of its own. He is handed his own notes (about himself and his guide, what is in
    # view, what he did last, his page for the names in what was said, and what his library says) and answers from
    # those alone. This wording was measured as well (see the README): change it only with a new measurement.
    TALK_SYSTEM = ("You are the inner voice of a young mind that sees through a camera. Your guide is the person who types "
                   "to you. Everything you know is in your notes: what you see, what your guide told you, and what you "
                   "read in your library. You know nothing else.\n\n"
                   'Speak as "I", in short plain sentences. Always write "my guide" for your guide, never "you", "he" or '
                   '"she". Answer only from the notes, and say how I know it: I see it, my guide told me, or I read it. '
                   "If the notes do not hold the answer, say that I do not know that yet. Never guess. Never describe "
                   "how a person looks.")
    TALK_ASK = ("Write exactly one line and nothing else.\n"
                "ANSWER: Answer what my guide said in one to three short sentences, from my notes only. If my notes do "
                "not answer it, say that I do not know that yet.")
    _DESK = {"me": {"first": "yesterday", "things": 9, "names": 3}, "guide": "", "names": ["lamp", "desk", "Sam"]}
    _LAMP = {"name": "lamp", "known": [("", "It is the lamp on my desk. I switch it on when it gets dark.")], "seen": (5, "yesterday")}
    TALK_EXAMPLES = [        # his notes with what the guide typed, and his answer
        ({**_DESK, "view": [("lamp", True), ("desk", True)], "unnamed": 1, "did": [("told", "lamp")], "say": "what do you see"},
         "ANSWER: I see the lamp and the desk. My guide named both for me. I also see one thing I have no name for."),
        ({**_DESK, "view": [("lamp", True)], "did": [("told", "lamp")], "about": [_LAMP], "say": "whose lamp is this"},
         "ANSWER: It is my guide's lamp. My guide told me it is on my guide's desk and that my guide switches it on when it gets dark."),
        ({**_DESK, "view": [("lamp", True)], "did": [("told", "lamp")], "about": [_LAMP], "say": "how old is it?"},
         "ANSWER: I do not know that yet. My guide told me the lamp is on my guide's desk, but not how old it is."),
        ({**_DESK, "view": [("desk", True)], "did": [],
          "read": [("River", "A river is a stream of water that flows through a channel in the ground.")],
          "say": "do you know what a river is"},
         "ANSWER: I have never seen a river. I read in my library that a river is a stream of water that flows "
         "through a channel in the ground."),
        ({**_DESK, "view": [], "unnamed": 2, "did": [], "say": "who are you"},
         "ANSWER: I am a young mind that sees through the camera of a laptop. I have no name yet. I know 9 things by "
         "sight and have 3 names for them."),
        ({**_DESK, "view": [("desk", True)],
          "did": [("thought", "lamp", "The lamp is on my guide's desk."), ("asked", "Sam", "Where does Sam live?", True)],
          "say": "what are you thinking about"},
         "ANSWER: I wrote a thought about the lamp: it is on my guide's desk. I also asked my guide where Sam lives, "
         "and I am waiting for the answer."),
        ({**_DESK, "view": [("person", False), ("cup", False)], "did": [], "say": "do you know who i am"},
         "ANSWER: The person who types to me is my guide. My guide has not told me a name yet."),
        ({**_DESK, "view": [("desk", True)], "did": [], "say": "hello"},
         "ANSWER: Hello. I see the desk right now."),
        ({**_DESK, "view": None, "did": [], "say": "can you see me"},
         "ANSWER: I see nothing right now. It is dark, or my eyes are closed, so I cannot see my guide."),
        ({**_DESK, "view": [("desk", True)], "did": [("told", "desk")],
          "about": [{"name": "desk", "known": [("", "my desk")], "seen": (9, "yesterday")}], "say": "what is a desk made of"},
         "ANSWER: I do not know that yet. My guide told me it is my guide's desk, but not what a desk is made of."),
        ({**_DESK, "view": [("person", False), ("cup", False)], "did": [], "say": "whats that"},
         "ANSWER: I see a person and a cup. Those names are only the guide model's guesses. My guide has not told "
         "me about them yet."),
    ]

    def __init__(self, file: Path | None, answers: queue.Queue, log: bool = False):
        self.file, self.answers, self.log = file, answers, log
        self.state = "loading" if file else "none"       # then "ready", or "failed"
        self.jobs: queue.Queue = queue.Queue(maxsize=1)
        self.busy, self.busy_since = False, 0.0
        self.complained = False
        self.trace: deque = deque(maxlen=MIND_TRACE)     # the view into his mind: kept only while he runs, never saved
        self.trace_lock = threading.Lock()
        self.marks = 0
        self.doing: dict | None = None       # what the language model is writing at this moment
        self.heard: deque = deque()          # what a guide said to him and he has not answered yet
        self.here: list[int] = []            # the things steadily in view at his last look, and when that was
        self.here_at = 0.0
        self.library: Library | None = None  # set once his library is open: he asks when it holds nothing about a name
        self.reset()
        if file:
            threading.Thread(target=self._run, daemon=True).start()

    def reset(self):
        self.checked = 0.0                   # when he last looked for something to ask about
        self.asked = 0.0                     # when he last asked a new question
        self.failed: dict[int, str] = {}     # names the model found no usable question for, and what he knew then
        self.pondered = 0.0                  # when he last took in a thought
        self.unthought: dict[int, str] = {}  # names the model wrote no usable thought for, and what he had been told then
        self.heard.clear()
        with self.trace_lock:                # what he forgets is gone from this view as well
            self.trace.clear()
            self.doing = None
            # an open page sees this change and clears the lines it still shows; never the same twice
            self.born = max(time.time(), getattr(self, "born", 0.0) + 0.001)

    # -- the view into his mind -----------------------------------------------
    def mark(self, kind: str, **details):
        """One line in the view into his mind: what he was handed, what the language model wrote, what became of it."""
        with self.trace_lock:
            self.marks += 1
            self.trace.append({"n": self.marks, "t": time.time(), "kind": kind, **details})

    def recall(self, memory: Memory):
        """Puts the talk kept from earlier runs back into the view, marked as old."""
        with memory.lock:
            lines = list(memory.talk)
        with self.trace_lock:
            for line in lines:
                self.marks += 1
                self.trace.append({"n": self.marks, "t": line["t"], "kind": "heard" if line["who"] == "guide" else "said",
                                   "text": line["text"], "by": line.get("by", ""), "old": True})

    def view(self, memory: Memory | None, now: float, after: int = 0) -> dict:
        """What the viewer page shows of his mind: what the language model is doing now, and the lines since `after`."""
        with self.trace_lock:
            lines = [line for line in self.trace if line["n"] > after]
            doing, last, born = (dict(self.doing) if self.doing else None), self.marks, self.born
        waiting, gaps = 0, None
        if memory:
            with memory.lock:
                waiting = sum(1 for concept in memory.concepts.values()
                              if any(q["state"] == "open" for q in concept.get("questions", [])))
                gaps = self._gaps(memory)
        return {"state": self.state, "talk": TALK, "library": self.library.state if self.library else "none", "gaps": gaps,
                "doing": doing, "unanswered": len(self.heard), "open": waiting, "open_most": MIND_OPEN_AT_ONCE,
                "rest": max(0, round(MIND_REST_SECONDS - (now - self.asked))), "now": now, "born": born, "last": last,
                "lines": lines}

    @staticmethod
    def _gaps(memory: Memory) -> dict:
        """What he does not know yet, counted straight from his memory with it locked. No language model has a hand in it."""
        nothing, waiting, many = [], [], []
        for concept in memory.concepts.values():
            if concept.get("guide_only"):
                continue
            name, read = concept["name"], concept.get("read") or {}
            if read.get("for") != fold(name):
                read = {}
            told = any(entry.get("source") != "guide" and not entry.get("naming") for entry in concept["told"])
            if any(q["state"] == "open" for q in concept.get("questions", [])):
                waiting.append(name)
            if not told and "text" not in read:
                nothing.append(name)
            if read.get("none") == "many":
                many.append(name)
        return {"waiting": waiting[:8], "nothing": nothing[:8], "many": many[:8],
                "guessed": sum(1 for concept in memory.concepts.values() if concept.get("guide_only")),
                "nameless": sum(1 for thing in memory.things.values() if thing.get("concept") is None and thing.get("lasting"))}

    @staticmethod
    def find(models: Path) -> Path | None:
        """Where the language model sits on this laptop, or None if it has not been put there."""
        file = models / "mind" / MIND_MODEL
        return file if file.is_file() else None

    # -- on the looking thread ------------------------------------------------
    def wonder(self, memory: Memory, steady: list[int], now: float, epoch: int):
        """Called at every look with the things steadily in view. Starts at most one thought or one new question, and not often."""
        try:
            self._wonder(memory, steady, now, epoch)
        except Exception as error:  # noqa: BLE001  whatever goes wrong here, his eyes stay open
            self._complain("could not think of a question", error)

    def _complain(self, what: str, error: Exception):
        if not self.complained:              # said once, not at every look
            self.complained = True
            print(f"His inner voice {what} ({type(error).__name__}: {error}).", flush=True)

    def _wonder(self, memory: Memory, steady: list[int], now: float, epoch: int):
        self.here, self.here_at = steady, now
        if self.busy and now - self.busy_since > 60:
            self.busy = False                # an answer that never came is not waited for forever
            with self.trace_lock:
                self.doing = None
        if now - self.checked < 1.0 or self.busy or self.heard:     # what a guide said to him is answered first
            return
        self.checked = now
        # His thoughts come before his questions and are not held up by the limits on those: a name he may ask
        # nothing more about, or three questions already waiting, must not keep him from thinking about what he is told.
        if self.state == "ready" and now - self.pondered >= MIND_THOUGHT_REST and self._ponder(memory, now, epoch):
            return
        if now - self.asked < MIND_REST_SECONDS:
            return
        first = job = None

        def waiting(concept: dict) -> bool:
            return any(q["state"] == "open" for q in concept.get("questions", []))

        with memory.lock:
            if sum(1 for concept in memory.concepts.values() if waiting(concept)) >= MIND_OPEN_AT_ONCE:
                return
            here: dict[int, dict] = {}       # the names a person has given to what is in view
            for thing_id in steady:
                concept = memory.concepts.get(memory.things.get(thing_id, {}).get("concept"))
                if concept and not concept.get("guide_only"):
                    here[concept["id"]] = concept
            best = None
            for concept in here.values():
                asked = sum(1 for q in concept.get("questions", []) if not q.get("noticed"))
                told = any(entry.get("source") != "guide" and not entry.get("naming") for entry in concept["told"])
                if waiting(concept) or asked >= MIND_PER_NAME:
                    continue
                if not told and asked:       # his first question got no answer, and he has nothing else to go on
                    continue
                read = concept.get("read") or {}
                looked = read.get("for") == fold(concept["name"])
                if not told and not looked and self.library and self.library.state == "ready":
                    continue                 # he looks the name up first, and asks once he knows what his library holds
                if told and (self.state != "ready" or self.failed.get(concept["id"]) == memory.signature(concept)):
                    continue
                if best is None or asked < best[0]:
                    best = (asked, concept, told)
            if best is None:
                return
            _, concept, told = best
            if told:
                job = ("ask", concept["id"], memory.signature(concept), self._quote(concept["name"]),
                       self._notes(memory, concept, list(here.values()), now), self._asked(concept), epoch)
            else:
                read = concept.get("read") or {}
                first = (concept["id"], concept["name"], read.get("for") == fold(concept["name"]) and read.get("none") == "none")
        if first:                            # nothing to go on but the name: a set question, no model needed
            question = (f'My library has nothing about "{first[1]}". What is it?' if first[2] else
                        f'What should I know about "{first[1]}"?')
            if memory.ask(first[0], question, None, now):
                self.asked = now
                self.mark("kept", what="question", name=first[1], text=question, set=True)
        elif job:
            self._send(job, now)

    def _send(self, job: tuple, now: float):
        try:
            self.jobs.put_nowait(job)
        except queue.Full:
            return
        self.busy, self.busy_since = True, now
        what = {"think": "thought", "ask": "question", "talk": "reply"}[job[0]]
        name = "" if what == "reply" else job[3]
        notes = self._talk_handed(job[1]) if what == "reply" else job[4]
        with self.trace_lock:
            self.doing = {"what": what, "name": name, "since": now}
        self.mark("handed", what=what, name=name, notes=notes)

    # -- talking with him -----------------------------------------------------
    def hear(self, saying: Saying, memory: Memory, now: float) -> bool:
        """Takes in something a guide typed to him. He answers as soon as the language model is free."""
        text, by = clean(saying.text, 300), clean(saying.by, 40)
        if not TALK or not text or len(self.heard) >= TALK_WAITING:
            return False
        memory.said("guide", text, now, by)
        self.mark("heard", text=text, by=by)
        if self.state in ("ready", "loading"):
            self.heard.append(text)
        else:                                # no language model, or it did not load: he has no words
            self.mark("lost", what="reply", name="", why="no_voice")
        return True

    def tick(self, memory: Memory, now: float, epoch: int):
        """Called between two looks, whether or not he sees anything: answers what a guide said, one thing at a time."""
        try:
            if self.busy and now - self.busy_since > 60:
                self.busy = False            # an answer that never came is not waited for forever
                with self.trace_lock:
                    self.doing = None
            if self.heard and not self.busy and self.state == "ready":
                self._send(("talk", self._page(memory, self.heard[0], now), epoch), now)
                if self.busy:
                    self.heard.popleft()
        except Exception as error:  # noqa: BLE001  whatever goes wrong here, his eyes stay open
            self.heard.clear()
            self._complain("could not answer", error)

    @staticmethod
    def _mentioned(text: str, names: list[str]) -> list[str]:
        """The names he knows that occur in what was said, a plural counting as its singular."""
        words = re.findall(r"[a-z0-9']+", text.lower())
        have = set(words) | {word[:-1] for word in words if len(word) > 3 and word.endswith("s")}
        found = []
        for name in names:
            parts = re.findall(r"[a-z0-9']+", name.lower())
            if parts and all(part in have for part in parts):
                found.append(name)
        return found

    @staticmethod
    def _ago(first: float, now: float) -> str:
        days = (datetime.fromtimestamp(now).date() - datetime.fromtimestamp(first).date()).days
        return "today" if days <= 0 else "yesterday" if days == 1 else f"{days} days ago"

    def _page(self, memory: Memory, text: str, now: float) -> dict:
        """Gathers what he may answer from: himself and his guide, what is in view, what he did last, the names he
        knows, and his page for the names in what was said (or, if none is named, for what is in view)."""
        with memory.lock:
            def newest(concept: dict) -> float:
                return max((entry["t"] for entry in concept["told"]), default=0.0)

            concepts = sorted(memory.concepts.values(), key=lambda c: (bool(c.get("guide_only")), -newest(c)))
            first = min((thing["first_seen"] for thing in memory.things.values()), default=now)
            guide, guide_at = "", 0.0
            for concept in concepts:
                for entry in concept["told"]:
                    if entry.get("source") != "guide" and entry.get("by") not in (None, "", "someone") and entry["t"] >= guide_at:
                        guide, guide_at = entry["by"], entry["t"]
            view, unnamed, in_view = None, 0, []
            if now - self.here_at < 3.0:     # older than that and he is not looking: it is dark, or there is no camera
                view = []
                for thing_id in self.here:
                    concept = memory.concepts.get(memory.things.get(thing_id, {}).get("concept"))
                    if concept is None:
                        unnamed += 1
                    elif concept not in in_view:
                        in_view.append(concept)
                        view.append((concept["name"], not concept.get("guide_only")))
            did = []
            for line in list(memory.recent)[-30:]:
                event, name = line.get("event"), line.get("name", "")
                if event == "thought":
                    did.append(("thought", name, line.get("text", "")))
                elif event == "asked":
                    waiting = any(q["q"] == line.get("question") and q["state"] == "open"
                                  for concept in concepts if concept["name"] == name for q in concept.get("questions", []))
                    did.append(("asked", name, line.get("question", ""), waiting))
                elif event == "answered":
                    did.append(("answered", name))
                elif event == "told" and line.get("source") != "guide":
                    did.append(("told", name))
            named = self._mentioned(text, [concept["name"] for concept in concepts])
            chosen = [c for c in concepts if c["name"] in named] or [c for c in in_view if not c.get("guide_only")][:2]
            about = []
            for concept in chosen[:TALK_NAMES]:
                things = [memory.things[i] for i in concept["things"] if i in memory.things]
                seen = (sum(thing["times_seen"] for thing in things),
                        self._ago(min((thing["first_seen"] for thing in things), default=now), now))
                about.append({"name": concept["name"], "by_guide": not concept.get("guide_only"),
                              "known": memory.known(concept), "seen": seen if things else None})
            return {"me": {"name": "", "first": self._ago(first, now), "things": len(memory.things), "names": len(concepts)},
                    "guide": guide, "view": view, "unnamed": unnamed, "did": did[-3:],
                    "names": [concept["name"] for concept in concepts], "about": about, "read": [], "say": text}

    @classmethod
    def _did(cls, kind: str, name: str, text: str = "", waiting: bool = False) -> str:
        name = cls._quote(name)
        if kind == "thought":
            return f'I wrote a thought about "{name}": "{cls._quote(text)}"'
        if kind == "asked":
            return f'I asked my guide about "{name}": "{cls._quote(text)}"' + (" My guide has not answered yet." if waiting else "")
        if kind == "answered":
            return f'My guide answered my question about "{name}".'
        return f'My guide told me about "{name}".'

    @classmethod
    def _talk_notes(cls, page: dict) -> str:
        """His own notes for one answer, as plain text for the language model. All he may answer from is in here,
        each part under where it comes from. What a guide said about themself is said back about the guide first."""
        me, guide = page["me"], cls._quote(page.get("guide") or "")
        things, names = me["things"], me["names"]
        lines = ["My notes", "", "About me:",
                 "- I see through the camera of a laptop. "
                 + (f'My guide calls me "{cls._quote(me["name"])}".' if me.get("name") else "I have no name yet."),
                 f'- I first opened my eyes {me["first"]}. I know {things} thing{"" if things == 1 else "s"} by sight '
                 f'and have {names} name{"" if names == 1 else "s"} for them.',
                 "", "About my guide:",
                 "- My guide is the person who types to me. "
                 + (f'My guide\'s name is "{guide}".' if guide else "My guide has not told me a name."),
                 "", "What I see right now:"]
        view, unnamed = page.get("view"), page.get("unnamed", 0)
        if view is None:
            lines.append("- Nothing. It is dark, or my eyes are closed.")
        else:
            for name, by_guide in view[:6]:
                lines.append(f'- "{cls._quote(name)}", '
                             + ("which my guide named." if by_guide else "which is only the guide model's guess."))
            if unnamed:
                lines.append(f'- {unnamed} thing{"" if unnamed == 1 else "s"} I have no name for.')
            elif not view:
                lines.append("- Nothing I know.")
        lines += ["", "What I did last:"] + ([f"- {cls._did(*did)}" for did in page.get("did", [])[-3:]] or ["- Nothing yet."])
        known = [f'"{cls._quote(name)}"' for name in page.get("names", [])[:12]]
        lines += ["", "The names I know:", "- " + (", ".join(known) + "." if known else "None yet.")]
        for about in page.get("about", [])[:TALK_NAMES]:
            name = cls._quote(about["name"])
            lines += ["", f'What I know about "{name}":',
                      f'- My guide named it "{name}".' if about.get("by_guide", True)
                      else "- Only the guide model has named it. My guide has said nothing about it."]
            for question, said in about.get("known", []):
                said = cls._quote(about_guide(said))
                lines.append(f'- I asked: "{cls._quote(question)}" My guide said: "{said}"' if question
                             else f'- My guide said: "{said}"')
            if about.get("seen"):
                times, first = about["seen"]
                lines.append(f'- I have seen it {times} time{"" if times == 1 else "s"}, the first time {first}.')
        for title, text in page.get("read", [])[:2]:
            lines += ["", f'What I read in my library under "{cls._quote(title)}":', f'- "{cls._quote(text, 400)}"']
        return "\n".join(lines)

    @classmethod
    def _talk_prompt(cls, page: dict) -> str:
        def turn(role: str, text: str) -> str:
            return f"<|im_start|>{role}\n{text}<|im_end|>\n"

        prompt = turn("system", cls.TALK_SYSTEM)
        for example, answer in cls.TALK_EXAMPLES:
            prompt += turn("user", f"{cls._talk_handed(example)}\n\n{cls.TALK_ASK}")
            prompt += turn("assistant", f"<think>\n\n</think>\n\n{answer}")
        return (prompt + turn("user", f"{cls._talk_handed(page)}\n\n{cls.TALK_ASK}")
                + "<|im_start|>assistant\n<think>\n\n</think>\n\n")

    @classmethod
    def _talk_handed(cls, page: dict) -> str:
        """His notes, and under them what the guide typed, put into his own inner voice by the program."""
        said = cls._quote(to_inner(page["say"]), 300)
        return f'{cls._talk_notes(page)}\n\nWhat my guide just said to me, in my own words: "{said}"'

    def _ponder(self, memory: Memory, now: float, epoch: int) -> bool:
        """Looks for a name whose thought is older than what people have told him about it, in view or not, and
        hands it to the language model. The name he was told about last goes first. True if there was one."""
        best = None
        with memory.lock:
            for concept in memory.concepts.values():
                if concept.get("guide_only"):
                    continue
                known = memory.known(concept)
                if not known:
                    continue                 # a thought needs something a person said: the name alone is not enough
                basis = memory.basis(concept)
                if (concept.get("thought") or {}).get("about") == basis or self.unthought.get(concept["id"]) == basis:
                    continue
                last = max(entry["t"] for entry in concept["told"] if entry.get("source") != "guide" and not entry.get("naming"))
                if best is None or last > best[0]:
                    best = (last, ("think", concept["id"], basis, self._quote(concept["name"]),
                                   self._told(concept["name"], known), epoch))
        if best is None:
            return False
        self._send(best[1], now)
        return True

    def took(self, written: Wondering | Thinking | Said, memory: Memory, epoch: int, now: float):
        """Takes in what the language model wrote, between two looks."""
        self.busy = False
        with self.trace_lock:
            self.doing = None
        if written.epoch != epoch:
            return                           # written before he forgot everything
        thought, name = isinstance(written, Thinking), getattr(written, "name", "")
        try:
            if isinstance(written, Said):
                if written.reply:
                    memory.said("him", written.reply, now)
                    self.mark("said", text=written.reply)
                else:                        # nothing he can keep: he says so and does not make something up
                    self.mark("lost", what="reply", name="", why="nothing")
            elif thought:
                self.pondered = now
                if written.thought and memory.think(written.concept, written.thought, written.basis, now):
                    self.mark("kept", what="thought", name=name, text=written.thought)
                else:
                    self.unthought[written.concept] = written.basis     # nothing usable: he tries again once he is told more
                    self.mark("lost", what="thought", name=name, why="told_more" if written.thought else "nothing")
            elif not written.question:
                self.failed[written.concept] = written.signature        # nothing usable: he asks again once he knows more
                self.mark("lost", what="question", name=name, why="nothing")
            elif memory.ask(written.concept, written.question, written.signature, now):
                self.asked = now
                self.mark("kept", what="question", name=name, text=written.question)
            else:
                self.mark("lost", what="question", name=name, why="told_more")
        except Exception as error:  # noqa: BLE001
            self._complain("could not keep its answer" if isinstance(written, Said) else
                           "could not keep its thought" if thought else "could not ask its question", error)

    @staticmethod
    def _quote(text: str, limit: int = 200) -> str:
        """Something a person or the guide model said, made safe to put inside the notes."""
        return clean(str(text).replace('"', "'").replace("<|", " ").replace("|>", " "), limit)

    @staticmethod
    def _asked(concept: dict) -> list[str]:
        """Every question he has put about this name, answered or not."""
        asked = [q["q"] for q in concept.get("questions", [])]
        return asked + [entry["q"] for entry in concept["told"] if entry.get("q") and entry["q"] not in asked]

    def _notes(self, memory: Memory, concept: dict, here: list[dict], now: float) -> str:
        """The page of one name as plain text for the language model. Called with the memory locked."""
        name = self._quote(concept["name"])
        lines = [f'Notes about "{name}"', "", "What my guide said:", f'- My guide named it "{name}".']
        people = [entry for entry in concept["told"] if entry.get("source") != "guide" and not entry.get("naming")]
        for entry in people[-8:]:
            if entry.get("q"):
                lines.append(f'- I asked: "{self._quote(entry["q"])}" My guide said: "{self._quote(entry["text"])}"')
            else:
                lines.append(f'- My guide said: "{self._quote(entry["text"])}"')
        things = [memory.things[i] for i in concept["things"] if i in memory.things]
        guesses = [thing["guess"] for thing in things if thing.get("guess")]
        names = [self._quote(guess["name"]) for guess in guesses if guess.get("name")]
        lines += ["", "What the guide model guessed:",
                  f'- Its guess for the name was "{names[0]}".' if names else "- It made no guess."]
        described = []
        if "person" not in {fold(guessed) for guessed in names}:
            for guess in guesses:
                line = self._quote(guess.get("line") or "")
                if line and line not in described and not mentions_person(line):
                    described.append(line)
        if described:
            lines.append("- It described what it saw as: " + "; ".join(f'"{line}"' for line in described[:3]) + ".")
        first = min((thing["first_seen"] for thing in things), default=now)
        days = (datetime.fromtimestamp(now).date() - datetime.fromtimestamp(first).date()).days
        times = sum(thing["times_seen"] for thing in things)
        seconds = round(sum(thing.get("seconds", 0.0) for thing in things))
        lines += ["", "What I have seen:",
                  f"- First seen {'today' if days <= 0 else 'yesterday' if days == 1 else f'{days} days ago'}. "
                  f"Seen {times} time{'' if times == 1 else 's'}, for {seconds} seconds in all."]
        beside = [self._quote(other["name"]) for other in here if other is not concept][:3]
        if beside:
            lines.append("- In view at the same time: " + ", ".join(f'"{other}"' for other in beside) + ".")
        asked = self._asked(concept)[-8:]
        if asked:
            lines += ["", "Questions I have already asked (do not ask these again):"] + [f"- {self._quote(q)}" for q in asked]
        return "\n".join(lines)

    @classmethod
    def _told(cls, name: str, known: list[tuple[str, str]]) -> str:
        """All a thought may rest on, as plain text for the language model: the name, and what people said or answered,
        with their "I" and "my" already said back about the guide. Nothing he saw and nothing the guide model said."""
        name = cls._quote(name)
        lines = [f'Notes about "{name}"', "", "What my guide said:", f'- My guide named it "{name}".']
        for question, said in known:
            said = cls._quote(about_guide(said))
            lines.append(f'- I asked: "{cls._quote(question)}" My guide said: "{said}"' if question
                         else f'- My guide said: "{said}"')
        return "\n".join(lines)

    def _think_prompt(self, name: str, notes: str) -> str:
        def turn(role: str, text: str) -> str:
            return f"<|im_start|>{role}\n{text}<|im_end|>\n"

        prompt = turn("system", self.THINK_SYSTEM)
        for example, known, answer in self.THINK_EXAMPLES:
            prompt += turn("user", f"{self._told(example, known)}\n\n{self.THINK_ASK.format(name=example)}")
            prompt += turn("assistant", f"<think>\n\n</think>\n\n{answer}")
        return prompt + turn("user", f"{notes}\n\n{self.THINK_ASK.format(name=name)}") + "<|im_start|>assistant\n<think>\n\n</think>\n\n"

    # -- on its own thread ----------------------------------------------------
    def _prompt(self, name: str, notes: str) -> str:
        def turn(role: str, text: str) -> str:
            return f"<|im_start|>{role}\n{text}<|im_end|>\n"

        prompt = turn("system", self.SYSTEM)
        for example, example_notes, answer in self.EXAMPLES:
            prompt += turn("user", f"{example_notes}\n\n{self.ASK.format(name=example)}")
            prompt += turn("assistant", f"<think>\n\n</think>\n\n{answer}")
        # the empty <think> block tells this model to answer straight away, without its reasoning mode
        return prompt + turn("user", f"{notes}\n\n{self.ASK.format(name=name)}") + "<|im_start|>assistant\n<think>\n\n</think>\n\n"

    @staticmethod
    def _usable(question: str, asked: list[str], name: str) -> bool:
        """Turns away a question that mixes up who is who, or that he has all but asked before."""
        if not 8 <= len(question) <= 160 or slips(question):
            return False
        skip = FUNCTION_WORDS | set(re.findall(r"[a-z0-9']+", name.lower()))

        def words(text: str) -> set[str]:
            return set(re.findall(r"[a-z0-9']+", text.lower())) - skip

        new = words(question)
        if not new:
            return False
        for old in asked:                    # half or more of the words in common: the same question again
            before = words(old)
            if before and len(new & before) / len(new | before) >= 0.5:
                return False
        return True

    def _run(self):
        try:
            if hasattr(os, "add_dll_directory"):     # llama.cpp uses the graphics runtime files that came with torch
                os.add_dll_directory(str(Path(torch.__file__).parent / "lib"))
            from llama_cpp import Llama
            self.model = Llama(model_path=str(self.file), n_gpu_layers=-1 if torch.cuda.is_available() else 0,
                               n_ctx=4096, n_threads=4, verbose=False)
        except Exception as error:  # noqa: BLE001  whatever goes wrong, his eyes stay open
            self.state = "failed"
            self.mark("voice", state="failed")
            print(f"His inner voice could not be loaded ({type(error).__name__}: {error}). "
                  "He asks only his first question about each name and writes no thoughts.", flush=True)
            return
        self.state = "ready"
        print("His inner voice is ready.", flush=True)
        self.mark("voice", state="ready")
        while True:
            kind, *job = self.jobs.get()
            self.answers.put(self._write_thought(*job) if kind == "think" else
                             self._write_reply(*job) if kind == "talk" else self._write_question(*job))

    def _write_reply(self, page: dict, epoch: int) -> Said:
        """One try and no second one, as it was measured. An answer that is cut off or not in the form asked for is dropped."""
        reply = ""
        try:
            if self.log:
                print(f"mind: heard {page['say']!r} with notes {self._talk_notes(page)!r}", flush=True)
            with GPU_TURN:
                out = self.model.create_completion(
                    self._talk_prompt(page), max_tokens=110, temperature=0.0, top_p=0.95, min_p=0.0,
                    repeat_penalty=1.05, stop=["<|im_end|>", "<|im_start|>"])
            text = out["choices"][0]["text"].strip()
            found = re.fullmatch(r"ANSWER:\s*(\S[^\n]*)", text)
            usable = bool(found) and out["choices"][0]["finish_reason"] == "stop"
            if self.log:
                print(f"mind: answered {text!r} -> {'kept' if usable else 'dropped'}", flush=True)
            self.mark("wrote", what="reply", name="", text=text, kept=usable, why="" if usable else "cut" if found else "form")
            if usable:
                reply = found.group(1)
        except Exception as error:  # noqa: BLE001
            self._complain("could not write", error)
        return Said(page["say"], reply, epoch)

    def _write_question(self, concept_id: int, signature: str, name: str, notes: str, asked: list[str], epoch: int) -> Wondering:
        question = ""
        try:
            prompt = self._prompt(name, notes)
            if self.log:
                print(f"mind: notes about {name!r}: {notes!r}", flush=True)
            for attempt in range(MIND_TRIES):
                with GPU_TURN:
                    out = self.model.create_completion(
                        prompt, max_tokens=120, temperature=0.0 if attempt == 0 else 0.6, top_p=0.95, min_p=0.0,
                        repeat_penalty=1.05, stop=["<|im_end|>", "<|im_start|>"])
                text = out["choices"][0]["text"].strip()
                found = re.fullmatch(r"THOUGHT:\s*(\S[^\n]*)\nQUESTION:\s*(\S[^\n]*\?)", text)
                usable = bool(found) and self._usable(found.group(2), asked, name)
                if self.log:
                    print(f"mind: about {name!r}, try {attempt + 1}: {text!r} -> {'kept' if usable else 'dropped'}", flush=True)
                self.mark("wrote", what="question", name=name, text=text, kept=usable, attempt=attempt + 1,
                          why="" if usable else "form" if not found else "who" if slips(found.group(2)) else "again")
                if usable:
                    question = found.group(2)
                    break
        except Exception as error:  # noqa: BLE001
            self._complain("could not write", error)
        return Wondering(concept_id, signature, question, epoch, name)

    def _write_thought(self, concept_id: int, basis: str, name: str, notes: str, epoch: int) -> Thinking:
        """One try and no second one: only the model's first, steadiest answer was measured for what he keeps."""
        thought = ""
        try:
            if self.log:
                print(f"mind: told about {name!r}: {notes!r}", flush=True)
            with GPU_TURN:
                out = self.model.create_completion(
                    self._think_prompt(name, notes), max_tokens=80, temperature=0.0, top_p=0.95, min_p=0.0,
                    repeat_penalty=1.05, stop=["<|im_end|>", "<|im_start|>"])
            text = out["choices"][0]["text"].strip()
            found = re.fullmatch(r"THOUGHT:\s*(\S[^\n]*)", text)
            whole = out["choices"][0]["finish_reason"] == "stop"        # not a thought cut off at the length limit
            usable = bool(found) and whole and not slips(found.group(1))
            if self.log:
                print(f"mind: thought about {name!r}: {text!r} -> {'kept' if usable else 'dropped'}", flush=True)
            self.mark("wrote", what="thought", name=name, text=text, kept=usable,
                      why="" if usable else "form" if not found else "cut" if not whole else "who")
            if usable:
                thought = found.group(1)
        except Exception as error:  # noqa: BLE001
            self._complain("could not write", error)
        return Thinking(concept_id, basis, thought, epoch, name)


# ---------------------------------------------------------------------------
# His library
# ---------------------------------------------------------------------------
class Library:
    """Wikipedia as text, kept on this laptop. He looks a name up, reads the first lines of its page, and follows a
    word or two he meets there. Runs on its own thread and opens nothing but the files in the library folder."""

    REDIRECT = re.compile(r"\s*#\s*redirect\s*:?\s*\[\[\s*:?([^\]|#]+)", re.I)
    # a page that only lists the meanings of a word, or the people with a name
    MANY = re.compile(r"\{\{\s*(?:[^{}|]*disambig[^{}|]*|dab|disamb|hndis|geodis|numberdis|schooldis|roaddis|surname|"
                      r"given name)\s*(?:\|[^{}]*)?\}\}", re.I)
    PERSON = re.compile(r"\[\[\s*Category\s*:\s*(?:Living people|Possibly living people|\d{1,4}s? (?:BC )?births|"
                        r"\d{1,4}s? (?:BC )?deaths|Year of (?:birth|death) [^\]|]*)\s*(?:\|[^\]]*)?\]\]", re.I)
    NOT_TEXT = ("file:", "image:", "category:", "media:")
    DROP_TAGS = {"ref", "references", "table", "gallery", "math", "chem", "timeline", "imagemap", "score", "nowiki",
                 "pre", "code", "syntaxhighlight", "templatestyles"}
    HATNOTE = re.compile(r"\b(?:redirects? here|for other uses|this (?:article|page) is about|\(disambiguation\))|"
                         r"^[^.!?]*\bmay (?:also )?refer to", re.I)     # "… may also refer to" in a note's first sentence only
    SHORT = {"Mr", "Mrs", "Ms", "Dr", "St", "Mt", "Jr", "Sr", "vs", "etc", "e.g", "i.e", "c", "ca", "cf", "No", "approx",
             "U.S", "U.K", "Inc", "Ltd", "Co"}
    NUMBERED = {"no", "nos", "vol", "vols", "op", "pt", "pts"}      # short forms that stand before a number: "no. 406", "Vol. 2"
    HOLE = "￼"          # stands where a template was dropped from a sentence: a sentence with a gap is not kept
    # templates that only wrap words of the sentence, and which of their unnamed parts holds those words
    WORDS = {"ill": 0, "interlanguage link": 0, "lang": 1, "langx": 1, "transl": -1, "transliteration": -1,
             "nowrap": 0, "nobr": 0, "small": 0, "em": 0, "strong": 0, "abbr": 0}
    # templates that mark a doubt or a footnote: dropping them leaves no gap
    MARKS = {"citation needed", "cn", "fact", "sfn", "sfnp", "efn", "refn", "rp", "r", "clarify", "who", "when", "by whom",
             "which", "where", "vague", "dubious", "according to whom", "better source needed", "failed verification",
             "page needed", "full citation needed", "update inline"}

    def __init__(self, folder: Path | None, results: queue.Queue):
        self.folder, self.results = folder, results
        self.state = "loading" if folder else "none"     # then "ready", or "failed"
        self.jobs: queue.Queue = queue.Queue(maxsize=1)
        self.busy, self.busy_since, self.asked = False, 0.0, 0.0
        self.files: dict[str, Path] = {}
        self.pages = 0
        self.complained = False
        self.guide: Guide | None = None      # set when a guide model runs: a new name waits for its look at the thing
        if folder:
            threading.Thread(target=self._run, daemon=True).start()

    @staticmethod
    def find(folder: Path) -> Path | None:
        """The library folder, if the list of its titles has been built."""
        return folder if (folder / "titles.sqlite").is_file() else None

    # -- between two looks -----------------------------------------------------
    def wonder(self, memory: Memory, now: float, epoch: int, mind: Mind | None):
        """Picks the next thing to read, one at a time and not often: first a name a person gave him that he has not
        looked up, then a word he met on a page he has read."""
        try:
            self._wonder(memory, now, epoch, mind)
        except Exception as error:  # noqa: BLE001  whatever goes wrong here, his eyes stay open
            self._complain("could not choose what to read", error)

    def _wonder(self, memory: Memory, now: float, epoch: int, mind: Mind | None):
        if self.state != "ready" or now - self.asked < LIBRARY_REST or (self.busy and now - self.busy_since < 30):
            return
        self.busy = False
        job = own = None
        looks = self.guide is not None and self.guide.state in ("loading", "ready")     # a guide model is there to look
        with memory.lock:
            named = [concept for concept in memory.concepts.values() if not concept.get("guide_only")]
            for concept in named:
                called = fold(concept["name"])
                if (concept.get("read") or {}).get("for") == called:
                    continue                         # looked up already
                parts = [memory.things.get(thing, {}) for thing in concept["things"]]
                given = max((entry["t"] for entry in concept["told"] if entry.get("naming")), default=0.0)
                if looks and not any(part.get("asks") for part in parts) and now - given < LIBRARY_WAIT:
                    continue                         # the guide model has not had its look yet: it may see someone there
                guesses = {fold((part.get("guess") or {}).get("name") or "") for part in parts} - {""}
                if called in guesses:                # the guide model's own word for it: a word, not anyone's name
                    job = (concept["id"], concept["name"], "", epoch)
                elif any(guess in SOMEONE_WORDS or guess.startswith("human ") for guess in guesses):
                    own = (concept["id"], concept["name"], "name")
                elif any(set(guess.split()) & ANIMAL_WORDS for guess in guesses) and not set(called.split()) & ANIMAL_WORDS:
                    own = (concept["id"], concept["name"], "pet")
                else:
                    job = (concept["id"], concept["name"], "", epoch)
                break
            else:
                for concept in named:
                    read = concept.get("read") or {}
                    tried, links = read.get("tried", 0), read.get("links", [])
                    if "text" in read and len(read.get("met", [])) < LIBRARY_MET and tried < len(links):
                        job = (concept["id"], concept["name"], links[tried], epoch)
                        break
        if own:                                      # what someone, or an animal, is called is not a word to look up
            self.asked = now
            if memory.read(own[0], own[1], None, own[2], now) and mind:
                mind.mark("sought", name=own[1], why=own[2])
        elif job:
            try:
                self.jobs.put_nowait(job)
            except queue.Full:
                return
            self.busy, self.busy_since, self.asked = True, now, now

    def took(self, reading: Reading, memory: Memory, epoch: int, now: float, mind: Mind | None):
        """Takes in what the library thread found, between two looks."""
        self.busy = False
        if reading.epoch != epoch:
            return                           # looked up before he forgot everything
        page = reading.page
        try:
            if reading.word:
                if memory.met(reading.concept, reading.name, reading.word, page, now) and mind:
                    mind.mark("read", name=reading.word, title=page["title"], wiki=page["wiki"], text=page["text"],
                              **{"from": reading.name})
            elif memory.read(reading.concept, reading.name, page, reading.why or "none", now) and mind:
                if page:
                    mind.mark("read", name=reading.name, title=page["title"], wiki=page["wiki"], text=page["text"])
                else:
                    mind.mark("sought", name=reading.name, why=reading.why or "none")
        except Exception as error:  # noqa: BLE001
            self._complain("could not keep what he read", error)

    def _complain(self, what: str, error: Exception):
        if not self.complained:              # said once, not at every look
            self.complained = True
            print(f"His library {what} ({type(error).__name__}: {error}).", flush=True)

    # -- on its own thread ----------------------------------------------------
    def _run(self):
        try:
            import mwparserfromhell          # reads Wikipedia's own markup; it opens no connection
            self.parser = mwparserfromhell
            self.db = sqlite3.connect((self.folder / "titles.sqlite").resolve().as_uri() + "?mode=ro", uri=True,
                                      check_same_thread=False)
            for wiki, file, pages in self.db.execute("SELECT wiki, file, pages FROM wikis"):
                if wiki in LIBRARY_WIKIS and (self.folder / "wikipedia" / file).is_file():
                    self.files[wiki] = self.folder / "wikipedia" / file
                    self.pages += pages
            if not self.files:
                raise FileNotFoundError("the Wikipedia files are not beside the list of titles")
        except Exception as error:  # noqa: BLE001  whatever goes wrong, his eyes stay open
            self.state = "failed"
            print(f"His library could not be opened ({type(error).__name__}: {error}). He reads nothing.", flush=True)
            return
        self.state = "ready"
        print(f"His library is open: {self.pages:,} pages.", flush=True)
        while True:
            concept_id, name, word, epoch = self.jobs.get()
            page, why = None, "none"
            try:
                page, why = self.look_up(word or name)
            except Exception as error:  # noqa: BLE001
                self._complain("could not read a page", error)
            self.results.put(Reading(concept_id, name, word, page, why, epoch))

    def look_up(self, name: str) -> tuple[dict | None, str]:
        """The first lines of the page for a name, from the first Wikipedia that has one he can read.
        With no page, why not: "none", "many" (a list of meanings) or "person" (a page about someone)."""
        key = fold(name)
        # "a mug", "the window" and "Hira's mug" are looked up as "mug", "window" and "mug"
        bare = re.sub(r"^(?:(?:a|an|the|my|your|our|his|her|their|this|that)\s+|\S+['’]s\s+)+", "", key)
        keys = []
        for each in ([bare] if bare and bare != key else []) + [key]:
            keys += [each] + ([each[:-1]] if len(each) > 3 and each.endswith("s") else [])   # "mugs" is found under "mug"
        for wiki in LIBRARY_WIKIS:
            for candidate in keys if wiki in self.files else []:
                page, why = self._page(wiki, candidate, name if candidate == key else candidate)
                if page or why in ("many", "person"):
                    return page, why
        return None, "none"

    def _page(self, wiki: str, key: str, name: str) -> tuple[dict | None, str]:
        def first_upper(text: str) -> str:
            return text[:1].upper() + text[1:]

        find = "SELECT title, at FROM titles WHERE key = ? AND wiki = ? ORDER BY title = ? DESC"
        row = self.db.execute(find, (key, wiki, first_upper(" ".join(name.split())))).fetchone()
        text = None
        for _ in range(4):                   # a page may only point on to another one
            if row is None:
                return None, "none"
            title, at = row
            text = self._wikitext(wiki, at, title)
            onward = self.REDIRECT.match(text or "")
            if not onward:
                break
            target = " ".join(onward.group(1).replace("_", " ").split())
            row = self.db.execute(find, (fold(target), wiki, first_upper(target))).fetchone()
        else:
            return None, "none"
        if not text:
            return None, "none"
        if self.MANY.search(text):
            return None, "many"
        if self.PERSON.search(text):
            return None, "person"
        lead, links = self._lead(text)
        if not lead:
            return None, "none"
        links = [link for link in links if fold(link) not in (fold(title), key)]
        return {"title": title, "wiki": wiki, "text": lead, "links": links}, ""

    def _wikitext(self, wiki: str, at: int, title: str) -> str | None:
        """The markup of one page. The file is many small packed pieces; only the piece that holds the page is unpacked."""
        with open(self.files[wiki], "rb") as file:
            file.seek(at)
            unpack, parts = bz2.BZ2Decompressor(), []
            while not unpack.eof:
                block = file.read(1 << 18)
                if not block:
                    break
                parts.append(unpack.decompress(block))
        pages = b"".join(parts).decode("utf-8", "replace")
        start = pages.find(f"<title>{escape(title, {chr(34): '&quot;'})}</title>")
        if start < 0:
            return None
        end = pages.find("</page>", start)
        found = re.search(r"<text[^>]*>(.*?)</text>", pages[start:end if end > 0 else len(pages)], re.S)
        return html.unescape(found.group(1)) if found else None

    def _lead(self, markup: str) -> tuple[str, list[str]]:
        """The first sentences of a page as plain text, and the pages those sentences link to."""
        head = re.split(r"\n==+[^=\n]+==+[ \t]*\n", markup, maxsplit=1)[0][:20000]
        code = self.parser.parse(head)
        for template in reversed(list(code.ifilter_templates(recursive=True))):     # the innermost first
            name = " ".join(str(template.name).replace("_", " ").split()).lower()
            parts = [str(param.value).strip() for param in template.params if not param.showkey]
            put = self.HOLE                  # words went missing here, unless it is one of the kinds below
            if name in self.WORDS and parts:
                at = self.WORDS[name]
                put = (parts[at] if -len(parts) <= at < len(parts) else "") or self.HOLE
            elif name in self.MARKS:
                put = ""
            try:
                if put:
                    code.replace(template, put)
                else:
                    code.remove(template)
            except ValueError:
                pass                         # it went with something it was inside of
        drop = list(code.ifilter_comments(recursive=True))
        drop += [tag for tag in code.ifilter_tags(recursive=True) if str(tag.tag).strip().lower() in self.DROP_TAGS]
        drop += [link for link in code.ifilter_wikilinks(recursive=True)
                 if fold(str(link.title)).lstrip(": ").startswith(self.NOT_TEXT)]
        for node in drop:
            try:
                code.remove(node)
            except ValueError:
                pass                         # it went with something it was inside of
        # What is left, line by line. A line set in from the margin or starting a list is a note or a list, not the
        # text; a blank line ends a paragraph, and a line break inside one is only a space.
        left, lines = str(code).split("\n"), []
        for at, line in enumerate(left):
            if line.startswith((":", ";", "*", "#")):
                continue
            if self.HOLE in line and not line.replace(self.HOLE, "").strip():
                line = ""                    # only templates stood on this line: a box or a note, not text
            if line.rstrip().endswith(":"):  # a list follows: a few short items are read on as the end of the sentence
                items = []
                for item in left[at + 1:]:
                    if not item.startswith(("*", "#")):
                        break
                    items.append(item.lstrip("*# ").strip())
                if 2 <= len(items) <= 12 and all(0 < len(item) <= 60 and not re.search(r"[.!?:]", item) for item in items):
                    line = line.rstrip() + " " + ", ".join(items) + "."
            lines.append(line)
        lead, piece = "", None
        for para in re.split(r"\n[ \t]*\n", "\n".join(lines)):
            para = " ".join(para.split()).lstrip(self.HOLE + " ")       # a template before the first word is a note or a box
            if not para or re.fullmatch(r"''(?!').*(?<!')''", para):    # a note in slanted letters above the text
                continue
            piece = self.parser.parse(para)
            plain = self._tidy(piece.strip_code(normalize=True, collapse=True))
            if len(plain) >= 40 and plain[0].isalnum() and not self.HATNOTE.search(plain[:200]):
                lead = self._first(plain)    # the first paragraph says what the thing is: a later one is not read in its place
                break
        if not lead:
            return "", []
        links, met = [], []
        for link in piece.ifilter_wikilinks(recursive=True):
            title = " ".join(str(link.title).replace("_", " ").split()).lstrip(": ")
            shown = str(link.text.strip_code()) if link.text is not None else title
            links.append((title, " ".join(shown.split())))
        for title, shown in links:
            if not title or ":" in title or "#" in title or re.fullmatch(r"[\d\s,–-]+", title):
                continue
            if shown and shown in lead and fold(title) not in {fold(other) for other in met}:
                met.append(title)
        return lead, met[:LIBRARY_LINKS]

    @staticmethod
    def _tidy(para: str) -> str:
        para = re.sub(r"'{2,}", "", para)                    # slanted or bold marks left around nothing
        para = re.sub(r"(?<=[.!?])￼", "", para)         # a footnote mark right after a full stop leaves no gap
        while re.search(r"\([^()]*￼[^()]*\)", para):    # brackets with a gap inside go whole
            para = re.sub(r"\([^()]*￼[^()]*\)", "", para)
        para = re.sub(r"\(\s*[,;:–-]*\s*\)", "", para)       # brackets left empty where a template stood
        para = re.sub(r"\(\s*[,;]\s*", "(", para)
        para = re.sub(r"\s+([,.;:!?)])", r"\1", para)
        return " ".join(re.sub(r"\(\s+", "(", para).split())

    @classmethod
    def _first(cls, para: str) -> str:
        """The first two whole sentences, or the first alone if it is already long. "" if no sentence ends in it:
        what trails off without a full stop (the start of a list, say) is left out."""
        ends, whole = [], len(para.rstrip())
        for found in re.finditer(r"[.!?][\"'”’)\]]*(?=\s+[A-Z0-9\"“‘(]|\s*$)", para):
            before = re.search(r"([\w.]+)\.[\"'”’)\]]*$", para[:found.end()])
            if before and found.end() < whole and (len(before.group(1)) == 1 or before.group(1) in cls.SHORT or
                                                   (("." in before.group(1) or before.group(1).lower() in cls.NUMBERED)
                                                    and re.match(r"\s+\d", para[found.end():]))):
                continue                     # "St." or "J." does not end a sentence, nor "A.D." before "79", nor "no." or "Vol." before a figure
            depth = para[:found.end()].count("(") - para[:found.end()].count(")")
            if depth > 0 and found.end() < whole:
                for mark in para[found.end():]:
                    depth += (mark == "(") - (mark == ")")
                    if depth == 0:
                        break
                if depth == 0:
                    continue                 # nor a full stop inside brackets that are closed further on: "(Pub. L. 87–30, 75 Stat. 65)"
            ends.append(found.end())
            if len(ends) >= 2 or found.end() >= 160:
                break
        if not ends or cls.HOLE in para[:ends[0]]:
            return ""                        # no whole sentence, or words are missing from the first one
        lead = para[:ends[-1] if cls.HOLE not in para[:ends[-1]] else ends[0]].strip()
        if len(lead) > LIBRARY_LETTERS:
            lead = lead[:LIBRARY_LETTERS].rsplit(" ", 1)[0].rstrip(",;:") + " …"
        return lead


# ---------------------------------------------------------------------------
# Camera
# ---------------------------------------------------------------------------
class Camera:
    """Reads the camera on its own thread and always holds the newest frame."""

    def __init__(self, index: int):
        self.cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*"MJPG"))
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_W)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_H)
        self.frame, self.count = None, 0
        self.fresh = threading.Condition()
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        while self.running:
            ok, frame = self.cap.read()
            if not ok or frame is None:
                time.sleep(0.2)
                continue
            with self.fresh:
                self.frame, self.count = frame, self.count + 1
                self.fresh.notify_all()

    def newest(self, after: int, timeout: float = 1.0):
        """Waits for a frame newer than number `after`. Returns (frame or None, its number)."""
        with self.fresh:
            if self.count <= after:
                self.fresh.wait(timeout)
            if self.count <= after:
                return None, after
            return self.frame, self.count

    def close(self):
        self.running = False
        self.thread.join(timeout=2)
        self.cap.release()


class Pictures:
    """Shows him a folder of pictures instead of the camera, each for a while."""

    def __init__(self, folder: Path, seconds_each: float = 15.0):
        self.files = sorted(p for p in folder.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
        if not self.files:
            raise SystemExit(f"No pictures found in {folder}")
        self.seconds_each, self.started = seconds_each, time.time()
        self.shown, self.frame = -1, None

    def newest(self, after: int, timeout: float = 1.0):
        time.sleep(0.1)                                   # ten looks a second
        index = int((time.time() - self.started) / self.seconds_each) % len(self.files)
        if index != self.shown:
            picture = cv2.imread(str(self.files[index]))
            if picture is not None:                       # fill the camera's shape, cropping the overflow
                scale = max(CAMERA_W / picture.shape[1], CAMERA_H / picture.shape[0])
                picture = cv2.resize(picture, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
                top, left = (picture.shape[0] - CAMERA_H) // 2, (picture.shape[1] - CAMERA_W) // 2
                self.frame = picture[top:top + CAMERA_H, left:left + CAMERA_W]
            self.shown = index
        return self.frame, after + 1

    def close(self):
        pass


# ---------------------------------------------------------------------------
# The viewer page: served to this machine only
# ---------------------------------------------------------------------------
@dataclass
class Telling:
    """Something a guide typed on the viewer page, waiting to be taken in between two looks."""
    thing: int
    name: str
    note: str
    by: str
    done: threading.Event = field(default_factory=threading.Event)
    ok: bool = False
    source: str = "person"       # "guide" when the guide model is the one speaking; never set from the page
    guess: str = ""
    sure: float = 0.0
    epoch: int = 0
    home: bool | None = None     # the mark that keeps it on this laptop, if the person has just changed it


@dataclass
class Wondering:
    """A question his inner voice wrote (or "" if it found none), waiting to be taken in between two looks."""
    concept: int
    signature: str
    question: str
    epoch: int
    name: str = ""


@dataclass
class Thinking:
    """A thought his inner voice wrote about a name (or "" if it wrote none he can keep), waiting to be taken in."""
    concept: int
    basis: str
    thought: str
    epoch: int
    name: str = ""


@dataclass
class Saying:
    """Something a guide typed to him on the viewer page, waiting to be taken in between two looks."""
    text: str
    by: str
    done: threading.Event = field(default_factory=threading.Event)
    ok: bool = False


@dataclass
class Said:
    """His answer to something a guide said to him (or "" if he wrote none he can keep), waiting to be taken in."""
    heard: str
    reply: str
    epoch: int


@dataclass
class Reading:
    """What his library held under a name, or under a word he met on that name's page, waiting to be taken in."""
    concept: int
    name: str
    word: str               # "" when it is the name itself that was looked up
    page: dict | None
    why: str                # with no page: "none", "many" meanings, or a page about a "person"
    epoch: int


@dataclass
class Unread:
    """A guide says on the viewer page that what he read under a name is not about the thing."""
    concept: int
    done: threading.Event = field(default_factory=threading.Event)
    ok: bool = False


@dataclass
class Answer:
    """A guide's answer to the question waiting about a name, typed on the viewer page. No text sets it aside."""
    concept: int
    text: str
    by: str
    done: threading.Event = field(default_factory=threading.Event)
    ok: bool = False
    home: bool | None = None


@dataclass
class Switching:
    """On the viewer page a guide switches his reflections on or off, marks a name to stay on this laptop (or takes the
    mark off), or removes a reflection. One of the three at a time."""
    on: bool | None = None
    concept: int = 0
    home: bool | None = None
    remove: bool = False
    done: threading.Event = field(default_factory=threading.Event)
    ok: bool = False


def yes_or_no(said: dict, word: str) -> bool | None:
    """Only a real yes or no from the page counts, not "off", 0 or 1."""
    return said[word] if isinstance(said.get(word), bool) else None


class Hub:
    """Hands the newest look to every open viewer page, and what guides say back to him."""

    def __init__(self):
        self.fresh = threading.Condition()
        self.number, self.message = 0, "{}"
        self.memory: Memory | None = None
        self.looker: Looker | None = None
        self.mind: Mind | None = None
        self.reflector: reflect.Reflector | None = None
        self.told: queue.Queue[Telling] = queue.Queue()
        self.forget_requested = False

    def publish(self, payload: dict, frame: np.ndarray | None = None):
        if frame is not None:
            small = cv2.resize(frame, (VIEW_W, VIEW_H), interpolation=cv2.INTER_AREA)
            ok, jpg = cv2.imencode(".jpg", small, [cv2.IMWRITE_JPEG_QUALITY, 80])
            if ok:
                payload["jpg"] = base64.b64encode(jpg.tobytes()).decode("ascii")
        message = json.dumps(payload, separators=(",", ":"))
        with self.fresh:
            self.number, self.message = self.number + 1, message
            self.fresh.notify_all()


def make_handler(hub: Hub, port: int):
    allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
    allowed_origins = {f"http://{host}" for host in allowed_hosts}

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args):
            pass

        def _local(self) -> bool:
            # Refuses pages on other sites that try to reach the camera through this address.
            if self.headers.get("Host", "") not in allowed_hosts:
                return False
            origin = self.headers.get("Origin")
            return origin is None or origin in allowed_origins

        def _send(self, code: int, kind: str, body: bytes):
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            if code >= 400:
                self.close_connection = True
                self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if not self._local():
                return self._send(403, "text/plain", b"This page only answers on this computer.")
            url = urlsplit(self.path)
            path = url.path
            if path == "/":
                return self._send(200, "text/html; charset=utf-8", (ROOT / "viewer.html").read_bytes())
            if path == "/stream":
                return self._stream()
            if path == "/memory":
                text = hub.memory.snapshot() if hub.memory else '{"version": 0, "things": [], "concepts": [], "diary": []}'
                return self._send(200, "application/json", text.encode())
            if path == "/mind":                    # what his inner voice is doing, and the lines since the one given
                try:
                    after = int(parse_qs(url.query).get("after", ["0"])[0])
                except ValueError:
                    after = 0
                seen = hub.mind.view(hub.memory, time.time(), after) if hub.mind else {"state": "off", "lines": [], "last": 0}
                if hub.reflector and hub.memory:
                    seen["reflect"] = hub.reflector.view(hub.memory, time.time())
                return self._send(200, "application/json", json.dumps(seen).encode())
            if path == "/reflect" and hub.reflector and hub.memory:      # what would go out, and what did
                return self._send(200, "application/json", json.dumps(hub.reflector.page(hub.memory)).encode())
            if path == "/at":                      # which thing is at this point of the view?
                try:
                    query = parse_qs(url.query)
                    x, y = float(query["x"][0]), float(query["y"][0])
                except (KeyError, IndexError, ValueError):
                    return self._send(400, "text/plain", b"Needs x and y.")
                if not (0 <= x <= 1 and 0 <= y <= 1):
                    return self._send(400, "text/plain", b"x and y run from 0 to 1.")
                found = hub.looker.thing_at(x, y) if hub.looker else {"thing": None, "new": False}
                return self._send(200, "application/json", json.dumps(found).encode())
            if path.startswith("/thumb/"):
                name = path[len("/thumb/"):]
                if name.isdigit() and hub.memory:
                    file = hub.memory.folder / "thumbs" / f"{name}.jpg"
                    if file.exists():
                        return self._send(200, "image/jpeg", file.read_bytes())
            return self._send(404, "text/plain", b"Not here.")

        def do_POST(self):
            if not self._local() or self.headers.get("Origin") not in allowed_origins:
                return self._send(403, "text/plain", b"This page only answers on this computer.")
            if self.path == "/forget":
                hub.forget_requested = True
                return self._send(200, "application/json", b"{}")
            if self.path == "/say" and not TALK:
                return self._send(403, "text/plain", b"Talking with him is switched off.")
            # a guide names a thing, answers a question of his, talks to him, says a page he read is about something else,
            # or decides about his reflections: this is the one address that can let text leave this laptop
            if self.path in ("/tell", "/answer", "/say", "/unread", "/reflect"):
                try:
                    length = int(self.headers.get("Content-Length", ""))
                except ValueError:
                    length = 0
                if not 0 < length <= 4096:
                    return self._send(400, "text/plain", b"Too long, or nothing said.")
                try:
                    said = json.loads(self.rfile.read(length))
                    if self.path == "/tell":
                        telling = Telling(int(said["thing"]), str(said.get("name") or ""),
                                          str(said.get("note") or ""), str(said.get("by") or ""), home=yes_or_no(said, "home"))
                    elif self.path == "/say":
                        telling = Saying(str(said.get("text") or ""), str(said.get("by") or ""))
                    elif self.path == "/unread":
                        telling = Unread(int(said["concept"]))
                    elif self.path == "/reflect":
                        telling = Switching(yes_or_no(said, "on"), int(said.get("concept") or 0), yes_or_no(said, "home"),
                                            yes_or_no(said, "remove") is True)
                        if (telling.on is not None) + (telling.home is not None) + telling.remove != 1:
                            raise ValueError("one wish at a time")
                    else:
                        telling = Answer(int(said["concept"]), str(said.get("text") or ""), str(said.get("by") or ""),
                                         home=yes_or_no(said, "home"))
                except (ValueError, KeyError, TypeError, AttributeError):
                    return self._send(400, "text/plain", b"Could not read that.")
                hub.told.put(telling)              # taken in by the looking loop, between two looks
                telling.done.wait(3.0)
                return self._send(200, "application/json", json.dumps({"ok": telling.ok}).encode())
            return self._send(404, "text/plain", b"Not here.")

        def _stream(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "close")
            self.end_headers()
            sent = 0
            try:
                while True:
                    with hub.fresh:
                        if hub.number == sent:
                            hub.fresh.wait(1.0)
                        number, message = hub.number, hub.message
                    if number == sent:
                        self.wfile.write(b": still here\n\n")
                    else:
                        sent = number
                        self.wfile.write(b"data: " + message.encode() + b"\n\n")
                    self.wfile.flush()
            except (ConnectionError, OSError):
                pass
            self.close_connection = True

    return Handler


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------
class PageServer(ThreadingHTTPServer):
    """The page server. As it comes, Windows lets a second copy of him start on the same address without a word, and the
    copy that is closed last then writes its memory over the other's. This way the second one is refused."""
    allow_reuse_address = False


def main():
    parser = argparse.ArgumentParser(description="He looks through the camera and tags what is new and what is known.")
    parser.add_argument("--camera", type=int, default=0, help="which camera to use (0 is the laptop's own)")
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument("--open", action="store_true", help="open the viewer page in your browser")
    parser.add_argument("--seconds", type=float, default=0, help="close his eyes again after this many seconds")
    parser.add_argument("--memory", type=Path, default=MEMORY_DIR, help="folder that holds what he has seen")
    parser.add_argument("--pictures", type=Path, help="show him a folder of pictures instead of the camera")
    parser.add_argument("--no-guide", action="store_true", help="do not load the guide model: he asks only you")
    parser.add_argument("--guide-log", action="store_true", help="print every answer the guide model gives")
    parser.add_argument("--no-mind", action="store_true", help="he asks no questions and writes no thoughts about the things you have named")
    parser.add_argument("--mind-log", action="store_true", help="print everything the language model writes")
    parser.add_argument("--no-network", action="store_true", help="he keeps no network of what he expects, and notices no changes")
    parser.add_argument("--library", type=Path, default=LIBRARY_DIR, help="folder that holds his library")
    parser.add_argument("--no-library", action="store_true", help="he looks nothing up in his library")
    parser.add_argument("--no-reflect", action="store_true", help="he never reflects online, whatever the switch on the page says")
    args = parser.parse_args()

    hub = Hub()
    try:
        server = PageServer((HOST, args.port), make_handler(hub, args.port))
    except OSError:
        raise SystemExit(f"Port {args.port} is already in use. Are his eyes already open in another window?")
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    address = f"http://{HOST}:{args.port}"
    print(f"Viewer page: {address}", flush=True)
    if args.open:
        webbrowser.open(address)

    hub.publish({"state": "waking"})
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    where = torch.cuda.get_device_name(0) if device.type == "cuda" else "the processor (slow)"
    print(f"Opening his eyes on {where} ...", flush=True)
    eye = Eye(device)
    memory = Memory(device, args.memory, eye.dim)
    hub.memory = memory
    looker = Looker(eye, memory)
    hub.looker = looker
    camera = Pictures(args.pictures) if args.pictures else Camera(args.camera)
    memory.note("opened_eyes")
    print(f"He is looking, and already knows {len(memory.things)} things. Press Ctrl+C to close his eyes.", flush=True)
    guide_folder = None if args.no_guide else Guide.find(Path(os.environ["HF_HOME"]))
    if guide_folder:
        print("Loading the guide model in the background. Until it is ready he asks you.", flush=True)
        looker.guide = Guide(guide_folder, device, hub.told, args.guide_log)
    elif not args.no_guide:
        print("There is no guide model in the models folder, so he asks you what things are.", flush=True)
    if not args.no_mind:
        mind_file = Mind.find(Path(os.environ["HF_HOME"]))
        if mind_file:
            print("Loading his inner voice in the background.", flush=True)
        else:
            print("There is no language model in the models folder, so he asks only his first question about each name "
                  "and writes no thoughts.", flush=True)
        looker.mind = hub.mind = Mind(mind_file, hub.told, args.mind_log)
        looker.mind.recall(memory)
    if not args.no_network:
        looker.noticer = Noticer(memory)
        if not looker.noticer.shut:
            print(f"His own network has {len(looker.noticer.net.cells)} cells.", flush=True)
    library_folder = None if args.no_library else Library.find(args.library)
    if library_folder:
        print("Opening his library in the background.", flush=True)
    elif not args.no_library:
        print("He has no library yet. Run library\\fetch_wikipedia.bat and then library\\build_library.py to give him one.", flush=True)
    library = Library(library_folder, hub.told)
    library.guide = looker.guide
    if looker.mind:
        looker.mind.library = library
    reflector = None
    if looker.mind and not args.no_reflect:
        reflector = hub.reflector = reflect.Reflector(hub.told)
        if memory.reflects:
            print(f"His reflections are switched on: what you tell him about a thing goes to {reflect.SITE} as text. "
                  "You can switch them off on the viewer page.", flush=True)

    started, seen = time.time(), 0
    try:
        while not args.seconds or time.time() - started < args.seconds:
            frame, seen = camera.newest(seen)
            if hub.forget_requested:
                hub.forget_requested = False
                memory.forget()
                looker.reset()
                if looker.mind:
                    looker.mind.reset()
                if looker.noticer:
                    looker.noticer.reset()
                if reflector:
                    reflector.reset()
                memory.note("forgot_everything")
            while not hub.told.empty():
                telling = hub.told.get_nowait()
                if isinstance(telling, (Wondering, Thinking, Said)):    # a question, a thought or an answer his inner voice wrote
                    if looker.mind:
                        looker.mind.took(telling, memory, looker.epoch, time.time())
                    continue
                if isinstance(telling, reflect.Reflected):      # what came back from ollama.com
                    if reflector:
                        reflector.took(telling, memory, looker.epoch, time.time(), looker.mind)
                    continue
                if isinstance(telling, Switching):      # a guide decides about his reflections
                    telling.ok = bool(reflector) and reflector.told(telling, memory, time.time(), looker.mind)
                    telling.done.set()
                    continue
                if isinstance(telling, Reading):        # what his library held under a name
                    library.took(telling, memory, looker.epoch, time.time(), looker.mind)
                    continue
                if isinstance(telling, Saying):         # a guide talks to him
                    telling.ok = bool(looker.mind) and looker.mind.hear(telling, memory, time.time())
                    telling.done.set()
                    continue
                if isinstance(telling, Unread):         # a guide says the page he read is about something else
                    name = memory.unread(telling.concept, time.time())
                    telling.ok = bool(name)
                    if name and looker.mind:
                        looker.mind.mark("sought", name=name, why="wrong")
                    telling.done.set()
                    continue
                if isinstance(telling, Answer):         # a guide answers a question of his, or sets it aside
                    telling.ok = memory.answer(telling.concept, telling.text, telling.by, time.time(), telling.home)
                elif telling.source == "guide":         # the guide model's answer to "what is this?"
                    looker.waiting.pop(telling.thing, None)
                    if telling.epoch == looker.epoch:   # not an answer from before he forgot everything
                        memory.guided(telling.thing, telling.name, telling.guess, telling.note, telling.sure, time.time())
                else:
                    telling.ok = memory.tell(telling.thing, telling.name, telling.note, telling.by, time.time(), home=telling.home)
                telling.done.set()
            if looker.mind:                             # he answers what was said to him even when he sees nothing
                looker.mind.tick(memory, time.time(), looker.epoch)
            library.wonder(memory, time.time(), looker.epoch, looker.mind)
            if reflector:
                reflector.wonder(memory, time.time(), looker.epoch, looker.mind)
            if frame is None:
                hub.publish({"state": "no_camera"})
            elif frame.mean() < 6:
                hub.publish({"state": "dark"}, frame)
            else:
                hub.publish(looker.step(frame, time.time()), frame)
            memory.save_if_due()
    except KeyboardInterrupt:
        pass
    finally:
        camera.close()
        memory.note("closed_eyes")
        kept = memory.save_at_last()
        if looker.noticer:                   # last, because it takes a moment: his memory is safe by now
            looker.noticer.close(memory)
        hub.publish({"state": "closed"})
        server.shutdown()
        if kept:
            print("His eyes are closed. What he has seen is kept in the memory folder.", flush=True)
        else:
            print(f"His eyes are closed, but not everything could be written down: {memory.trouble}. "
                  "What he took in since the last save that went through may be missing.", flush=True)


if __name__ == "__main__":
    main()
