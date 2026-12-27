"""The stand-in voices, without needing any of them installed."""
import unittest
from unittest import mock

import numpy as np
import soundfile

from app import local
from app.night import AUNT, VOICES


class StandIn(unittest.TestCase):
    def speak(self, platform, rate):
        def run(command, **_):
            self.command = command
            path = next(part for part in command if part.endswith("line.wav"))
            soundfile.write(path, np.zeros(rate), rate)
        with mock.patch("app.local.sys.platform", platform), mock.patch("app.local.subprocess.run", run):
            return local.speak("Nobody recorded this line", AUNT)

    def test_linux_speech_is_brought_to_the_rate_the_singing_expects(self):
        self.assertEqual(len(self.speak("linux", 22050)), 24000)
        self.assertEqual(self.command[0], "espeak-ng")

    def test_mac_speech_is_left_alone(self):
        self.assertEqual(len(self.speak("darwin", 24000)), 24000)
        self.assertEqual(self.command[0], "say")

    def test_every_voice_has_a_different_stand_in(self):
        for voices in (local.MAC, local.LINUX):
            self.assertEqual(set(voices), {*VOICES, AUNT})
            self.assertEqual(len(set(voices.values())), len(voices))


if __name__ == "__main__":
    unittest.main()
