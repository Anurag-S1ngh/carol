"""Stand-in voices for trying Carol on a Mac or Linux without any account."""
import pathlib
import re
import subprocess
import sys
import tempfile

import numpy as np
import soundfile

from app.night import AUNT, VOICES
from music import bend

MAC = dict(zip(VOICES, ["Daniel", "Samantha", "Rishi", "Karen", "Evan (Enhanced)", "Moira",
                        "Aman (English (India))", "Tessa"]))
MAC[AUNT] = "Ava (Premium)"
LINUX = dict(zip([*VOICES, AUNT], "m1 f1 m2 f2 m3 f3 m4 f4 f5".split()))  # espeak-ng: robotic, but free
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
        if sys.platform == "darwin":
            command = ["say", "-v", MAC[voice], "-o", path, "--data-format=LEI16@24000", text]
        else:
            command = ["espeak-ng", "-v", f"en-gb+{LINUX[voice]}", "-s", "150", "-w", path, "--", text]
        subprocess.run(command, check=True, timeout=30)
        audio, rate = soundfile.read(path)
    if rate == bend.RATE:
        return audio
    return np.interp(np.arange(0, len(audio), rate / bend.RATE), np.arange(len(audio)), audio)


speak.label = "stand-in recording"
