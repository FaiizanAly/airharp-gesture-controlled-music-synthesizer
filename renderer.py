"""Dark mirrored stage with note labels, decaying transverse waves and telemetry."""

from math import exp, pi, sin
from time import monotonic

import cv2
import numpy as np

from strings import Wire, label
from tracker import Frame, Scene

H = 600
MINT = (186, 245, 105)
LILAC = (255, 166, 197)
WHITE = (247, 245, 236)
GRAY = (165, 151, 137)
EDGES = [(0, 1), (0, 5), (5, 9), (9, 13), (13, 17), (17, 0)] + [
    (k, k + 1) for base in (1, 5, 9, 13, 17) for k in range(base, base + 3)
]


def pixel(z: complex) -> tuple[int, int]:
    return round(H * z.real), round(H * z.imag)


def wave(w: Wire, now: float) -> np.ndarray:
    """Hold both endpoints stationary during the visual oscillation."""
    d = w.b - w.a
    age = now - w.hit
    amp = (
        (0.009 + 0.023 * w.power) * exp(-4.8 * age) * sin(2 * pi * 7 * age)
        if age < 1.3
        else 0
    )
    u = np.linspace(0, 1, 60)
    path = w.a + d * u + 1j * d / max(abs(d), 0.001) * amp * np.sin(pi * u)
    return np.rint(H * np.column_stack([path.real, path.imag])).astype("int32")


def draw(s: Scene, audio: str, drops: int, video: bool = True) -> Frame:
    """Render from a snapshot only. Never modify the tracking image."""
    now = monotonic()
    width = round(H * s.frame.shape[1] / s.frame.shape[0])
    out = np.full((H, width + 272, 3), (29, 23, 22), np.uint8)
    stage = out[:, :width]
    stage[:] = (21, 15, 14)
    if video:
        cv2.addWeighted(cv2.resize(s.frame, (width, H)), 0.22, stage, 1, 0, dst=stage)
    for y in range(30, H, 45):
        stage[y, 24::45] = (68, 57, 50)

    def text(
        x: int, y: int, msg: str, color: tuple = WHITE, size: float = 0.49
    ) -> None:
        cv2.putText(
            out, msg, (x, y), cv2.FONT_HERSHEY_SIMPLEX, size, color, 1, cv2.LINE_AA
        )

    harp = s.harp
    for i, hand in s.hands.items():
        pts = list(map(pixel, hand))
        color = MINT if harp.pins[i].down else LILAC
        for a, b in EDGES:
            cv2.line(stage, pts[a], pts[b], color, 1, cv2.LINE_AA)
        for k, p in enumerate(pts):
            cv2.circle(
                stage, p, 5 if k in (4, 8, 12, 16, 20) else 2, color, -1, cv2.LINE_AA
            )
        if harp.pins[i].down:
            cv2.circle(stage, pts[8], 12, MINT, 1, cv2.LINE_AA)
    wires = harp.wires + ([harp.draft] if harp.draft else [])
    glow = np.zeros_like(stage)
    paths = [(w, wave(w, now), LILAC if w is harp.draft else MINT) for w in wires]
    for w, path, color in paths:
        cv2.polylines(glow, [path], False, color, 7, cv2.LINE_AA)
    if paths:
        cv2.addWeighted(
            stage, 1, cv2.GaussianBlur(glow, (21, 21), 5), 0.65, 0, dst=stage
        )
    for w, path, color in paths:
        cv2.polylines(
            stage, [path], False, WHITE if now - w.hit < 0.16 else color, 2, cv2.LINE_AA
        )
        for p in (pixel(w.a), pixel(w.b)):
            cv2.circle(stage, p, 5, color, -1, cv2.LINE_AA)
        x, y = pixel(w.a)
        x, y = max(8, min(x + 10, width - 62)), max(23, min(y - 8, H - 9))
        cv2.rectangle(stage, (x - 4, y - 17), (x + 51, y + 6), (30, 24, 23), -1)
        text(x, y, label(w.note), color)
    if not wires:
        text(
            max(10, width // 2 - 161),
            295,
            "Pinch both hands, stretch, release.",
            WHITE,
            0.55,
        )
    x = width + 22
    text(x, 42, "AirHarp", WHITE, 0.86)
    text(x + 150, 40, "/ 01", MINT, 0.43)
    text(x, 81, harp.mode, MINT, 0.56)
    text(x, 111, f"{len(s.hands)} hands    /    {len(harp.wires)} strings")
    for i in range(2):
        pin = harp.pins.get(i)
        state = (
            ("PINCH" if pin.down else "OPEN") + f"    {pin.ratio:.2f}" if pin else "--"
        )
        text(x, 141 + 23 * i, f"H{i + 1}    {state}", LILAC)
    for y in (184, 308, 496):
        cv2.line(out, (x, y), (width + 248, y), (59, 51, 46))
    text(x, 210, f"{s.fps:.1f} fps    age {(now - s.stamp) * 1000:.0f} ms")
    text(x, 236, f"MP  {s.median:.1f} / {s.p95:.1f} ms", MINT)
    text(x, 262, audio, WHITE, 0.44)
    text(x, 285, f"Queue drops   {drops}", GRAY, 0.43)
    text(x, 336, "RECENT", GRAY, 0.42)
    for i, event in enumerate(harp.events):
        text(x, 362 + i * 23, event, MINT if i == 0 else WHITE, 0.45)
    text(x, 528, "U  undo      C  clear", GRAY)
    text(x, 554, "V  video     Q  quit", GRAY)
    text(x, 580, "Space  test pluck", GRAY)
    return out
