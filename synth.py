"""Fractional-delay Karplus-Strong voices and a dedicated blocking audio writer."""

import traceback
from collections import deque
from math import pi
from multiprocessing import get_context
from multiprocessing.queues import Queue
from multiprocessing.synchronize import Event
from queue import Empty, Full
from time import monotonic

import numpy as np
from numpy.typing import NDArray

Samples = NDArray[np.float32]
POLY = 12


def hz(note: int) -> float:
    return 440.0 * 2 ** ((note - 69) / 12)


class Voice:
    """Stream a pluck using contiguous delay history and vector feedback spans."""

    def __init__(self, note: int, v: float, fs: int, rng: np.random.Generator) -> None:
        f = hz(note)
        delay = fs / f - 0.5
        self.n = n = int(delay)
        r = delay - n
        gain = 10 ** (-3 / (f * (1.5 + 1.8 * v)))
        self.a, self.b, self.c = (0.5 * gain * (1 - r), 0.5 * gain, 0.5 * gain * r)
        # A randomized fundamental phase with controlled minimum energy avoids weak notes.
        spectrum = np.fft.rfft(rng.standard_normal(n))
        spectrum[0] = 0
        spectrum[1] = np.sqrt(n) * np.exp(2j * pi * rng.random())
        spectrum /= np.sqrt(
            1 + (np.fft.rfftfreq(n, 1 / fs) / (850 + 8000 * v * v)) ** 4
        )
        burst = np.fft.irfft(spectrum, n)
        burst *= (0.035 + 0.135 * v) / burst.std()
        self.history = np.r_[burst[-2:], burst].astype("f")
        self.age = 0
        self.fs = fs
        self.end = int(3.6 * fs)

    def render(self, count: int) -> Samples:
        """Read the excitation first, feeding back at most one period at a time."""
        n = self.n
        buf = np.empty(n + 2 + count, "f")
        buf[: n + 2] = self.history
        for i in range(0, count, n):
            j = min(i + n, count)
            buf[n + 2 + i : n + 2 + j] = (
                self.a * buf[i + 2 : j + 2]
                + self.b * buf[i + 1 : j + 1]
                + self.c * buf[i:j]
            )
        self.history[:] = buf[count:]
        out = buf[2 : 2 + count]
        if self.age < 0.002 * self.fs or self.age + count > self.end - 0.01 * self.fs:
            t = np.arange(count) + self.age
            out *= np.clip(
                np.minimum(t / (0.002 * self.fs), (self.end - t) / (0.01 * self.fs)),
                0,
                1,
            )
        self.age += count
        return out


class Mixer:
    """Bound polyphony and ramp stolen voices to zero over one block."""

    def __init__(self, fs: int, block: int, seed: int | None = None) -> None:
        self.fs, self.block = fs, block
        self.rng = np.random.default_rng(seed)
        self.voices: deque[Voice] = deque()
        self.fade = np.linspace(1, 0, block, dtype="f")

    def render(self, hits: list[tuple[int, float]]) -> Samples:
        out = np.zeros(self.block, "f")
        for note, v in hits[-POLY:]:
            if len(self.voices) >= POLY:
                out += self.voices.popleft().render(self.block) * self.fade
            self.voices.append(Voice(note, v, self.fs, self.rng))
        for voice in self.voices:
            out += voice.render(self.block)
        while self.voices and self.voices[0].age >= self.voices[0].end:
            self.voices.popleft()
        return 0.93 * np.tanh(0.72 * out)


def writer(
    q: Queue, status: Queue, stop: Event, fs: int, block: int, device: int | None
) -> None:
    """Run in a spawned process so vision and GUI do not hold the audio GIL."""
    try:
        import sounddevice as sd

        mix = Mixer(fs, block)
        channels = min(
            2, int(sd.query_devices(device, "output")["max_output_channels"])
        )
        errors = 0
        with sd.OutputStream(
            samplerate=fs,
            channels=channels,
            dtype="float32",
            device=device,
            blocksize=block,
            latency="low",
        ) as stream:
            status.put(f"{fs} Hz / {stream.latency * 1000:.1f} ms")
            while not stop.is_set():
                hits = []
                for _ in range(8):
                    try:
                        stamp, batch = q.get_nowait()
                    except Empty:
                        break
                    if monotonic() - stamp < 0.12:
                        hits.extend(batch)
                data = mix.render(hits)
                if stream.write(np.repeat(data[:, None], channels, axis=1)):
                    errors += 1
                    if errors == 1 or errors % 10 == 0:
                        status.put(f"Underruns >= {errors}")
    except Exception:  # noqa: BLE001 - relay worker failures with traceback
        status.put("ERROR " + traceback.format_exc())


class Audio:
    """Nonblocking producer. A saturated queue drops new batches."""

    def __init__(self, fs: int, block: int, device: int | None) -> None:
        ctx = get_context("spawn")
        self.q, self.status, self.stop = ctx.Queue(8), ctx.Queue(), ctx.Event()
        self.process = ctx.Process(
            target=writer,
            args=(self.q, self.status, self.stop, fs, block, device),
            daemon=True,
        )
        self.info = "Starting audio"
        self.dropped = 0

    def play(self, hits: list[tuple[int, float]]) -> None:
        if hits:
            try:
                self.q.put_nowait((monotonic(), hits))
            except Full:
                self.dropped += 1

    def poll(self) -> None:
        try:
            while True:
                self.info = self.status.get_nowait()
                if self.info.startswith("ERROR"):
                    raise RuntimeError(self.info)
        except Empty:
            if not self.process.is_alive():
                raise RuntimeError("Audio exited. Check the output device.")

    def close(self) -> None:
        self.stop.set()
        self.process.join(2)
        if self.process.is_alive():
            self.process.terminate()
            self.process.join(1)
        self.q.cancel_join_thread()
        self.q.close()
        self.status.close()
