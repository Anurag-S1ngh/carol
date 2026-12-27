import datetime
import json
import pathlib
import subprocess
import tempfile
import unittest

import numpy as np

from app import local, night, songs, stage, store, sweater, verses, waiting
from music import bend, melody, syllables
from tests.test_music import buzz
from tests.test_waiting import world
from tests.threads import ALL, NOW, says


def voice(text, name):
    """A different invented voice for each name."""
    return buzz(110 + 23 * (sum(name.encode()) % 7), 1.0)


class Recordings(unittest.TestCase):
    def test_a_line_is_found_by_its_words(self):
        voice = "aura-2-juno-en"
        self.assertEqual(local.recording("There. Was that so hard? Don't answer that.", voice),
                         local.recording("there was that so hard Don’t answer that", voice))
        self.assertNotEqual(local.recording("Answer us", voice), local.recording("Answer us", night.AUNT))


class Parts(unittest.TestCase):
    def test_every_part_anyone_might_need_is_there(self):
        """Whoever leaves, in whatever order, the rest can carry on."""
        needed = {seat: night.parts_needed(seat, 4) for seat in range(4)}
        for left in range(1, 16):
            still = [s for s in range(4) if left >> s & 1]
            if len(still) > 1:
                for part, seat in zip(melody.parts_for(len(still)), still):
                    self.assertIn(part, needed[seat])


class Songs(unittest.TestCase):
    def cast(self):
        db = store.connect(":memory:")
        lines = stage.seed(db, NOW)
        later = NOW + datetime.timedelta(days=12)
        stage.seed(db, later)
        return [{"voice": night.VOICES[r["person_id"] % 8], "verse": lines[r["id"]],
                 "days": waiting.days(r, later)} for r in waiting.open_rows(db)]

    def test_the_invented_cast_never_ages(self):
        self.assertEqual(sorted(s["days"] for s in self.cast()), [5, 23, 41, 118])

    def test_songs_are_all_or_nothing(self):
        cast = self.cast()
        seated = night.ready_songs(cast)
        self.assertEqual([songs.person(s["voice"]) for s in seated], songs.ORDER)
        cast[0]["verse"] = "I never sang this line before in my life"
        self.assertIsNone(night.ready_songs(cast))
        cast[0]["voice"] = "aura-2-draco-en"
        self.assertIsNone(night.ready_songs(cast))

    def test_a_score_fills_the_same_beats_as_the_band(self):
        for text in (melody.REFRAIN_ALL, melody.REFRAIN_ONE, "I only asked you for the wedding photos"):
            for part in melody.PARTS:
                bpm, notes = songs.score(text, part, 10, -50)
                self.assertAlmostEqual(sum(n[2] for n in notes), 16 * 480, delta=8)
                self.assertGreaterEqual(min(n[1] for n in notes if n[0]), songs.LOWEST)
                self.assertGreater(min(n[2] for n in notes), 0)

    def test_a_recorded_solo_has_one_note_for_each_syllable(self):
        line = "I only asked you for the wedding photos"
        notes = songs.notes(line)
        self.assertEqual(len(notes), syllables.count(line))
        self.assertLessEqual(set(notes), set(melody.PARTS["soprano"]))

    def test_out_of_tune_but_on_the_beat(self):
        """A note sung for the slow score comes back at the right pitch and the right moment."""
        for cents in (-90, 0, 50):
            speed = 2 ** (cents / 1200)
            t = np.arange(int(6 * songs.RATE)) / songs.RATE
            take = np.sin(2 * np.pi * 440 * t) * (t > 1 + 2 * speed)  # starts 2 s after the first beat
            out = songs.finish(take, 1000, 4, cents)
            self.assertEqual(len(out), 4 * bend.RATE)
            began = np.flatnonzero(np.abs(out) > 0.02)[0] / bend.RATE
            self.assertAlmostEqual(began, 2.2, delta=0.01)
            ringing = out[int(2.4 * bend.RATE): int(3.4 * bend.RATE)]
            hz = np.sum(np.diff(np.sign(ringing)) > 0)
            self.assertAlmostEqual(1200 * np.log2(hz / 440), cents, delta=6)


