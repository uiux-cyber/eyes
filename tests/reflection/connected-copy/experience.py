"""His own small network: what he has come to expect, learned from what he has seen.

It grows a cell for every lasting thing. Links between the cells, and from the time of day, say how strongly he expects
each thing given what else is in view. He corrects the links when he was wrong, goes through old moments again when he
"sleeps" so that a new day does not wipe out the older ones, and is surprised when something he strongly expects is
missing, has moved, or is there when it hardly ever is.

This is version two (see network_trial_2.md). It differs from version one in when he says that he is surprised, in what he
lets go, and in that a day counts once, however often he is opened and closed on it.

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
SLOTS = 96               # quarters of an hour, for what he has witnessed on the ...
WITNESS_DAYS = 30        # ... last so many open days. He misses a thing only if that bears it out, in one of these ways:
ALWAYS = 6               # 1. He saw it on this many days,
NEVER_GOES = 0.10        # it went before he closed his eyes on no more of them than this,
OPENING = 0.90           # and it was there on this share of the days when he opened his eyes. That he misses at any time.
WITNESS = 4              # 2. He saw it today, and on this many other days it was there at that time ...
SELDOM = 2               # (on this many, if he hardly ever saw it go),
STAYED = 0.90            # and on this share of them it was still there, or there again, ...
INSIDE = 2               # ... so many quarters from now: it may leave a little early.
                         # 3. He saw it today, and something it always goes with is there.
LOOKED = 3               # he has to have looked at a time on this many days to know that a thing is never there then
WIDE = 1                 # this many quarters before and after count with it
EXCEPTION = 0.05         # there on no more of the days than this: never there at that time
HABIT = 0.70             # there on this share of the days at the time that is most its own: it has a time of its own
COMPANY = 0.985          # there in this share of the moments in which the other thing was: they go together
TOGETHER = 10            # if he has seen both on at least this many days
UNBORN = 0.05            # how much the moments from before he knew a thing count, as moments without it
STRIKING = 3.0           # what surprised him counts this many times when he sleeps on it
WAIT = 15                # moments since he last saw a thing before he misses it: things drop out of sight and come back
CLEAR = 3                # and nobody has stood in front of its place for the last so many of them
DOUBT = 60               # he waits this long when he has a reason to doubt his eyes: a neighbour that should be there ...
HIDDEN = 0.25            # ... was seen in no more than this share of the moments since then either, and nothing else in that
OPEN = 0.5               # field in this share of them: somebody seems to stand in front ...
SLIPS = 0.7              # ... or the thing slips out of his sight and comes back this often on an average day ...
USUAL = 0.6              # ... or it stands where it has been for less than this share of its days: he is not used to that yet
DIP = 5                  # moments in which something else makes him doubt that it should be there do not start his waiting anew
LASTS = 5                # moments that something has to stand elsewhere before he says so,
LASTS_ALL = 10           # that everything has to be different,
LASTS_ODD = 13           # and that something has to be there that never is at that time: it may be early
MOST = 0.7               # when this share of what he expects is gone or elsewhere, everything is different
REST = 5                 # moments between two surprises
MOST_A_DAY = 3           # and this many on one day: after that he keeps the rest to himself
SPOTS = 15               # of the last so many times he saw it, a thing was in one field for more than half: that is its home
PASSING = 5              # seen in fewer moments than this, it may have been nothing: seen only once it is gone after a night,
LET_GO = {1: 3, 2: 10}   # else after 3 open days without it, if he saw it on two days after 10
LET_GO_LATER = 40        # and any other thing after so many
MOST_CELLS = 400         # more than this he does not keep: those seen in the fewest moments go first
VIEWS = (1 << DOUBT) - 1     # one bit for each of the last so many moments: did he see the thing in it?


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
    today: list = field(default_factory=lambda: [0.0] * FIELDS)     # in moments, on the last day he saw it
    spots: list = field(default_factory=list)                       # the fields he saw it in the last few times
    home: int = -1           # the field it is usually in at present
    slipped: float = 0.0     # how many times it was away although he expected it, and came back: newer days counting more
    slipped_days: float = 0.0    # over this many days, counted the same way
    slipped_today: int = 0


@dataclass
class Away:
    """How long he has not seen a thing that he expects."""
    long: int = LATELY - 1   # moments since he last saw it
    view: int = LATELY - 1   # of these the last ones, in which nobody stood in front
    clear: int = 0           # moments in which he expected it and could have seen it
    doubt: int = 0           # the last moments in which he did not expect it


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
        self.stays: dict[int, tuple] = {}        # what he has witnessed, by cell id: on which days and quarters it was there,
        self.never: dict[int, set] = {}          # at which quarters it is never there though he looked,
        self.habit: dict[int, float] = {}        # on what share of the days it is there at the time most its own,
        self.company: dict[int, set] = {}        # the things it is always there with,
        self.whenever: dict[int, bool] = {}      # and, if it hardly ever goes while he looks, whether it is there when he opens his eyes
        self.said = [-1, 0]                      # the last day something surprised him, and how often on that day
        self.unslept = 0                         # moments he has not slept on yet
        self.awake()

    # -- cells ----------------------------------------------------------------
    def awake(self):
        """He opens his eyes: what he saw a moment before is no longer 'lately'. What surprises him today is measured by
        the links as they are now, not by what he picks up during the day."""
        self.recent: deque = deque(maxlen=LATELY)
        self.away: dict[int, Away] = {}          # cell id -> how long he has not seen it
        self.views: dict[int, int] = {}          # cell id -> in which of the last moments he saw it, one bit for each
        self.there: dict[int, int] = {}          # cell id -> moments odd in a row
        self.shifted: dict[int, int] = {}        # cell id -> moments far from its place in a row
        self.changed = 0                         # moments in a row in which everything is different
        self.rest = 0
        self.morning = [self.W.copy(), self.T.copy(), self.b.copy()]

    def _grow(self, key: str, now: float) -> int:
        n = len(self.cells)
        self.cells.append(Cell(self.next_id, key, now))
        self.next_id += 1
        self.at[key] = n
        self.W = np.pad(self.W, ((0, 1), (0, 1)))
        self.T = np.pad(self.T, ((0, 1), (0, 0)))
        self.b = np.pad(self.b, (0, 1))
        W, T, b = self.morning
        self.morning = [np.pad(W, ((0, 1), (0, 1))), np.pad(T, ((0, 1), (0, 0))), np.pad(b, (0, 1))]
        return n

    def _remove(self, rows: list[int]):
        keep = [i for i in range(len(self.cells)) if i not in set(rows)]
        self.cells = [self.cells[i] for i in keep]
        self.W, self.T, self.b = self.W[np.ix_(keep, keep)], self.T[keep], self.b[keep]
        W, T, b = self.morning
        self.morning = [W[np.ix_(keep, keep)], T[keep], b[keep]]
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
        b.last_day, b.told_day = max(a.last_day, b.last_day), max(a.told_day, b.told_day)
        b.place = [x + y for x, y in zip(a.place, b.place)]
        b.today = [x + y for x, y in zip(a.today, b.today)]
        b.spots = (a.spots + b.spots)[-SPOTS:]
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

    def expected(self, x: np.ndarray, now: float) -> np.ndarray:
        """The same by the links as they were when he opened his eyes."""
        links, (self.W, self.T, self.b) = (self.W, self.T, self.b), self.morning
        p = self.expect(x, now)
        self.W, self.T, self.b = links
        return p

    def moment(self, now: float, seen: dict[str, int], covered: set[int] = frozenset()) -> Surprise | None:
        """One moment: `seen` holds what is steadily in view and in which field, `covered` the fields someone stands in
        front of. Learns from it, and gives back what surprises him, if anything does."""
        today = day_of(now)
        if not self.days or self.days[-1] != today:
            self._new_day()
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
        for cell in self.cells:
            self.views[cell.id] = (self.views.get(cell.id, 0) << 1 | (cell.key in seen)) & VIEWS
        surprise = self._surprise(now, today, seen, set(there), set(dim), self.expected(x, now), x) if len(self.recent) == LATELY else None
        self._learn(now, x, p, dim)
        for key, spot in seen.items():
            cell = self.cells[self.at[key]]
            cell.today[spot] += 1.0
            cell.spots = (cell.spots + [spot])[-SPOTS:]
            if cell.home < 0 or 2 * cell.spots.count(spot) > SPOTS:
                cell.home = spot
        self.moments.append((now, today, [self.cells[i].id for i in there], [self.cells[i].id for i in dim]))
        self.unslept += 1
        return surprise

    def _learn(self, now, x, p, dim):
        """What he learns at once, a little: the rest comes when he sleeps."""
        known = np.ones(len(self.cells), np.float32)
        known[dim] = 0.0
        wrong = (x - p) * known
        self.b += 0.01 * wrong
        self.T += 0.01 * np.outer(wrong, time_cells(now))
        change = 0.004 * np.outer(wrong, x)
        np.fill_diagonal(change, 0.0)
        self.W += change

    @staticmethod
    def _home(cell: Cell) -> int:
        return cell.home

    # -- surprise ---------------------------------------------------------------
    def _surprise(self, now, today, seen, there, dim, p, x) -> Surprise | None:
        self.rest = max(0, self.rest - 1)
        slot, expected = slot_of(now), 0
        found: list[tuple[float, Surprise]] = []
        gone: list[tuple[Away, int, Cell, float]] = []
        elsewhere: list[Cell] = []
        for i, cell in enumerate(self.cells):
            if cell.days < DAYS_KNOWN + (cell.last_day == today) or i not in there and cell.last_day not in self.days[-2:]:
                continue                         # not known well enough yet, or he knows by now that it is gone
            its, strong = self.away.get(cell.id), float(p[i])
            if i in dim:                         # he cannot tell, but time goes by
                its = self.away.setdefault(cell.id, Away())
                its.long, its.view = its.long + 1, 0
                continue
            expected += strong >= STRONG
            if i in there:
                if its and its.clear and any(cell.today):
                    cell.slipped_today += 1      # it was there, went and is back
                self.away.pop(cell.id, None)
            elif strong < FADING:
                if its:
                    its.long, its.view, its.doubt = its.long + 1, its.view + 1, its.doubt + 1
                    if its.doubt > DIP:          # it is not its time any more
                        del self.away[cell.id]
            else:
                its = self.away.setdefault(cell.id, Away())
                its.long, its.view, its.clear, its.doubt = its.long + 1, its.view + 1, its.clear + 1, 0
                if strong >= STRONG and its.view >= CLEAR:
                    gone.append((its, i, cell, strong))
            spot = seen.get(cell.key)
            if spot is not None:
                odd = strong <= HARDLY and self.habit.get(cell.id, 0) >= HABIT and slot in self.never.get(cell.id, ())
                self.there[cell.id] = self.there.get(cell.id, 0) + 1 if odd else 0
                if self.there[cell.id] >= LASTS_ODD and cell.told_day != today:
                    found.append((1 - strong, Surprise("odd", cell.key, now, strong, self._because(i, x, False), -1, spot)))
                far = self._far(cell, spot)
                self.shifted[cell.id] = self.shifted.get(cell.id, 0) + 1 if far else 0
                if self.shifted[cell.id] >= LASTS:
                    elsewhere.append(cell)
                    if cell.told_day != today:
                        found.append((0.99, Surprise("moved", cell.key, now, strong, [], cell.home, spot)))
        enough = self.said[0] == today and self.said[1] >= MOST_A_DAY
        different = [cell for _, _, cell, _ in gone] + elsewhere
        self.changed = self.changed + 1 if len(different) >= 4 and len(different) >= MOST * expected else 0
        if self.changed:
            if self.changed < LASTS_ALL:
                return None
            fresh = [cell for cell in different if cell.told_day != today]
            for cell in different:
                cell.told_day = today
            if len(fresh) < 4 or enough:
                return None
            return self._say(Surprise("everything", "", now, 1.0, []), today)
        company = {self.cells[j].id for j in there}
        for its, i, cell, strong in gone:
            came = cell.last_day == today
            if its.long < WAIT or cell.told_day == today or not came and cell.told_day == cell.last_day:
                continue                         # it may come back, or he has said so already
            if its.long < DOUBT and (self._slips(cell) or not self._usual(cell) or self._hidden(i, its.long, p, dim)):
                continue
            sure = self.whenever.get(cell.id)
            if came and not sure:
                days, still = self._stayed(cell, slot_of(now - its.long * MOMENT), slot)
                sure = (days >= (WITNESS if sure is None else SELDOM) and still >= STAYED * days
                        or 2 * still >= days and self.company.get(cell.id, set()) & company)
            if sure:
                found.append((strong, Surprise("missing", cell.key, now, strong, self._because(i, x, True), cell.home, -1)))
        if not found or self.rest or enough:
            return None
        best = max(found, key=lambda pair: pair[0])[1]
        cell = self.cells[self.at[best.key]]
        self.struck.setdefault(cell.id, []).append(today)
        cell.told_day = today
        if best.kind == "moved":                 # from now on that is a place where it can be
            cell.place[best.now] += 0.1 * sum(cell.place)
            cell.home, cell.spots = best.now, [best.now] * SPOTS
        return self._say(best, today)

    def _say(self, surprise: Surprise, today: int) -> Surprise:
        self.rest = REST
        self.said = [today, self.said[1] + 1 if self.said[0] == today else 1]
        return surprise

    def _stayed(self, cell: Cell, last: int, slot: int) -> tuple[int, int]:
        """He last saw it in the quarter `last` of today. On how many other days was it there then, and on how many of these
        was it still there, or there again, `INSIDE` quarters from now or later?"""
        if cell.id not in self.stays:
            return 0, 0
        there, until, looks = self.stays[cell.id]
        later = min(slot + INSIDE, SLOTS - 1)
        days = there[:, last] & looks[:, later:].any(1)
        return int(days.sum()), int((days & (until >= later)).sum())

    def _hidden(self, i: int, long: int, p, dim) -> bool:
        """Does somebody stand in front of it without his knowing? Then he does not see its neighbours either."""
        hidden, home = False, self.cells[i].home
        for j, cell in enumerate(self.cells):
            if j == i or p[j] < STRONG or j in dim or cell.home < 0 or apart(cell.home, home) > 1:
                continue
            seen = (self.views.get(cell.id, 0) & ((1 << long) - 1)).bit_count()
            if cell.home == home and seen >= OPEN * long:
                return False                     # something beside it is in view
            gone = cell.last_day not in self.days[-2:] or cell.told_day == self.days[-1] or self._slips(cell)
            hidden = hidden or seen <= HIDDEN * long and not gone
        return hidden

    @staticmethod
    def _slips(cell: Cell) -> bool:
        return cell.slipped >= SLIPS * max(cell.slipped_days, 1.0)

    @staticmethod
    def _usual(cell: Cell) -> bool:
        """Has it been where it is now for most of its days? If not he is not used to it yet."""
        total = sum(cell.place)
        return sum(cell.place[f] for f in range(FIELDS) if apart(f, cell.home) <= 1) >= USUAL * total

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
        self.unslept = 0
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
        self.morning = [W.copy(), T.copy(), b.copy()]

    def _new_day(self):
        """The last day he had his eyes open is over: where things were on it, and how often they slipped, counts as one
        day more, and what he knew before counts a little less."""
        fade = 0.5 ** (1 / HALF_LIFE)
        for cell in self.cells:
            total = sum(cell.today)
            if total:
                share = min(1.0, total / 30)
                cell.place = [fade * a + share * b / total for a, b in zip(cell.place, cell.today)]
                cell.slipped, cell.slipped_days = fade * cell.slipped + cell.slipped_today, fade * cell.slipped_days + share
                cell.today, cell.slipped_today = [0.0] * FIELDS, 0
        self.morning = [self.W.copy(), self.T.copy(), self.b.copy()]

    def _settle(self):
        """Before he sleeps: which moments he keeps, which cells he lets go, and what the moments bear out."""
        self._thin()
        self._let_go()
        self._witness()
        ids, days = {cell.id for cell in self.cells}, set(self.days[-KEEP_DAYS:])
        self.struck = {i: [d for d in its if d in days] for i, its in self.struck.items() if i in ids}

    def _witness(self):
        """What the moments he has kept bear out, counted in days: when a thing is always there and when never, and with
        which other things it is always there. The links guess well, but after a few days they are far too sure."""
        days = {d: k for k, d in enumerate(self.days[-WITNESS_DAYS:])}
        moments = [m for m in self.moments if m[1] in days]
        n = len(self.cells)
        self.stays, self.never, self.habit, self.company, self.whenever = {}, {}, {}, {}, {}
        if not n or not moments:
            return
        rows = np.full(self.next_id, -1)
        rows[[cell.id for cell in self.cells]] = range(n)
        day, slot = np.array([days[m[1]] for m in moments]), np.array([slot_of(m[0]) for m in moments])

        def each(part):                          # for every thing in every moment: the row of the thing, and which moment
            row = rows[np.fromiter((i for m in moments for i in m[part]), np.int64)]
            which = np.repeat(np.arange(len(moments)), [len(m[part]) for m in moments])
            return row[row >= 0], which[row >= 0]
        there_row, there_k = each(2)
        dim_row, dim_k = each(3)                 # someone stood in front: he could not tell
        shape = (n, len(days), SLOTS)
        times = np.zeros(shape, np.int32)
        np.add.at(times, (there_row, day[there_k], slot[there_k]), 1)
        looks = np.zeros(shape, np.int32)
        np.add.at(looks, (slice(None), day, slot), 1)
        np.add.at(looks, (dim_row, day[dim_k], slot[dim_k]), -1)
        seen = times > 0
        X, known = np.zeros((len(moments), n), np.float32), np.ones((len(moments), n), np.float32)
        X[there_k, there_row] = 1.0
        known[dim_k, dim_row] = 0.0
        known[np.array([m[0] for m in moments])[:, None] < np.array([cell.born for cell in self.cells])[None, :]] = 0.0
        near, wide = (np.logical_or.reduce([np.roll(seen, s, 2) for s in range(-r, r + 1)]) for r in (1, WIDE))
        until, looked = (np.where(these.any(2), SLOTS - 1 - these[:, :, ::-1].argmax(2), -1) for these in (seen, looks > 0))
        order = np.array(list(days), np.int64)
        both, other = X.T @ X, known.T @ X       # [i, j]: moments with i and j; moments with j in which he could tell about i
        by_day = seen.any(2).T.astype(np.float32)
        shared = by_day.T @ by_day               # days on which he saw both
        goes = (both >= COMPANY * np.maximum(other, 1.0)) & (shared >= TOGETHER)
        np.fill_diagonal(goes, False)
        for i, cell in enumerate(self.cells):
            since = (looks[i] > 0) & (order >= day_of(cell.born))[:, None]
            count, there = since.sum(0), (seen[i] & since).sum(0)
            on = (seen[i] & since).any(1)        # the days he saw it, and those on which it went while he looked on
            went = on & (looked[i] - until[i] >= 2)
            if on.sum() >= ALWAYS and went.sum() <= NEVER_GOES * on.sum():
                opened = since.any(1) & (order > day_of(cell.born))     # the day it was new does not count
                early = on & (seen[i].argmax(1) - since.argmax(1) <= 1)  # there in the first two quarters in which he looked
                self.whenever[cell.id] = bool((early & opened).sum() >= OPENING * opened.sum())
            self.stays[cell.id] = near[i], until[i], since
            self.never[cell.id] = {int(s) for s in np.flatnonzero((count >= LOOKED) & ((wide[i] & since).sum(0) <= EXCEPTION * count))}
            most = count >= LOOKED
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
        rows = []
        for i, cell in enumerate(self.cells):
            wait = LET_GO_LATER if cell.seen >= PASSING else LET_GO.get(cell.days, LET_GO_LATER) if cell.seen > 1 else 0
            if ago.get(cell.last_day, len(self.days)) >= wait:
                rows.append(i)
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
        head = {"next_id": self.next_id, "days": self.days, "struck": list(self.struck.items()), "said": self.said,
                "unslept": self.unslept, "cells": [vars(cell) for cell in self.cells]}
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
        own.said, own.unslept = head["said"], head["unslept"]
        own.cells = [Cell(**cell) for cell in head["cells"]]
        own.at = {cell.key: i for i, cell in enumerate(own.cells)}
        own.moments = deque((float(t[k]), int(d[k]), ids[starts[k]:starts[k + 1]], dims[dim_starts[k]:dim_starts[k + 1]])
                            for k in range(len(t)))
        own.morning = [own.W.copy(), own.T.copy(), own.b.copy()]
        own._witness()
        return own
