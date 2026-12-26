"""Stand-in voices for trying Carol on a Mac without any account."""
import subprocess
import tempfile

import soundfile

from app.night import AUNT, VOICES

MAC = dict(zip(VOICES, ["Daniel", "Samantha", "Rishi", "Karen", "Evan (Enhanced)", "Moira",
                        "Aman (English (India))", "Tessa"]))
MAC[AUNT] = "Ava (Premium)"


def speak(text, voice):
    with tempfile.TemporaryDirectory() as folder:
        path = f"{folder}/line.wav"
        subprocess.run(["say", "-v", MAC[voice], "-o", path, "--data-format=LEI16@24000", text],
                       check=True, timeout=30)
        return soundfile.read(path)[0]


speak.label = "stand-in voice"
