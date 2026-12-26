"""Bend a spoken line onto a melody with the WORLD vocoder."""
import warnings

import numpy as np

from music import syllables
from music.melody import note_track

with warnings.catch_warnings():  # pyworld 0.3.5 still imports pkg_resources
    warnings.simplefilter("ignore")
    import pyworld

RATE = 24000
FRAME_MS = 5.0
LEVEL = 0.05  # loudness of every voice. Leaves headroom for four at once
GLIDE_FRAMES = 13  # about 65 ms between notes, so steps don't click
LEAD, TAIL = 40, 50  # frames before the first beat and after the last, for consonants
WOBBLE = 22  # cents of vibrato, on held notes only
OWN = 30  # most cents of the speaker's own wavering to keep


def loudness(audio):
    """RMS of the parts that aren't silence."""
    loud = np.abs(audio) > 0.01 * np.abs(audio).max()
    return float(np.sqrt(np.mean(audio[loud] ** 2))) if loud.any() else 0.0


def trim(audio):
    """Cut silence from both ends, keeping 20 ms either side."""
    peak = np.abs(audio).max() if len(audio) else 0
    if peak < 1e-4:
        raise ValueError("the recording is silent")
    loud = np.flatnonzero(np.abs(audio) > 0.02 * peak)
    pad = RATE // 50
    return audio[max(0, loud[0] - pad): loud[-1] + pad]


def analyse(audio):
    """Split speech into pitch, tone and breath. Slow, so do it once per line."""
    audio = np.ascontiguousarray(trim(np.asarray(audio, dtype=np.float64)))
    pitch, times = pyworld.harvest(audio, RATE, frame_period=FRAME_MS)
    tone = pyworld.cheaptrick(audio, pitch, times, RATE)
    breath = pyworld.d4c(audio, pitch, times, RATE)
    return pitch, tone, breath


def voice_hz(pitch):
    """The middle of a speaker's own pitch."""
    voiced = pitch[pitch > 0]
    if not len(voiced):
        raise ValueError("no voice found in the recording")
    return float(np.median(voiced))


def vibrato(track):
    """A held note starts straight, then wavers. Quick notes stay plain."""
    since = np.zeros(len(track))
    for i in range(1, len(track)):
        since[i] = since[i - 1] + 1 if track[i] == track[i - 1] else 0
    seconds = since * FRAME_MS / 1000
    return WOBBLE * np.clip((seconds - 0.3) / 0.4, 0, 1) * np.sin(2 * np.pi * 5.4 * seconds)


def own_wobble(pitch):
    """The small wavering in a speaker's real voice, in octaves. Without it a held note buzzes."""
    voiced = np.flatnonzero(pitch > 0)
    if len(voiced) < 2:
        return np.zeros(len(pitch))
    log = np.interp(np.arange(len(pitch)), voiced, np.log2(pitch[voiced]))
    wide = 31
    slow = np.convolve(np.pad(log, wide // 2, mode="edge"), np.ones(wide) / wide, "valid")
    return np.clip(log - slow, -OWN / 1200, OWN / 1200)


def perform(analysis, notes, beats, seconds, cents=0, text=None):
    """Sing an analysed line. The result is exactly `seconds` long.

    With `text`, each syllable starts on its note. Without it, or if the syllables
    can't be found, the line is stretched evenly.
    """
    pitch, tone, breath = analysis
    frames = int(round(seconds * 1000 / FRAME_MS)) + 1
    wanted = syllables.count(text) if text else 0
    found = syllables.find(pitch, tone, wanted, syllables.pauses(text)) if wanted else None
    first, last = (LEAD, frames - TAIL) if text else (0, frames)
    if found:
        beat = (last - first) / sum(beats)
        onsets = [first + at * beat for at in syllables.starts(notes, beats, wanted)]
        onsets = syllables.swing(text, onsets, last)
        at = syllables.warp(found, onsets, last, frames, len(pitch))
    else:
        at = np.interp(np.arange(frames), [first, last - 1], [0, len(pitch) - 1])
    low = at.astype(int)
    high = np.minimum(low + 1, len(pitch) - 1)
    part = (at - low)[:, None]
    tone = np.exp(np.log(tone[low]) * (1 - part) + np.log(tone[high]) * part)
    breath = breath[low] * (1 - part) + breath[high] * part

    plain = note_track(notes, beats, frames, cents, first, last)
    edge = GLIDE_FRAMES // 2
    log_track = np.pad(np.log(plain), edge, mode="edge")
    track = np.exp(np.convolve(log_track, np.ones(GLIDE_FRAMES) / GLIDE_FRAMES, "valid")
                   + vibrato(plain) * np.log(2) / 1200
                   + np.interp(at, np.arange(len(pitch)), own_wobble(pitch)) * np.log(2))
    track[pitch[np.round(at).astype(int)] == 0] = 0  # keep s, t and k as breath

    sung = pyworld.synthesize(np.ascontiguousarray(track), np.ascontiguousarray(tone),
                              np.ascontiguousarray(breath), RATE, FRAME_MS)
    samples = int(round(seconds * RATE))
    sung = np.pad(sung[:samples], (0, max(0, samples - len(sung))))
    fade = np.linspace(0, 1, RATE // 100)
    sung[:len(fade)] *= fade
    sung[-len(fade):] *= fade[::-1]
    return sung * LEVEL / loudness(sung)


def sing(audio, notes, beats, seconds, cents=0, text=None):
    return perform(analyse(audio), notes, beats, seconds, cents, text)


def mix(voices):
    return np.sum(voices, axis=0)
