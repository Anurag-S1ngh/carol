import pathlib
import subprocess
import tempfile
import unittest
from unittest import mock

import numpy as np

from app import night, season, store, waiting
from music import melody
from music.bend import RATE
from tests.test_night import voice
from tests.test_waiting import world
from tests.threads import ALL, NOW

TONES = {"band": 200, 1: 440, 2: 700}


def heard(file):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", file, "-f", "f32le", "-ac", "1", "-ar", str(RATE), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype="<f4")


def tones_in(audio):
    loud = np.abs(np.fft.rfft(audio)) / len(audio) * 2
    at = np.fft.rfftfreq(len(audio), 1 / RATE)
    return {who for who, hz in TONES.items() if loud[np.abs(at - hz) < 5].max() > 0.03}


class Season(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.data = pathlib.Path(folder.name)
        (self.data / "audio").mkdir()

    def show(self, run, *singers, seconds=1):
        """A programme whose singers each hum one tone."""
        def hum(who, name):
            t = np.arange(RATE * seconds) / RATE
            night.save(0.1 * np.sin(2 * np.pi * TONES[who] * t), self.data / f"audio/r{run}-{name}.mp3")
            return f"/audio/r{run}-{name}.mp3"
        return {"band": hum("band", "band"), "singers": [
            {"id": f"w{n}", "alone": hum(n, f"w{n}-alone"),
             "refrain_parts": {p: hum(n, f"w{n}-{p}") for p in set(melody.parts_for(max(2, len(singers))))}}
            for n in singers]}

    def test_you_hear_them_come_and_go(self):
        for run, singers in enumerate([(1,), (1,), (1, 2), (2,), (), ()], 1):
            season.keep(self.data, run, self.show(run, *singers))
        self.assertEqual(season.choirs(self.data), [(1, [1]), (3, [1, 2]), (4, [2]), (5, [])])
        whole = heard(season.whole(self.data))
        self.assertAlmostEqual(len(whole) / RATE, 4, delta=0.5)
        quarters = [part[len(part) // 4: -len(part) // 4] for part in np.array_split(whole, 4)]
        self.assertEqual([tones_in(q) for q in quarters],
                         [{"band", 1}, {"band", 1, 2}, {"band", 2}, {"band"}])

    def test_a_season_does_not_begin_with_nobody(self):
        season.keep(self.data, 1, self.show(1))
        self.assertEqual(season.choirs(self.data), [])
        self.assertFalse(season.whole(self.data).exists())


class Nightly(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.data, self.db = pathlib.Path(folder.name), store.connect(":memory:")
        self.addCleanup(self.db.close)
        self.gmail, ask, _ = world([ALL[0]])
        waiting.find(self.db, self.gmail, ask, NOW)
        waiting.confirm(self.db, 1, NOW)

    def test_each_night_adds_its_choir_but_never_costs_the_show(self):
        self.assertTrue(night.rehearse(self.db, self.data, voice, None, self.gmail, NOW))
        self.assertEqual(season.choirs(self.data), [(1, [1])])
        with mock.patch.object(season, "keep", side_effect=OSError("something private")):
            self.assertTrue(night.rehearse(self.db, self.data, voice, None, self.gmail, NOW))
        log = [tuple(r) for r in self.db.execute("select kind, detail from event where kind like 'season%'")]
        self.assertEqual(log, [("season recording failed", "OSError")])

    def test_the_stage_has_no_season(self):
        self.assertTrue(night.rehearse(self.db, self.data, voice, None, None, NOW))
        self.assertEqual(season.choirs(self.data), [])
