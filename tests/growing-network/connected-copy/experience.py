"""His own small network: what he has come to expect, learned from what he has seen.

It grows a cell for every lasting thing. Links between the cells, and from the time of day, say how strongly he expects
each thing given what else is in view. He corrects the links when he was wrong, goes through old moments again when he
"sleeps" so that a new day does not wipe out the older ones, and is surprised when something he strongly expects is
missing, has moved, or is there when it hardly ever is.

Everything runs on the processor with numpy. Nothing here uses the network, a camera or a language model.
"""
from __future__ import annotations

import json
import math
import os
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

import numpy as np

MOMENT = 60.0            # seconds between two moments he keeps
FIELDS_X, FIELDS_Y = 4, 3    # the view is cut into this many fields, for where a thing usually is
FIELDS = FIELDS_X * FIELDS_Y
LATELY = 3               # a thing seen in any of the last 3 moments counts as there: things flicker in and out
PARTS = 12               # parts of the day, two hours each, that shade into one another
TIMES = PARTS + 1        # and one more cell for the weekend
KEEP_DAYS = 60           # moments of this many days are kept
PER_DAY = 60             # and at most this many of each day, spread evenly, once the day is over
HALF_LIFE = 8.0          # a day this many (open) days back counts half as much as today
DAYS_KNOWN = 3           # he expects nothing of a thing he has not seen on this many different days
STRONG = 0.80            # expected at least this strongly, and not there: missing, if what he has witnessed bears it out
FADING = 0.50            # while it is away he goes on waiting for it as long as he expects it this strongly
HARDLY = 0.30            # expected at most this strongly, and there: odd, if what he has witnessed bears it out
SLOTS = 96               # quarters of an hour, for what he has witnessed ...
NEAR = 1                 # ... and this many before and after count with each: things are early or late now and then
WITNESS = 4              # he has to have looked at that time on this many days (or seen the other thing on this many)
WITNESS_DAYS = 30        # of the last open days
ALWAYS = 0.80            # there on this share of the days, one doubtful day added: always there at that time
STEADY = 0.95            # and on those days there in this share of the moments: it does not come and go
EXCEPTION = 0.05         # there on no more of the days than this: never there at that time
HABIT = 0.70             # there on this share of the days at the time that is most its own: it has a time of its own
COMPANY = 0.985          # there in this share of the moments in which the other thing was: they go together
TOGETHER = 6             # if he has seen both on at least this many days
UNBORN = 0.05            # how much the moments from before he knew a thing count, as moments without it
STRIKING = 3.0           # what surprised him counts this many times when he sleeps on it
LASTS = 5                # moments that something has to be odd or moved, or everything gone, before he says so
WAIT = 10                # moments that one thing has to be away: things drop out of sight for a while and come back
COVERED = 30             # he waits this long when several things at one spot go together (something stands in front) ...
AT_ONCE = 2              # moments apart in which things go together
SLIPS = 1.0              # ... or when the thing slips out of his sight and comes back this often on an average day
MOST = 0.7               # when this share of what he expects is gone, everything is different
REST = 5                 # moments between two surprises
PASSING = 20             # seen in fewer moments than this, it may have been nothing
LET_GO = {1: 3, 2: 10}   # then it is let go after 3 open days without it, if he saw it on two days after 10
LET_GO_SEEN = {1: 12, 2: 20}    # a thing he has seen for longer than that
LET_GO_LATER = 40        # and any thing seen on three days or more
MOST_CELLS = 400         # more than this he does not keep: those seen in the fewest moments go first


@dataclass
class Cell:
    id: int
    key: str
    born: float
    days: int = 0            # on how many different days he has seen it
    last_day: int = -1       # the last of them
    seen: int = 0            # in how many moments
    told_day: int = -1       # the day he was last surprised by it
    place: list = field(default_factory=lambda: [0.0] * FIELDS)     # in days: where it was, newer days counting more
    today: list = field(default_factory=lambda: [0.0] * FIELDS)     # in moments, since he last slept
    home: int = -1           # the field it was in for most of the last day he saw it
    slipped: float = 0.0     # how many times it was away although he expected it, and came back: newer days counting more
    slipped_days: float = 0.0    # over this many days, counted the same way
    slipped_today: int = 0


