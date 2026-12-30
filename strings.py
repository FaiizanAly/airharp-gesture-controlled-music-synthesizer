"""Camera-independent gesture engine. Distances use image-height units."""

from collections import deque
from dataclasses import dataclass, field
from math import inf

Point = complex
Hand = tuple[Point, ...]
NOTES = tuple(36 + 12 * (i // 5) + (0, 2, 3, 7, 8)[i % 5] for i in range(24))
CAP = 12
ON, OFF, HOLD = 0.30, 0.46, 0.045
MIN, MAX = 0.14, 1.10
BAND, RESET, COOLDOWN = 0.006, 0.028, 0.110
TIPS = (8, 12, 16, 20)


def pitch(length: float) -> int:
    """Quantize to the nearest of 24 evenly spaced length centers."""
    x = min(1.0, max(0.0, (length - MIN) / (MAX - MIN)))
    return NOTES[int(23 * (1 - x) + 0.5)]


def label(midi: int) -> str:
    """Format a scale pitch in scientific notation."""
    return {0: "C", 2: "D", 3: "Eb", 7: "G", 8: "Ab"}[midi % 12] + f"-{midi // 12 - 1}"


@dataclass
class Pinch:
    """Schmitt trigger with symmetric time debounce."""

    down: bool = False
    since: float | None = None
    ratio: float = inf

    def update(self, h: Hand, t: float) -> None:
        self.ratio = abs(h[4] - h[8]) / max(abs(h[5] - h[17]), 0.04)
        change = self.ratio >= OFF if self.down else self.ratio <= ON
        if not change:
            self.since = None
        elif self.since is None:
            self.since = t
        elif t - self.since >= HOLD:
            self.down = not self.down
            self.since = None


@dataclass
class Wire:
    """Fixed geometry with transient visual and cooldown state."""

    a: Point
    b: Point
    hit: float = -inf
    power: float = 0.0

    @property
    def note(self) -> int:
        return pitch(abs(self.b - self.a))


@dataclass
class Crossing:
    """Track stable sides and retain the exact finite crossing through a deadband."""

    side: int = 0
    previous: tuple[complex, float] | None = None
    pending: tuple[float, float] | None = None

    def step(self, w: Wire, p: Point, t: float) -> float | None:
        length = abs(w.b - w.a)
        z = (p - w.a) * ((w.b - w.a) / length).conjugate()
        d = z.imag
        side = 1 if d > 0 else -1
        old, self.previous = self.previous, (z, t)
        if not self.side:
            if abs(d) >= RESET:
                self.side = side
            return None
        if old is None:
            return None
        q, then = old
        if not 0 < t - then <= 0.10 or abs(z - q) > 0.32:
            self.side, self.pending = 0, None
            return None
        if q.imag * self.side >= 0 and d * self.side < 0:
            u = q.imag / (q.imag - d)
            x = q.real + u * (z.real - q.real)
            self.pending = (t, abs(z - q) / (t - then)) if 0 <= x <= length else None
        if d * self.side >= 0:
            self.pending = None
        elif abs(d) >= BAND:
            event = self.pending
            self.pending, self.side = None, 0
            if abs(d) >= RESET:
                self.side = side
            if (
                event
                and t - event[0] <= 0.10
                and event[1] >= 0.12
                and t - w.hit >= COOLDOWN
            ):
                w.hit = t
                w.power = min(1.0, (event[1] - 0.12) / 2.38)
                return w.power
        return None


@dataclass
class Harp:
    """Single-owner state machine. Only completed plucks leave this module."""

    wires: list[Wire] = field(default_factory=list)
    pins: dict[int, Pinch] = field(default_factory=dict)
    tracks: dict[tuple[int, int, int], Crossing] = field(default_factory=dict)
    draft: Wire | None = None
    locked: bool = False
    last: float = -inf
    events: deque[str] = field(default_factory=lambda: deque(maxlen=6))

    @property
    def mode(self) -> str:
        return "RELEASE BOTH" if self.locked else "DRAWING" if self.draft else "READY"

    def edit(self, clear: bool = False) -> None:
        """Remove newest or all strings, invalidating crossing histories."""
        if clear:
            self.wires.clear()
        elif self.wires:
            self.wires.pop()
        self.tracks.clear()
        self.events.appendleft("Cleared" if clear else "Undo")

    def update(self, hands: dict[int, Hand], t: float) -> list[tuple[int, float]]:
        """Advance once per unique capture, suppressing plucks while drawing."""
        if t - self.last > 0.10:
            self.pins.clear()
            self.tracks.clear()
        self.last = t
        lost = self.pins.keys() - hands.keys()
        for i in lost:
            del self.pins[i]
        if lost:
            self.tracks.clear()
        if self.draft and (set(self.pins) != set(hands) or len(hands) != 2):
            self.draft = None
            self.events.appendleft("Tracking lost")
        for i, h in hands.items():
            self.pins.setdefault(i, Pinch()).update(h, t)
        both = len(hands) == 2 and all(p.down for p in self.pins.values())
        if self.locked:
            if all(not p.down and p.ratio >= OFF for p in self.pins.values()):
                self.locked = False
            return []
        if both:
            self.tracks.clear()
            if all(p.ratio < OFF for p in self.pins.values()):
                self.draft = Wire(*[(h[4] + h[8]) / 2 for h in hands.values()])
            return []
        if self.draft:
            w, self.draft, self.locked = self.draft, None, True
            if abs(w.b - w.a) >= MIN:
                if len(self.wires) == CAP:
                    self.wires.pop(0)
                self.wires.append(w)
                self.events.appendleft("Added  " + label(w.note))
            else:
                self.events.appendleft("Too short")
            return []
        hits = []
        for i, h in hands.items():
            pin = self.pins[i]
            if pin.down or pin.since is not None:
                self.tracks = {k: v for k, v in self.tracks.items() if k[0] != i}
                continue
            for j, w in enumerate(self.wires):
                for tip in TIPS:
                    track = self.tracks.setdefault((i, j, tip), Crossing())
                    power = track.step(w, h[tip], t)
                    if power is not None:
                        hits.append((w.note, power))
                        self.events.appendleft(
                            f"{label(w.note):5}  {power:3.0%}  tip {tip}"
                        )
        return hits
