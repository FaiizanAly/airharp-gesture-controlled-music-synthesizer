"""Latest-frame camera pipeline and persistent two-hand association."""

import traceback
from collections import deque
from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass
from itertools import permutations
from queue import Empty, SimpleQueue
from threading import Event, Thread
from time import monotonic
from typing import TYPE_CHECKING

import cv2
import numpy as np
from numpy.typing import NDArray

import model
from strings import Hand, Harp
from synth import Audio

if TYPE_CHECKING:
    from mediapipe.tasks.python.vision import HandLandmarker

Frame = NDArray[np.uint8]


def associate(previous: dict[int, Hand], hands: list[Hand]) -> dict[int, Hand]:
    """Minimize total wrist displacement, independent of detector output order."""

    def cost(ids: tuple[int, ...]) -> float:
        return sum(
            abs(previous[i][0] - h[0]) if i in previous else 0.35
            for i, h in zip(ids, hands)
        )

    ids = min(permutations(range(2), len(hands)), key=cost)
    return dict(zip(ids, hands))


def detector() -> "HandLandmarker":
    """Build the Tasks VIDEO graph once on its owning thread."""
    import mediapipe as mp

    vision = mp.tasks.vision
    options = vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_buffer=model.load()),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=2,
        min_hand_detection_confidence=0.55,
        min_hand_presence_confidence=0.55,
        min_tracking_confidence=0.50,
    )
    return vision.HandLandmarker.create_from_options(options)


@dataclass(frozen=True)
class Scene:
    """Published data excludes private crossing histories."""

    frame: Frame
    hands: dict[int, Hand]
    harp: Harp
    stamp: float
    fps: float
    median: float
    p95: float


class Pipeline:
    """Each latest-value slot has one writer and is replaced atomically on CPython."""

    def __init__(
        self, camera: int, width: int, height: int, fps: int, audio: Audio
    ) -> None:
        self.settings = camera, width, height, fps
        self.audio = audio
        self.stop = Event()
        self.commands: SimpleQueue[str] = SimpleQueue()
        self.errors: SimpleQueue[str] = SimpleQueue()
        self.latest: tuple[float, Frame] | None = None
        self.scene: Scene | None = None
        self.threads = [
            Thread(target=self.guard, args=(job,), daemon=True)
            for job in (self.capture, self.infer)
        ]

    def guard(self, job: Callable[[], None]) -> None:
        try:
            job()
        except Exception:  # noqa: BLE001 - relay worker failures with traceback
            self.errors.put(traceback.format_exc())
            self.stop.set()

    def capture(self) -> None:
        """Continuously drain the camera, discarding superseded frames."""
        index, width, height, fps = self.settings
        cap = cv2.VideoCapture(index)
        try:
            if not cap.isOpened():
                raise RuntimeError(
                    f"Cannot open camera {index}. Check permissions and --camera."
                )
            for prop, value in [
                (3, width),
                (4, height),
                (5, fps),
                (cv2.CAP_PROP_BUFFERSIZE, 1),
            ]:
                cap.set(prop, value)
            while not self.stop.is_set():
                ok, frame = cap.read()
                if not ok:
                    raise RuntimeError("Camera disconnected or busy")
                self.latest = monotonic(), cv2.flip(frame, 1)
        finally:
            cap.release()

    def infer(self) -> None:
        """Serialize VIDEO timestamps, gestures and edits, never waiting for display."""
        import mediapipe as mp

        harp = Harp()
        previous: dict[int, Hand] = {}
        stamps: deque[float] = deque(maxlen=60)
        costs: deque[float] = deque(maxlen=120)
        last = -1
        with detector() as task:
            while not self.stop.is_set():
                item = self.latest
                if item is None or int(item[0] * 1000) <= last:
                    self.stop.wait(0.001)
                    continue
                t, frame = item
                last = int(t * 1000)
                h, w = frame.shape[:2]
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                start = monotonic()
                result = task.detect_for_video(image, last)
                costs.append((monotonic() - start) * 1000)
                stamps.append(t)
                raw = [
                    tuple(complex(p.x * w / h, p.y) for p in hand)
                    for hand in result.hand_landmarks
                ]
                hands = associate(previous, raw)
                if any(
                    abs(hand[0] - previous[i][0]) > 0.32
                    for i, hand in hands.items()
                    if i in previous
                ):
                    harp.update({}, t)
                previous = hands
                try:
                    while True:
                        harp.edit(self.commands.get_nowait() == "clear")
                except Empty:
                    pass
                self.audio.play(harp.update(hands, t))
                fps = (len(stamps) - 1) / max(0.001, t - stamps[0])
                snapshot = Harp(
                    deepcopy(harp.wires),
                    deepcopy(harp.pins),
                    draft=harp.draft,
                    locked=harp.locked,
                    events=harp.events.copy(),
                )
                self.scene = Scene(
                    frame, hands, snapshot, t, fps, *np.percentile(costs, [50, 95])
                )

    def close(self) -> None:
        self.stop.set()
        for thread in self.threads:
            if thread.ident is not None:
                thread.join(2)
