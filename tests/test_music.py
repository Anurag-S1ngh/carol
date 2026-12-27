import unittest

import numpy as np

from music import band, syllables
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
        self.assertEqual({a - b for a, b in zip(PARTS["soprano"], low)}, {12})

    def test_cents_shift_the_track(self):
        flat = note_track([69], [1], 100, -100)
        self.assertAlmostEqual(flat[50], 440 * 2 ** (-1 / 12), places=3)


def hums(starts, seconds):
    """Pitch and tone for an invented line: one loud hump per start, quiet between."""
    frames = int(seconds / syllables.FRAME)
    loud = np.full(frames, 1e-6)
    for at in starts:
        t = (np.arange(frames) * syllables.FRAME - at) / 0.05
        loud += np.exp(-t ** 2)
    return np.full(frames, 150.0), np.tile(loud[:, None], (1, 513))


class Syllables(unittest.TestCase):
    def test_count(self):
        for text, number in [("Answer us, answer us, we are still waiting here.", 12),
                             ("I only asked you for the wedding photos", 11),
                             ("You said you'd call me back in September", 10),
                             ("Could you send the recipe before my soup gets cold", 13),
                             ("I wrote a little letter", 7), ("", 0)]:
            self.assertEqual(syllables.count(text), number, text)

    def test_every_syllable_gets_a_note(self):
        for number in range(1, 20):
            at = syllables.starts(PARTS["soprano"], REFRAIN_BEATS, number)
            self.assertEqual(len(at), number)
            self.assertEqual(at[0], 0)
            self.assertTrue(all(a < b for a, b in zip(at, at[1:])))

    def test_twelve_syllables_hold_the_last_word(self):
        at = syllables.starts(PARTS["soprano"], REFRAIN_BEATS, 12)
        self.assertEqual(at, [0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12])

    def test_all_parts_change_syllable_together(self):
        """Or four singers would say the same word at different times."""
        number = syllables.count("Answer us, answer us, we are still waiting here.")
        self.assertEqual(len({tuple(syllables.starts(n, REFRAIN_BEATS, number))
                              for n in PARTS.values()}), 1)

    def test_finds_uneven_syllables(self):
        spoken = [0.2, 0.45, 0.6, 1.1, 1.3]
        found = syllables.find(*hums(spoken, 1.6), 5)
        for (start, end), at in zip(found, spoken):
            self.assertLess(start * syllables.FRAME, at)
            self.assertLess(at - 0.12, start * syllables.FRAME)
            self.assertGreater(end * syllables.FRAME, at)

    def test_weak_half_of_a_word_comes_late(self):
        self.assertEqual(syllables.swing("answer me", [0, 100, 200], 300), [0, 135, 200])
        self.assertEqual(syllables.swing("until you", [0, 100, 200], 300), [0, 100, 200])

    def test_commas(self):
        self.assertEqual(syllables.pauses("Answer us, answer us, we are still waiting here."), {3, 6})
        self.assertEqual(syllables.pauses("I only asked you"), set())

    def test_a_comma_is_a_pause_not_a_missing_syllable(self):
        spoken = [0.1, 0.3, 0.5, 1.0, 1.2, 1.4]
        found = syllables.find(*hums(spoken, 1.7), 6, {3})
        self.assertEqual([round((a + b) / 2 * syllables.FRAME, 1) for a, b in found], spoken)

    def test_a_real_silence_keeps_syllables_in_their_own_phrase(self):
        pitch, tone = hums([0.1, 0.35, 0.9, 1.15], 1.4)  # "answer us, answer us" with "-swer us" run together
        pitch[90:160] = 0
        found = syllables.find(pitch, tone, 6, {3})
        self.assertEqual([a * syllables.FRAME < 0.6 for a, _ in found], [True] * 3 + [False] * 3)

    def test_gives_up_on_a_drone(self):
        self.assertIsNone(syllables.find(np.full(200, 150.0), np.ones((200, 513)), 9))

    def test_a_single_hump_is_one_syllable_or_a_shrug(self):
        level = -30 + 30 * np.hanning(60)
        self.assertEqual(len(syllables.humps_in(level, 1)), 1)
        self.assertIsNone(syllables.humps_in(level, 2))

    def test_vowels_land_on_the_beat(self):
        found = syllables.find(*hums([0.2, 0.45, 0.6, 1.1], 1.4), 4)
        onsets = [40, 140, 240, 340]
        at = syllables.warp(found, onsets, 500, 550, 280)
        self.assertTrue((np.diff(at) >= 0).all())
        for onset, (start, _) in zip(onsets, found):
            self.assertAlmostEqual(at[onset], start, delta=1)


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

    def test_a_line_with_unclear_syllables_is_still_sung(self):
        audio = sing(buzz(), PARTS["alto"], REFRAIN_BEATS, 4.0, 0, "one two three four five")
        self.assertEqual(len(audio), 4 * RATE)
        self.assertTrue(np.isfinite(audio).all())

    def test_silence_is_an_error_not_a_noise(self):
        with self.assertRaises(ValueError):
            sing(np.zeros(RATE), [60], [1], 1.0)


class Band(unittest.TestCase):
    def test_the_amen_ends_in_silence(self):
        music = band.amen()
        self.assertLess(np.abs(music).max(), 0.5)
        self.assertLess(np.abs(music[-RATE // 20:]).max(), 0.001)

    def test_band_is_exact_in_length_and_sits_under_the_voices(self):
        music = band.play(6)
        self.assertEqual(len(music), 6 * RATE)
        self.assertLess(loudness(music), 0.6 * loudness(sing(buzz(), PARTS["alto"], REFRAIN_BEATS, 6.0)))

    def test_four_voices_and_the_band_do_not_distort(self):
        voices = [band.hall(sing(buzz(), notes, REFRAIN_BEATS, 4.0)) for notes in PARTS.values()]
        self.assertLess(np.abs(mix(voices + [band.play(4)])).max(), 0.95)

    def test_the_last_chord_has_its_third(self):
        music = band.play(10, ring=1)
        self.assertEqual(len(music), 11 * RATE)
        last = np.abs(np.fft.rfft(music[int(8.7 * RATE): int(9.7 * RATE)] * np.hanning(RATE)))  # one bin is 1 Hz
        root, note, gap = (last[int(at) - 3: int(at) + 4].max() for at in (146.8, 185, 165))
        self.assertGreater(note, root / 10)
        self.assertGreater(note, gap * 10)

    def test_tuba_and_bells_keep_out_of_the_words(self):
        for sound in (band.tuba(38, RATE // 2), band.sleigh(RATE // 4)):
            power = np.abs(np.fft.rfft(sound)) ** 2
            at = np.fft.rfftfreq(len(sound), 1 / RATE)
            self.assertLess(power[(at > 1000) & (at < 4000)].sum(), 0.01 * power.sum())

    def test_the_hall_keeps_the_length(self):
        dry = sing(buzz(), [57], [1], 2.0)
        self.assertEqual(len(band.hall(dry)), len(dry))


if __name__ == "__main__":
    unittest.main()
