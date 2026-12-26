"""Stand-in voices for trying Carol on a Mac without any account."""
import subprocess
import tempfile

import soundfile

from app.night import AUNT, VOICES

MAC = dict(zip(VOICES, ["Moira", "Daniel", "Karen", "Fred", "Kathy", "Eddy (English (UK))",
                        "Flo (English (UK))", "Grandpa (English (US))"]))
MAC[AUNT] = "Grandma (English (UK))"


def speak(text, voice):
    with tempfile.TemporaryDirectory() as folder:
        path = f"{folder}/line.wav"
        subprocess.run(["say", "-v", MAC[voice], "-o", path, "--data-format=LEI16@24000", text],
                       check=True, timeout=30)
        return soundfile.read(path)[0]


speak.label = "stand-in voice"
