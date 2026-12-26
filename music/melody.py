"""Good King Wenceslas (tune from 1582, public domain) in four parts, as MIDI notes."""
import numpy as np

REFRAIN_ALL = "Answer us, answer us, we are still waiting here."
REFRAIN_ONE = "Answer me, answer me, I am still waiting here."
REFRAIN_BEATS = [1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 2, 2]
PARTS = {  # in D, so nobody is pushed far from where they speak
    "soprano": [62, 62, 62, 64, 62, 62, 57, 59, 57, 59, 61, 62, 62],
    "alto": [57, 57, 57, 57, 57, 57, 57, 55, 54, 55, 57, 57, 57],
    "tenor": [50, 50, 50, 49, 50, 50, 50, 50, 50, 50, 49, 50, 50],
    "bass": [38, 38, 38, 45, 38, 38, 38, 43, 38, 43, 45, 38, 38],
}


def parts_for(singers):
    """The parts sung when this many singers are left."""
    return {0: [], 1: ["soprano"], 2: ["soprano", "bass"],
            3: ["soprano", "alto", "bass"]}.get(singers, list(PARTS))


def fit_octave(notes, voice_hz):
    """Move the whole tune down or up in octaves, to sit nearest a voice."""
    voice = 69 + 12 * np.log2(voice_hz / 440)
    shift = 12 * round((voice - float(np.mean(notes))) / 12)
    return [n + shift for n in notes]


def note_track(notes, beats, frames, cents=0, first=0, last=None):
    """Target pitch in Hz for every frame, with notes spread by beat between two frames."""
    last = frames if last is None else last
    edges = first + np.cumsum(beats) / sum(beats) * (last - first)
    which = np.searchsorted(edges, np.arange(frames), side="right")
    midi = np.asarray(notes, float)[np.minimum(which, len(notes) - 1)]
    return 440 * 2 ** ((midi - 69 + cents / 100) / 12)
