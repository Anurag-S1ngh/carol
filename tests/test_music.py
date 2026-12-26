import unittest

import numpy as np

from music.bend import RATE, loudness, mix, sing
from music.melody import PARTS, REFRAIN_BEATS, fit_octave, note_track, parts_for
from music.pitch import cents_off


def buzz(hz=180.0, seconds=2.0):
    """An invented voice: a wobbling buzz with a silent lead-in and tail."""
    t = np.arange(int(RATE * seconds)) / RATE
    phase = 2 * np.pi * np.cumsum(hz * (1 + 0.05 * np.sin(2 * np.pi * 3 * t))) / RATE
    voice = sum(np.sin(k * phase) / k for k in range(1, 12)) * 0.1
    quiet = np.zeros(RATE // 4)
    return np.concatenate([quiet, voice, quiet])


class PitchTable(unittest.TestCase):
    def test_edges(self):
        for days, cents in [(0, 0), (6, 0), (7, 25), (29, 25), (30, 50),
                            (89, 50), (90, 90), (4000, 90)]:
            self.assertEqual(cents_off(days), cents, days)

    def test_negative_days_is_an_error(self):
        with self.assertRaises(ValueError):
            cents_off(-1)

    def test_singers_alternate_sharp_and_flat(self):
        self.assertEqual([cents_off(40, seat) for seat in range(4)], [50, -50, 50, -50])


class Melody(unittest.TestCase):
    def test_every_part_has_a_note_for_every_beat(self):
        for name, notes in PARTS.items():
            self.assertEqual(len(notes), len(REFRAIN_BEATS), name)

    def test_parts_by_singers_left(self):
        self.assertEqual(parts_for(4), ["soprano", "alto", "tenor", "bass"])
        self.assertEqual(parts_for(3), ["soprano", "alto", "bass"])
        self.assertEqual(parts_for(2), ["soprano", "bass"])
        self.assertEqual(parts_for(1), ["soprano"])
        self.assertEqual(parts_for(0), [])

    def test_octave_moves_whole_tune_near_the_voice(self):
        low = fit_octave(PARTS["soprano"], 110.0)
        self.assertEqual({a - b for a, b in zip(PARTS["soprano"], low)}, {24})

    def test_cents_shift_the_track(self):
        flat = note_track([69], [1], 100, -100)
        self.assertAlmostEqual(flat[50], 440 * 2 ** (-1 / 12), places=3)


class Singing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts = {n: sing(buzz(), notes, REFRAIN_BEATS, 4.0) for n, notes in PARTS.items()}

    def test_all_parts_same_length_and_loudness(self):
        self.assertEqual({len(a) for a in self.parts.values()}, {4 * RATE})
        levels = [loudness(a) for a in self.parts.values()]
        self.assertLess(max(levels) / min(levels), 1.1)

    def test_four_voices_do_not_distort(self):
        self.assertLess(np.abs(mix(list(self.parts.values()))).max(), 0.8)

    def test_sung_pitch_lands_near_the_note(self):
        for cents in (0, 90):
            audio = sing(buzz(), [57], [1], 2.0, cents)
            middle = audio[RATE // 2: RATE // 2 + RATE] * np.hanning(RATE)
            spectrum = np.abs(np.fft.rfft(middle, RATE * 8))
            band = slice(150 * 8, 300 * 8)
            heard = (np.argmax(spectrum[band]) + 150 * 8) / 8
            wanted = 220 * 2 ** (cents / 1200)
            self.assertLess(abs(1200 * np.log2(heard / wanted)), 15)

    def test_silence_is_an_error_not_a_noise(self):
        with self.assertRaises(ValueError):
            sing(np.zeros(RATE), [60], [1], 1.0)


if __name__ == "__main__":
    unittest.main()