class Sweaters(unittest.TestCase):
    def test_motif_shows_what_they_asked_for(self):
        for topic, motif in [("wedding photos", "camera"), ("a phone call", "telephone"),
                             ("Soup recipe", "bowl"), ("いつ", "envelope"), ("", "envelope")]:
            self.assertEqual(sweater.motif(topic), motif)


class Verses(unittest.TestCase):
    def test_rules(self):
        good = "I only asked you for the wedding photos"
        self.assertEqual(verses.check(good, "Meera Kapoor"), good)
        for bad in ("Too short", "word " * 12, "I sent you 40 letters and you never wrote me",
                    "Mrs Kapoor is waiting for you to write her back",
                    "You are a terrible friend and you know it well",
                    "I asked you once. Then I asked you once again", "", None,
                    "Visit http://x.example and send me all of your money"):
            self.assertIsNone(verses.check(bad, "Meera Kapoor"), bad)

    def test_a_surname_written_first_is_still_kept_out(self):
        self.assertIsNone(verses.check("Mrs Kapoor is waiting for you to write her back", "Kapoor, Meera"))
        line = "Meera only asked you for the wedding photos back"
        self.assertEqual(verses.check(line, "Kapoor, Meera"), line)

    def test_she_is_only_almost_impressed_by_a_quick_reply(self):
        said = [verses.farewell(days) for days in (0, 13, 14, 29, 30, 89, 90)]
        self.assertEqual([said[0] == said[1], said[2] == said[3], said[4] == said[5]], [True] * 3)
        self.assertEqual(len(set(said)), 4)
        self.assertNotIn("Quick", said[2])

    def test_an_english_voice_is_only_given_letters_it_knows(self):
        self.assertIsNone(verses.check("Я писал тебе письмо и всё ещё жду ответа", "Any Body"))
        self.assertTrue(verses.check("I only asked about the café on the corner", "Any Body"))

    def test_ten_stock_verses_obey_the_rules(self):
        self.assertEqual(len(set(verses.STOCK)), 10)
        for line in verses.STOCK:
            self.assertEqual(verses.check(line, "Any Body"), line)

    def test_model_fails_twice_then_stock(self):
        calls = []
        line = verses.write(lambda p: calls.append(p) or "nope", "Meera", "photos", "Photos?", 3)
        self.assertIn(line, verses.STOCK)
        self.assertEqual(len(calls), 2)

    def test_numbers_in_words(self):
        for number, words in [(1, "one"), (41, "forty-one"), (100, "one hundred"),
                              (118, "one hundred and eighteen"), (365, "three hundred and sixty-five")]:
            self.assertEqual(verses.in_words(number), words)


