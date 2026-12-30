"""Offline acceptance tests. No camera, model download or audio device needed."""

import unittest
from time import monotonic

import numpy as np

from model import verify
from renderer import draw
from strings import (
    CAP,
    MAX,
    MIN,
    NOTES,
    Crossing,
    Hand,
    Harp,
    Pinch,
    Wire,
    label,
    pitch,
)
from synth import Mixer, Voice, hz
from tracker import Scene, associate


def hand(x: float, ratio: float = 0.2) -> Hand:
    """Minimal synthetic hand with a known palm span."""
    p = [complex(x, 0.5)] * 21
    p[5] -= 0.05
    p[17] += 0.05
    p[4] += ratio * 0.1j
    return tuple(p)


class GestureTests(unittest.TestCase):
    def test_hysteresis(self) -> None:
        p = Pinch()
        for t, r, expected in [
            (0, 0.2, False),
            (0.03, 0.34, False),
            (0.04, 0.2, False),
            (0.09, 0.22, True),
            (0.15, 0.4, True),
            (0.2, 0.51, True),
            (0.25, 0.6, False),
        ]:
            p.update(hand(0.2, r), t)
            self.assertEqual(p.down, expected)

    def test_creation_and_loss(self) -> None:
        harp = Harp()
        pair = {0: hand(0.2), 1: hand(0.7)}
        harp.update(pair, 0)
        harp.update(pair, 0.06)
        self.assertIsNotNone(harp.draft)
        harp.update({}, 0.08)
        self.assertIsNone(harp.draft)
        self.assertFalse(harp.wires)
        for cycle in range(CAP + 1):
            t = 0.1 + cycle * 0.24
            for offset, r in [
                (0, 0.2),
                (0.06, 0.2),
                (0.12, 0.6),
                (0.18, 0.6),
                (0.21, 0.6),
            ]:
                harp.update({0: hand(0.2, r), 1: hand(0.7, r)}, t + offset)
        self.assertEqual(len(harp.wires), CAP)
        self.assertEqual(harp.mode, "READY")
        self.assertAlmostEqual(harp.wires[0].a.imag, 0.51)
        harp.edit()
        self.assertEqual(len(harp.wires), CAP - 1)
        harp.edit(True)
        self.assertFalse(harp.wires)

    def test_swipe(self) -> None:
        harp = Harp([Wire(0.5 + 0.1j, 0.5 + 0.9j)])
        hits = [
            harp.update({0: hand(x, 0.7)}, i * 0.03)
            for i, x in enumerate([0.4, 0.6, 0.4, 0.6, 0.7, 0.4])
        ]
        self.assertEqual(list(map(len, hits)), [0, 1, 0, 0, 0, 1])

    def test_deadband(self) -> None:
        for x, count in [(0.5, 1), (1.2, 0)]:
            track, w = Crossing(), Wire(0j, 1 + 0j)
            hits = [
                track.step(w, complex(x, y), i * 0.03)
                for i, y in enumerate(
                    [-0.06, -0.002, 0.003, 0.009, -0.01, 0.012, -0.01, 0.01]
                )
            ]
            self.assertEqual(sum(h is not None for h in hits), count)

    def test_gap(self) -> None:
        w = Wire(0j, 1 + 0j)
        c = Crossing()
        c.step(w, 0.5 - 0.1j, 0)
        self.assertIsNone(c.step(w, 0.5 + 0.1j, 0.2))

    def test_identity(self) -> None:
        pair = {0: hand(0.1), 1: hand(0.9)}
        self.assertEqual(associate(pair, [pair[1], pair[0]]), pair)

    def test_scale(self) -> None:
        self.assertEqual((label(NOTES[0]), label(NOTES[-1])), ("C-2", "G-6"))
        self.assertEqual([pitch(x) for x in np.linspace(MAX, MIN, 24)], list(NOTES))
        self.assertEqual({n % 12 for n in NOTES}, {0, 2, 3, 7, 8})

    def test_canvas(self) -> None:
        t = monotonic()
        harp = Harp([Wire(0.3 + 0.2j, 0.9 + 0.8j, t, 0.5)])
        hands = {0: hand(0.4)}
        harp.update(hands, t)
        s = Scene(np.zeros((480, 640, 3), np.uint8), hands, harp, t, 30, 11, 14)
        for video in (True, False):
            self.assertEqual(draw(s, "test", 0, video).shape, (600, 1072, 3))

    def test_integrity(self) -> None:
        with self.assertRaises(ValueError):
            verify(b"broken")


class AudioTests(unittest.TestCase):
    def test_pitch(self) -> None:
        """Find local fundamental peak via zero-padded FFT and parabolic interpolation."""
        errors = []
        for fs in (44100, 48000):
            for note in NOTES:
                voice = Voice(note, 0.65, fs, np.random.default_rng(5))
                x = np.concatenate([voice.render(256) for _ in range(96)])
                spec = abs(np.fft.rfft(x * np.hanning(len(x)), 262144))
                f = hz(note)
                k = f * 262144 / fs
                lo, hi = int(k * 0.94), int(k * 1.06)
                i = lo + np.argmax(spec[lo:hi])
                a, b, c = spec[i - 1 : i + 2]
                self.assertGreater(b, 1.0)
                estimate = i + 0.5 * (a - c) / (a - 2 * b + c)
                errors.append(abs(1200 * np.log2(estimate / k)))
        print(f"Maximum pitch error {max(errors):.3f} cents")
        self.assertLess(max(errors), 5.0)

    def test_chunk_invariance(self) -> None:
        def voice() -> Voice:
            return Voice(75, 0.5, 48000, np.random.default_rng(1))

        v = voice()
        np.testing.assert_allclose(
            np.concatenate([v.render(n) for n in (128, 256, 512)]),
            voice().render(896),
            atol=1e-6,
        )

    def test_dynamics(self) -> None:
        def stats(v: float) -> tuple[float, float]:
            x = Voice(60, v, 48000, np.random.default_rng(7)).render(4096)
            power = abs(np.fft.rfft(x)) ** 2
            return float(x.std()), float(
                np.average(np.arange(len(power)), weights=power)
            )

        soft, loud = stats(0.05), stats(0.95)
        self.assertTrue(loud[0] > soft[0] and loud[1] > soft[1])

    def test_polyphony(self) -> None:
        m = Mixer(48000, 512, 1)
        for _ in range(4):
            x = m.render([(60, 1.0)] * 12)
            self.assertTrue(np.isfinite(x).all() and abs(x).max() <= 0.931)
            self.assertEqual(len(m.voices), 12)
        for _ in range(340):
            x = m.render([])
        self.assertFalse(m.voices)
        self.assertFalse(x.any())


if __name__ == "__main__":
    unittest.main()
