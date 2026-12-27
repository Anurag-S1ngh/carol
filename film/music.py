"""Writes public/music.m4a: Carol's own band and choir, laid out to fit the film. Run from the repo root."""
import pathlib
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
from music import band  # noqa: E402
from music.bend import RATE  # noqa: E402

LOOP, END, TOTAL = 10, 66.8, 73  # seconds: one refrain, when the Amen starts, the whole film
CHORUS = (1, 4)  # which refrains have the choir on top: as the singers arrive, and as one leaves
# How loud the bed is, from this second on: softer for the letter, almost nothing when nobody is left
LEVEL = [(0, .8), (24, .7), (32, .5), (37, .9), (50, .8), (55, .3), (59, .7), (66, .5)]

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", HERE / "public/chorus.m4a", "-f", "f32le", "-ac", "1", "-ar",
                      str(RATE), "-"], capture_output=True, check=True).stdout
chorus, tune = np.frombuffer(raw, dtype="<f4"), band.play(LOOP, ring=1)
chorus = chorus * (np.abs(tune).max() / np.abs(chorus).max())
out = np.zeros(TOTAL * RATE)


def lay(sound, second):
    start = int(second * RATE)
    piece = sound[:len(out) - start]
    out[start:start + len(piece)] += piece


for n in range(7):
    lay(chorus if n in CHORUS else tune, n * LOOP)
at = np.arange(len(out)) / RATE
out *= np.interp(at, [t + d for t, _ in LEVEL for d in (0, 1)][1:-1] + [END - .3, END],
                 [level for _, level in LEVEL for _ in (0, 1)][:-2] + [LEVEL[-1][1], 0])  # one second for each change
lay(band.amen(), END)
out *= .8 / np.abs(out).max()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "1", "-ar", str(RATE), "-i", "-", "-af",
                "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "160k", HERE / "public/music.m4a"],
               input=out.astype("<f4").tobytes(), check=True)