@dataclass
class Surprise:
    kind: str                # "missing", "moved", "odd", or "everything"
    key: str                 # whose cell, "" for everything
    t: float
    expected: float
    because: list            # keys of the cells whose links made him expect it, strongest first
    was: int = -1            # the field it usually is in, and where it is now
    now: int = -1


def day_of(t: float) -> int:
    return datetime.fromtimestamp(t).toordinal()


def slot_of(t: float) -> int:
    d = datetime.fromtimestamp(t)
    return (d.hour * 60 + d.minute) * SLOTS // 1440


def time_cells(t: float) -> np.ndarray:
    d = datetime.fromtimestamp(t)
    at = (d.hour + d.minute / 60) / (24 / PARTS) - 0.5
    out = np.zeros(TIMES, np.float32)
    low = math.floor(at)
    out[low % PARTS] = 1 - (at - low)
    out[(low + 1) % PARTS] = at - low
    out[PARTS] = float(d.weekday() >= 5)
    return out


def apart(a: int, b: int) -> int:
    return max(abs(a % FIELDS_X - b % FIELDS_X), abs(a // FIELDS_X - b // FIELDS_X))


def squash(z):
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))


class Experience:
    def __init__(self):
        self.cells: list[Cell] = []
        self.at: dict[str, int] = {}             # key -> row
        self.next_id = 1
        self.W = np.zeros((0, 0), np.float32)    # W[i, j]: how much seeing j makes him expect i
        self.T = np.zeros((0, TIMES), np.float32)
        self.b = np.zeros(0, np.float32)
        self.moments: deque = deque()            # (time, day, ids there lately, ids he could not tell)
        self.days: list[int] = []                # the days he had his eyes open
        self.struck: dict[int, list] = {}        # cell id -> the days it surprised him
        self.always: dict[int, set] = {}         # what he has witnessed, by cell id: quarters of an hour it is always there,
        self.never: dict[int, set] = {}          # never there though he looked,
        self.habit: dict[int, float] = {}        # on what share of the days it is there at the time most its own,
        self.company: dict[int, set] = {}        # and the things it is always there with
        self.awake()

    # -- cells ----------------------------------------------------------------
    def awake(self):
        """He opens his eyes: what he saw a moment before is no longer 'lately'."""
        self.recent: deque = deque(maxlen=LATELY)
        self.away: dict[int, int] = {}           # cell id -> moments missing in a row
        self.there: dict[int, int] = {}          # cell id -> moments odd in a row
        self.shifted: dict[int, int] = {}        # cell id -> moments far from its place in a row
        self.rest = 0
        self.first = True

    def _grow(self, key: str, now: float) -> int:
        n = len(self.cells)
        self.cells.append(Cell(self.next_id, key, now))
        self.next_id += 1
        self.at[key] = n
        self.W = np.pad(self.W, ((0, 1), (0, 1)))
        self.T = np.pad(self.T, ((0, 1), (0, 0)))
        self.b = np.pad(self.b, (0, 1))
        return n

    def _remove(self, rows: list[int]):
        keep = [i for i in range(len(self.cells)) if i not in set(rows)]
        self.cells = [self.cells[i] for i in keep]
        self.W, self.T, self.b = self.W[np.ix_(keep, keep)], self.T[keep], self.b[keep]
        self.at = {cell.key: i for i, cell in enumerate(self.cells)}

    def drop(self, key: str):
        """The thing is no longer his to expect: its cell and its links go, also from old moments."""
        if key in self.at:
            gone = self.cells[self.at[key]].id
            self._remove([self.at[key]])
            self.moments = deque((t, d, [i for i in ids if i != gone], [i for i in dim if i != gone])
                                 for t, d, ids, dim in self.moments)

    def join(self, key: str, into: str):
        """Two cells turn out to be one thing (they were given the same name), or a thing gets another key."""
        if key not in self.at or key == into:
            return
        a = self.cells[self.at[key]]
        if into not in self.at:
            a.key = into
            self.at[into] = self.at.pop(key)
            return
        b = self.cells[self.at[into]]
        moments = deque()
        for t, d, ids, dim in self.moments:
            if a.id in ids:
                ids = [i for i in ids if i != a.id] + ([] if b.id in ids else [b.id])
            dim = [i for i in dim if i != a.id and i not in ids]
            moments.append((t, d, ids, dim))
        self.moments = moments
        b.born, b.days, b.seen = min(a.born, b.born), max(a.days, b.days), max(a.seen, b.seen)
        b.last_day = max(a.last_day, b.last_day)
        b.place = [x + y for x, y in zip(a.place, b.place)]
        b.today = [x + y for x, y in zip(a.today, b.today)]
        b.home = b.home if b.home >= 0 else a.home
        self._remove([self.at[key]])

    # -- expecting --------------------------------------------------------------
    def _input(self, there: list[int], dim: list[int]) -> np.ndarray:
        """1 for what is there, 0 for what is not, and what he usually finds for what he cannot tell."""
        x = np.zeros(len(self.cells), np.float32)
        x[there] = 1.0
        if dim:
            x[dim] = squash(self.b[dim])
        return x

    def expect(self, x: np.ndarray, now: float) -> np.ndarray:
        return squash(self.b + self.W @ x + self.T @ time_cells(now))

    def moment(self, now: float, seen: dict[str, int], covered: set[int] = frozenset()) -> Surprise | None:
        """One moment: `seen` holds what is steadily in view and in which field, `covered` the fields someone stands in
        front of. Learns from it, and gives back what surprises him, if anything does."""
        today = day_of(now)
        if not self.days or self.days[-1] != today:
            self.days.append(today)
            self.days = self.days[-400:]
        for key, spot in seen.items():
            i = self.at[key] if key in self.at else self._grow(key, now)
            cell = self.cells[i]
            cell.seen += 1
            if cell.last_day != today:
                cell.days, cell.last_day = cell.days + 1, today
        self.recent.append(set(seen))
        lately = set().union(*self.recent)
        there = [self.at[k] for k in lately if k in self.at]
        dim = [i for i, cell in enumerate(self.cells) if cell.key not in lately and self._home(cell) in covered]
        x = self._input(there, dim)
        p = self.expect(x, now)
        surprise = self._surprise(now, today, seen, set(there), set(dim), p, x) if len(self.recent) == LATELY else None

        # what he learns at once, a little: the rest comes when he sleeps
        known = np.ones(len(self.cells), np.float32)
        known[dim] = 0.0
        wrong = (x - p) * known
        self.b += 0.01 * wrong
        self.T += 0.01 * np.outer(wrong, time_cells(now))
        change = 0.004 * np.outer(wrong, x)
        np.fill_diagonal(change, 0.0)
        self.W += change
        for key, spot in seen.items():
            self.cells[self.at[key]].today[spot] += 1.0
        self.moments.append((now, today, [self.cells[i].id for i in there], [self.cells[i].id for i in dim]))
        return surprise

    @staticmethod
    def _home(cell: Cell) -> int:
        """The field it was in for most of the last day he saw it."""
        return cell.home if cell.home >= 0 else cell.today.index(max(cell.today)) if any(cell.today) else -1

    # -- surprise ---------------------------------------------------------------
    def _surprise(self, now, today, seen, there, dim, p, x) -> Surprise | None:
        self.rest = max(0, self.rest - 1)
        slot = slot_of(now)
        missing, expected = [], 0
        found: list[tuple[float, Surprise]] = []
        gone: list[tuple[int, int, Cell, float]] = []
        for i, cell in enumerate(self.cells):
            if cell.days < DAYS_KNOWN + (cell.last_day == today) or i in dim:
                continue                         # not known well enough yet, or he cannot tell
            strong = float(p[i])
            expected += strong >= STRONG
            if i in there or strong < FADING:
                if self.away.pop(cell.id, 0) and i in there and any(cell.today):
                    cell.slipped_today += 1      # it was there, went and is back (or else it is no longer expected)
            else:
                self.away[cell.id] = self.away.get(cell.id, 0) + 1
                if strong >= STRONG:
                    gone.append((self.away[cell.id] + LATELY - 1, i, cell, strong))
            spot = seen.get(cell.key)
            if spot is not None:
                odd = strong <= HARDLY and self.habit.get(cell.id, 0) >= HABIT and slot in self.never.get(cell.id, ())
                self.there[cell.id] = self.there.get(cell.id, 0) + 1 if odd else 0
                if self.there[cell.id] >= LASTS and cell.told_day != today:
                    found.append((1 - strong, Surprise("odd", cell.key, now, strong, self._because(i, x, False), -1, spot)))
                far = self._far(cell, spot)
                self.shifted[cell.id] = self.shifted.get(cell.id, 0) + 1 if far else 0
                if self.shifted[cell.id] >= LASTS and cell.told_day != today:
                    found.append((0.99, Surprise("moved", cell.key, now, strong, [], self._home(cell), spot)))
        all_gone = [cell for long, _, cell, _ in gone if long >= LASTS]
        if len(all_gone) >= 4 and len(all_gone) >= MOST * expected:
            fresh = [cell for cell in all_gone if cell.told_day != today]
            for cell in all_gone:
                cell.told_day = today
            if len(fresh) >= 4:
                self.rest = REST
                return Surprise("everything", "", now, 1.0, [])
            return None
        company = {self.cells[j].id for j in there}
        for long, i, cell, strong in gone:
            home = self._home(cell)
            together = sum(abs(other - long) <= AT_ONCE and apart(home, self._home(its)) <= 1 for other, _, its, _ in gone) - 1
            slips = cell.slipped >= SLIPS * max(cell.slipped_days, 1.0)
            if long < (COVERED if together >= 1 or slips else WAIT) or cell.last_day not in self.days[-2:]:
                continue                         # it may come back, or he knows by now that it is gone
            if slot in self.always.get(cell.id, ()) or self.company.get(cell.id, set()) & company:
                missing.append((strong, i, cell))
        found += [(strong, Surprise("missing", cell.key, now, strong, self._because(i, x, True), self._home(cell), -1))
                  for strong, i, cell in missing if cell.told_day != today]
        if not found or self.rest:
            return None
        best = max(found, key=lambda pair: pair[0])[1]
        self.struck.setdefault(self.cells[self.at[best.key]].id, []).append(today)
        self.cells[self.at[best.key]].told_day = today
        if best.kind == "moved":                 # from now on that is a place where it can be
            cell = self.cells[self.at[best.key]]
            cell.place[best.now] += 0.1 * sum(cell.place)
            cell.home = best.now
        self.rest = REST
        return best

    @staticmethod
    def _far(cell: Cell, spot: int) -> bool:
        """Is it well away from everywhere it has usually been?"""
        total = sum(cell.place)
        return total >= 1.5 and all(apart(spot, f) >= 2 for f in range(FIELDS) if cell.place[f] >= 0.05 * total)

    def _because(self, i: int, x: np.ndarray, there: bool) -> list[str]:
        pull = self.W[i] * x if there else -self.W[i] * x
        return [self.cells[j].key for j in np.argsort(-pull)[:3] if pull[j] > 0.3 and j != i]

    # -- sleep --------------------------------------------------------------------
    def sleep(self, steps: int = 150, link_cost: float = 0.002, weight_cost: float = 0.002):
        """Goes through old moments again, the same number from every day, and sets his links by all of them together."""
        self._settle()
        n = len(self.cells)
        if not n or len(self.moments) < 5:
            return
        row = {cell.id: i for i, cell in enumerate(self.cells)}
        m = len(self.moments)
        X, known = np.zeros((m, n), np.float32), np.ones((m, n), np.float32)
        tau, weight = np.zeros((m, TIMES), np.float32), np.zeros(m, np.float32)
        count: dict[int, int] = {}
        for _, d, _, _ in self.moments:
            count[d] = count.get(d, 0) + 1
        order = {d: k for k, d in enumerate(reversed(self.days))}     # 0 is the newest open day
        born = np.array([cell.born for cell in self.cells])
        for k, (t, d, ids, dim) in enumerate(self.moments):
            X[k, [row[i] for i in ids if i in row]] = 1.0
            hidden = [row[i] for i in dim if i in row]
            known[k, hidden] = 0.0
            known[k, born > t] = UNBORN          # he did not know it yet: that tells him little
            tau[k] = time_cells(t)
            full = min(1.0, count[d] / 30)       # a day with only a few moments counts less than a whole one
            weight[k] = full * 0.5 ** (order.get(d, 0) / HALF_LIFE) / count[d]
        for cell_id, struck in self.struck.items():
            if cell_id in row:
                known[np.isin([m[1] for m in self.moments], struck), row[cell_id]] *= STRIKING
        often = (X * known * weight[:, None]).sum(0) / np.maximum((known * weight[:, None]).sum(0), 1e-9)
        X = np.where(known > 0, X, often[None, :])
        part = known * weight[:, None]
        part /= max(float(weight.sum()), 1e-9)
        W, T, b = self.W, self.T, self.b
        mean = [np.zeros_like(v) for v in (W, T, b)]
        square = [np.zeros_like(v) for v in (W, T, b)]
        for step in range(1, steps + 1):
            wrong = (squash(b + X @ W.T + tau @ T.T) - X) * part
            grads = [wrong.T @ X + weight_cost / n * W, wrong.T @ tau + weight_cost / n * T, wrong.sum(0)]
            np.fill_diagonal(grads[0], 0.0)
            rate = 0.05 * (1 - 0.8 * step / steps)
            for v, g, mu, sq in zip((W, T, b), grads, mean, square):
                mu += 0.1 * (g - mu)
                sq += 0.01 * (g * g - sq)
                v -= rate * (mu / (1 - 0.9 ** step)) / (np.sqrt(sq / (1 - 0.99 ** step)) + 1e-6)
            for v in (W, T):                     # a link that is of no use fades to nothing
                v[:] = np.sign(v) * np.maximum(np.abs(v) - rate * link_cost, 0.0)
            np.fill_diagonal(W, 0.0)

    def _settle(self):
        """What a day leaves behind: where things were, which moments he keeps, which cells he lets go."""
        self._thin()
        fade = 0.5 ** (1 / HALF_LIFE)
        for cell in self.cells:
            total = sum(cell.today)
            if total:
                share = min(1.0, total / 30)
                cell.place = [fade * a + share * b / total for a, b in zip(cell.place, cell.today)]
                if cell.home < 0 or total >= 10:
                    cell.home = cell.today.index(max(cell.today))
                cell.today = [0.0] * FIELDS
                cell.slipped, cell.slipped_days = fade * cell.slipped + cell.slipped_today, fade * cell.slipped_days + share
                cell.slipped_today = 0
        self._let_go()
        self._witness()
        ids, days = {cell.id for cell in self.cells}, set(self.days[-KEEP_DAYS:])
        self.struck = {i: [d for d in its if d in days] for i, its in self.struck.items() if i in ids}

    def _witness(self):
        """What the moments he has kept bear out, counted in days: when a thing is always there and when never, and with
        which other things it is always there. The links guess well, but after a few days they are far too sure."""
        days = {d: k for k, d in enumerate(self.days[-WITNESS_DAYS:])}
        moments = [m for m in self.moments if m[1] in days]
        n, row = len(self.cells), {cell.id: i for i, cell in enumerate(self.cells)}
        self.always, self.never, self.habit, self.company = {}, {}, {}, {}
        if not n or not moments:
            return
        seen = np.zeros((n, len(days), SLOTS), bool)
        looks, times = np.zeros((n, len(days), SLOTS), np.int32), np.zeros((n, len(days), SLOTS), np.int32)
        X, known = np.zeros((len(moments), n), np.float32), np.ones((len(moments), n), np.float32)
        born = np.array([cell.born for cell in self.cells])
        for k, (t, d, ids, dim) in enumerate(moments):
            rows, slot = [row[i] for i in ids if i in row], slot_of(t)
            looks[:, days[d], slot] += 1
            looks[[row[i] for i in dim if i in row], days[d], slot] -= 1     # someone stood in front: he could not tell
            seen[rows, days[d], slot] = True
            times[rows, days[d], slot] += 1
            X[k, rows] = 1.0
            known[k, [row[i] for i in dim if i in row]] = 0.0
            known[k, born > t] = 0.0
        around = range(-NEAR, NEAR + 1)
        near = np.logical_or.reduce([np.roll(seen, s, 2) for s in (-1, 0, 1)])
        order = np.array(list(days), np.int64)
        both, other = X.T @ X, known.T @ X       # [i, j]: moments with i and j; moments with j in which he could tell about i
        by_day = np.stack([X[[m[1] == d for m in moments]].any(0) for d in days]).astype(np.float32)
        shared = by_day.T @ by_day               # days on which he saw both
        goes = (both >= COMPANY * np.maximum(other, 1.0)) & (shared >= TOGETHER)
        np.fill_diagonal(goes, False)
        for i, cell in enumerate(self.cells):
            since = (looks[i] > 0) & (order >= day_of(cell.born))[:, None]
            count, there = since.sum(0), (seen[i] & since).sum(0)
            enough = count >= WITNESS
            constant = (times[i] * since).sum(0) >= STEADY * (looks[i] * (seen[i] & since)).sum(0)
            safe = enough & (there >= ALWAYS * (count + 1)) & constant
            safe = np.logical_and.reduce([np.roll(safe | (count == 0), s) for s in around]) & safe
            self.always[cell.id] = {int(s) for s in np.flatnonzero(safe)}
            self.never[cell.id] = {int(s) for s in np.flatnonzero((count >= WITNESS - 1) & ((near[i] & since).sum(0) <= EXCEPTION * count))}
            most = count >= WITNESS - 1
            self.habit[cell.id] = float((there[most] / count[most]).max()) if most.any() else 0.0
            self.company[cell.id] = {self.cells[j].id for j in np.flatnonzero(goes[i])}

    def _thin(self):
        """Keeps the moments of the last days only, and of a day that is over an even spread."""
        by_day: dict[int, list] = {}
        for moment in self.moments:
            by_day.setdefault(moment[1], []).append(moment)
        days = sorted(by_day)[-KEEP_DAYS:]
        today = self.days[-1] if self.days else -1
        kept = []
        for d in days:
            its = by_day[d]
            if len(its) > PER_DAY and d != today:
                its = [its[int(k)] for k in np.linspace(0, len(its) - 1, PER_DAY)]
            kept += its
        self.moments = deque(kept)

    def _let_go(self):
        ago = {d: k for k, d in enumerate(reversed(self.days))}      # 0 is the newest open day
        rows = [i for i, cell in enumerate(self.cells)
                if ago.get(cell.last_day, len(self.days)) >= (LET_GO if cell.seen < PASSING else LET_GO_SEEN).get(cell.days, LET_GO_LATER)]
        over = len(self.cells) - len(rows) - MOST_CELLS
        if over > 0:
            left = [i for i in range(len(self.cells)) if i not in set(rows)]
            rows += sorted(left, key=lambda i: (self.cells[i].days, self.cells[i].seen))[:over]
        if rows:
            self._remove(rows)

    # -- looking inside, and disk ----------------------------------------------------
    def links(self, key: str, most: int = 5) -> list[tuple[str, float]]:
        """What he connects with this thing, the strongest first."""
        i = self.at.get(key)
        if i is None:
            return []
        both = (self.W[i] + self.W[:, i]) / 2
        return [(self.cells[j].key, round(float(both[j]), 2)) for j in np.argsort(-np.abs(both))[:most] if abs(both[j]) >= 0.1]

    def save(self, folder: Path):
        ids, dims, starts, dim_starts = [], [], [0], [0]
        for _, _, there, dim in self.moments:
            ids += there
            dims += dim
            starts.append(len(ids))
            dim_starts.append(len(dims))
        head = {"next_id": self.next_id, "days": self.days, "struck": list(self.struck.items()), "cells": [vars(cell) for cell in self.cells]}
        tmp = Path(folder) / "network.tmp.npz"
        np.savez_compressed(tmp, head=np.frombuffer(json.dumps(head).encode("utf-8"), np.uint8), W=self.W, T=self.T, b=self.b,
                            t=np.array([m[0] for m in self.moments], np.float64), d=np.array([m[1] for m in self.moments], np.int64),
                            ids=np.array(ids, np.int32), starts=np.array(starts, np.int64),
                            dims=np.array(dims, np.int32), dim_starts=np.array(dim_starts, np.int64))
        os.replace(tmp, Path(folder) / "network.npz")

    @classmethod
    def load(cls, folder: Path) -> "Experience":
        own, file = cls(), Path(folder) / "network.npz"
        if not file.exists():
            return own
        with np.load(file) as data:
            head = json.loads(bytes(data["head"]).decode("utf-8"))
            own.W, own.T, own.b = data["W"].copy(), data["T"].copy(), data["b"].copy()
            t, d, ids, dims = data["t"], data["d"], data["ids"].tolist(), data["dims"].tolist()
            starts, dim_starts = data["starts"].tolist(), data["dim_starts"].tolist()
        own.next_id, own.days, own.struck = head["next_id"], head["days"], {int(i): its for i, its in head["struck"]}
        own.cells = [Cell(**cell) for cell in head["cells"]]
        own.at = {cell.key: i for i, cell in enumerate(own.cells)}
        own.moments = deque((float(t[k]), int(d[k]), ids[starts[k]:starts[k + 1]], dims[dim_starts[k]:dim_starts[k + 1]])
                            for k in range(len(t)))
        own._witness()
        return own
