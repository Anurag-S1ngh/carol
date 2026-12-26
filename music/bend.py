"""Bend a spoken line onto a melody with the WORLD vocoder."""
import warnings

import numpy as np

from music.melody import note_track

with warnings.catch_warnings():  # pyworld 0.3.5 still imports pkg_resources
    warnings.simplefilter("ignore")
    import pyworld

RATE = 24000
FRAME_MS = 5.0
LEVEL = 0.05  # loudness of every voice. Leaves headroom for four at once
GLIDE_FRAMES = 9  # about 45 ms between notes, so steps don't click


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


def perform(analysis, notes, beats, seconds, cents=0):
    """Sing an analysed line. The result is exactly `seconds` long."""
    pitch, tone, breath = analysis
    frames = int(round(seconds * 1000 / FRAME_MS)) + 1
    at = np.linspace(0, len(pitch) - 1, frames)
    low = at.astype(int)
    high = np.minimum(low + 1, len(pitch) - 1)
    part = (at - low)[:, None]
    tone = np.exp(np.log(tone[low]) * (1 - part) + np.log(tone[high]) * part)
    breath = breath[low] * (1 - part) + breath[high] * part

    edge = GLIDE_FRAMES // 2
    log_track = np.pad(np.log(note_track(notes, beats, frames, cents)), edge, mode="edge")
    track = np.exp(np.convolve(log_track, np.ones(GLIDE_FRAMES) / GLIDE_FRAMES, "valid"))
    track[pitch[np.round(at).astype(int)] == 0] = 0  # keep s, t and k as breath

    sung = pyworld.synthesize(np.ascontiguousarray(track), np.ascontiguousarray(tone),
                              np.ascontiguousarray(breath), RATE, FRAME_MS)
    samples = int(round(seconds * RATE))
    sung = np.pad(sung[:samples], (0, max(0, samples - len(sung))))
    fade = np.linspace(0, 1, RATE // 100)
    sung[:len(fade)] *= fade
    sung[-len(fade):] *= fade[::-1]
    return sung * LEVEL / loudness(sung)


def sing(audio, notes, beats, seconds, cents=0):
    return perform(analyse(audio), notes, beats, seconds, cents)


def mix(voices):
    return np.sum(voices, axis=0)