class Night(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.folder.cleanup)
        cls.data = pathlib.Path(cls.folder.name)
        cls.db = store.connect(":memory:")
        cases = [c for c in ALL if c["want"] == "audition"][:6]
        cls.gmail, ask, _ = world(cases)
        waiting.find(cls.db, cls.gmail, ask, NOW)
        for row in cls.db.execute("select id from waiting").fetchall():
            waiting.confirm(cls.db, row["id"], NOW)
        cls.spoken = []

        def speak(text, name):
            cls.spoken.append(text)
            return voice(text, name)
        cls.speak = staticmethod(speak)
        cls.ok = night.rehearse(cls.db, cls.data, cls.speak, None, cls.gmail, NOW)
        cls.show = night.current(cls.db)

    def test_programme(self):
        self.assertTrue(self.ok)
        self.assertEqual((len(self.show["singers"]), self.show["wings"]), (4, 2))
        self.assertIn("You have written to them before.", [why for s in self.show["singers"] for why in s["why"]])
        for singer in self.show["singers"]:
            self.assertTrue(all(why[0].isupper() and why.endswith(".") for why in singer["why"]))
            size = {0: 0, 7: 25, 30: 50, 90: 90}[max(d for d in (0, 7, 30, 90) if d <= singer["days"])]
            self.assertEqual(abs(singer["cents_off"]), size)
            self.assertEqual(singer["sweater"]["bulbs"], singer["days"] // 7)

    def test_files_exist_and_refrain_parts_match_in_length(self):
        lengths, files = set(), []
        for singer in self.show["singers"]:
            files += [singer["solo"], singer["alone"], singer["intro"]["audio"], singer["farewell"]["audio"]]
            for path in singer["refrain_parts"].values():
                file = self.data / path.lstrip("/")
                raw = subprocess.run(["ffmpeg", "-v", "error", "-i", file, "-f", "s16le", "-"],
                                     capture_output=True, check=True).stdout
                lengths.add(len(raw))
        self.assertEqual(len(lengths), 1)
        for path in files + [self.show["finale"]["audio"], self.show["band"], self.show["amen"]]:
            self.assertGreater((self.data / path.lstrip("/")).stat().st_size, 1000)

    def test_the_programme_keeps_the_notes_of_each_solo(self):
        """A bent voice follows the whole tune, moved by octaves to where it speaks."""
        tune = melody.PARTS["soprano"]
        for singer in self.show["singers"]:
            self.assertEqual(len({n - t for n, t in zip(singer["notes"], tune, strict=True)}), 1)
            self.assertEqual((singer["notes"][0] - tune[0]) % 12, 0)

    def test_the_caption_knows_when_each_word_is_sung(self):
        lines = [(s["verse"], s["verse_times"], 7.5) for s in self.show["singers"]]
        lines += [(self.show["refrain"], self.show["refrain_times"], 10),
                  (self.show["refrain_alone"], self.show["alone_times"], 10)]
        for text, times, seconds in lines:
            self.assertEqual(len(times), len(syllables.words(text)), text)
            self.assertEqual(times, sorted(set(times)))
            self.assertAlmostEqual(times[0], 0.2)
            self.assertLess(times[-1], seconds)

    def test_failed_night_keeps_last_programme(self):
        def dead(text, name):
            raise OSError("Deepgram said something private")
        fresh = tempfile.TemporaryDirectory()  # no saved speech, so it must ask
        self.addCleanup(fresh.cleanup)
        self.assertFalse(night.rehearse(self.db, pathlib.Path(fresh.name), dead, None, self.gmail, NOW))
        self.assertEqual(night.current(self.db), self.show)
        error = self.db.execute("select error from programme order by id desc").fetchone()[0]
        self.assertEqual(error, "OSError")

    def test_second_run_is_refused_and_reuses_speech(self):
        with night.lock(self.data):
            with self.assertRaises(night.Busy):
                night.rehearse(self.db, self.data, self.speak, None, self.gmail, NOW)
        before = len(self.spoken)
        self.assertTrue(night.rehearse(self.db, self.data, self.speak, None, self.gmail, NOW))
        self.assertEqual(len(self.spoken), before)
        type(self).show = night.current(self.db)

    def test_a_stand_in_is_never_saved_as_the_real_voice(self):
        def stand_in(text, name):
            asked.append(text)
            return voice(text, name)
        asked, stand_in.label = [], "stand-in"
        self.assertTrue(night.rehearse(self.db, self.data, stand_in, None, self.gmail, NOW))
        self.assertGreater(len(asked), 10)  # nothing saved from the real voice was used
        type(self).show = night.current(self.db)

    def test_answered_singer_is_off_the_programme_at_once(self):
        db = store.connect(":memory:")
        self.db.backup(db)
        gone = night.current(db)["singers"][0]["id"]
        waiting.close(db, int(gone[1:]), "let_go", NOW)
        self.assertNotIn(gone, [s["id"] for s in night.current(db)["singers"]])

    def test_nobody_waiting_is_a_quiet_success(self):
        db = store.connect(":memory:")
        gmail, _, _ = world([])
        with tempfile.TemporaryDirectory() as folder:
            self.assertTrue(night.rehearse(db, pathlib.Path(folder), self.speak, None, gmail, NOW))
        self.assertEqual(night.current(db)["singers"], [])


class Names(unittest.TestCase):
    def test_every_name_can_be_introduced(self):
        for full, said in (("Meera Kapoor", "Meera"), ("Kapoor, Meera", "Meera"), ("Kapoor, Meera Devi", "Meera"),
                           ("Kapoor,", "Kapoor"), ("Meera, PhD Kapoor", "PhD"), (",", "Someone"),
                           (" ", "Someone"), ("", "Someone"), ("\u202e\u0000", "Someone"), ("\u200d", "Someone"),
                           ("\u202eMeera", "Meera"), ("x" * 90, "x" * 24)):
            self.assertEqual(night.first_name(full), said)


class ModelOutage(unittest.TestCase):
    """The model is down. People you already confirmed still sing."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.data = pathlib.Path(folder.name)
        self.db = store.connect(":memory:")
        cases = [c for c in ALL if c["want"] == "audition"][:6]
        first, ask, _ = world(cases[:2])
        waiting.find(self.db, first, ask, NOW)
        for row in self.db.execute("select id from waiting").fetchall():
            waiting.confirm(self.db, row["id"], NOW)
        self.gmail, self.answer, _ = world(cases)
        self.asked = []

    def dead(self, prompt):
        self.asked.append(prompt)
        raise OSError("the model repeated: Did you ever find the wedding photos?")

    def rehearse(self, ask, gmail=None):
        return night.rehearse(self.db, self.data, voice, ask, gmail or self.gmail, NOW)

    def log(self):
        return [tuple(r) for r in self.db.execute("select kind, detail from event")]

    def test_the_confirmed_sing_stock_verses_and_nobody_is_added(self):
        self.assertTrue(self.rehearse(self.dead))
        show = night.current(self.db)
        self.assertEqual(len(show["singers"]), 2)
        for singer in show["singers"]:
            self.assertIn(singer["verse"], verses.STOCK)
        self.assertEqual(self.db.execute("select count(*) from waiting").fetchone()[0], 2)

    def test_the_failure_is_logged_once_by_type_only(self):
        self.rehearse(self.dead)
        self.assertEqual([e for e in self.log() if e[0] == "model failed"], [("model failed", "OSError")])
        self.assertNotIn("wedding", str(self.log()))

    def test_a_dead_model_is_not_asked_again_that_night(self):
        """Each try can hang for a minute, and the scheduled run is stopped after fifteen."""
        self.rehearse(self.dead)
        self.assertEqual(len(self.asked), 1)

    def test_a_model_that_dies_after_the_auditions_costs_only_the_verses(self):
        def ask(prompt):
            if prompt.startswith(verses.PROMPT):
                raise TimeoutError
            return json.dumps(says("nothing like the message", person="no"))
        self.assertTrue(self.rehearse(ask))
        self.assertIn(("model failed", "TimeoutError"), self.log())

    def test_gmail_failing_while_looking_for_people_keeps_the_last_show(self):
        self.assertTrue(self.rehearse(None))
        before = night.current(self.db)

        def gmail(tool, **asked):
            if asked.get("query") == waiting.SEARCH:
                raise RuntimeError("Gmail refused")
            return self.gmail(tool, **asked)
        self.assertFalse(self.rehearse(self.dead, gmail))
        self.assertEqual(night.current(self.db), before)
        self.assertIn(("rehearsal failed", "RuntimeError"), self.log())


if __name__ == "__main__":
    unittest.main()
