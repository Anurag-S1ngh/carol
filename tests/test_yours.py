"""A visitor's own Gmail. Their browser reads it. This server must never see it."""
import json
import pathlib
import shutil
import subprocess
import tempfile
import unittest
import unittest.mock
import urllib.request

import numpy as np

from app import night, server, songs, yours
from tests.test_night import voice
from tests.test_server import call, running

ROOT = pathlib.Path(__file__).resolve().parent.parent


class Rules(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "needs Node.js")
    def test_who_is_waiting_and_what_counts_as_a_reply(self):
        """tests/gmail_rules.mjs, against the very file the browser runs."""
        done = subprocess.run(["node", "--test", "tests/gmail_rules.mjs", "tests/scarf_rules.mjs"], cwd=ROOT, capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)


class Songs(unittest.TestCase):
    def test_every_song_a_visitor_could_need_was_sung_ahead_of_time(self):
        for name, _, _, text, part, cents, _ in yours.clips():
            self.assertTrue(songs.path(f"aura-2-{name}-en", text, part, cents).is_file(), (name, text, part, cents))

    def test_every_choir_size_has_a_voice_for_every_part(self):
        have = {}
        for name, _, kind, *_ in yours.clips():
            have.setdefault(name, set()).add(kind)
        for size, voices in yours.SEATS.items():
            self.assertEqual(len(voices), size)
            for seat, name in enumerate(voices):
                self.assertLessEqual({"solo", "alone", *night.parts_needed(seat, size)}, have[name])


class Door(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.data = pathlib.Path(folder.name)
        cls.asked = []

        def speak(text, who):
            cls.asked.append(text)
            return voice(text, who)
        cls.speak = staticmethod(speak)
        with unittest.mock.patch.object(night, "mix", lambda *_, **__: np.zeros(2400)):  # the mixing has its own tests
            cls.made = yours.make(cls.data, speak)
        cls.first = len(cls.asked)
        site = running(server.create_app("stage", cls.data, google="pretend-client"))
        cls.base = site.__enter__()
        cls.addClassCleanup(site.__exit__, None, None, None)

    def test_the_songs_are_the_same_for_everyone_and_all_can_be_played(self):
        code, found, _ = call(self.base + "/api/yours")
        self.assertEqual(code, 200)
        self.assertEqual(found, json.loads(json.dumps(self.made)))
        text = json.dumps(found)
        urls = {piece for piece in text.split('"') if piece.startswith("/audio/")}
        self.assertGreater(len(urls), 60)
        for url in urls:
            self.assertEqual(call(self.base + url)[0], 200, url)

    def test_making_them_again_costs_nothing(self):
        yours.make(self.data, self.speak)
        self.assertEqual(len(self.asked), self.first)

    def test_only_the_front_door_may_talk_to_google_and_only_when_it_is_switched_on(self):
        policy = lambda url: urllib.request.urlopen(url).headers["Content-Security-Policy"]
        self.assertIn("https://gmail.googleapis.com", policy(self.base + "/"))
        self.assertNotIn("unsafe", policy(self.base + "/"))
        for path in ("/stage-door", "/connect", "/leaflet", "/api/programme"):
            self.assertNotIn("google", policy(self.base + path), path)
        with tempfile.TemporaryDirectory() as data, running(server.create_app("stage", data)) as plain:
            self.assertNotIn("google", policy(plain + "/"))
            self.assertEqual(call(plain + "/api/programme")[1]["google"], "")
            self.assertEqual(call(plain + "/api/yours")[0], 503)

    def test_the_server_has_no_way_to_be_given_mail(self):
        for path in ("/api/yours", "/api/yours/check", "/api/connect"):
            self.assertIn(call(self.base + path, {"mail": "x"})[0], (404, 405), path)
        script = (ROOT / "web" / "gmail.js").read_text()
        self.assertNotRegex(script, r"/api/|localStorage|sessionStorage|gmail\.(send|modify|compose|readonly)|method:")

    def test_home_never_signs_a_visitor_in(self):
        with self.assertRaises(ValueError):
            server.create_app("home", self.data, gmail=lambda *a: None, speak=voice, google="pretend-client")


if __name__ == "__main__":
    unittest.main()
