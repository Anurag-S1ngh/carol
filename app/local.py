"""Stand-in voices for trying Carol on a Mac without any account."""
import pathlib
import re
import subprocess
import tempfile

import soundfile

from app.night import AUNT, VOICES

MAC = dict(zip(VOICES, ["Daniel", "Samantha", "Rishi", "Karen", "Evan (Enhanced)", "Moira",
                        "Aman (English (India))", "Tessa"]))
MAC[AUNT] = "Ava (Premium)"
RECORDED = pathlib.Path(__file__).resolve().parent.parent / "cast" / "voices"


def recording(text, voice):
    """Where the invented cast's line would be, if it was recorded ahead of time."""
    words = "-".join(re.findall(r"[a-z]+", text.lower().replace("'", "").replace("’", "")))
    return RECORDED / f"{voice.split('-')[2]}-{words}.ogg"


def speak(text, voice):
    if recording(text, voice).exists():
        return soundfile.read(recording(text, voice))[0]
    with tempfile.TemporaryDirectory() as folder:
        path = f"{folder}/line.wav"
        subprocess.run(["say", "-v", MAC[voice], "-o", path, "--data-format=LEI16@24000", text],
                       check=True, timeout=30)
        return soundfile.read(path)[0]


speak.label = "stand-in recording"
