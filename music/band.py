"""A small band under the choir: harmonium, music box, tuba and sleigh bells. All made here, no samples."""
import numpy as np

from music.bend import FRAME_MS, LEAD, RATE, TAIL
from music.melody import PARTS, REFRAIN_BEATS

LOUDNESS = 0.02  # under the voices, which sit at 0.05


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def reed(note, count):
    """One harmonium key: two reeds, very slightly apart."""
    t = np.arange(count) / RATE
    sound = sum(np.sin(2 * np.pi * hz(note) * detune * k * t + k) / k ** 1.7
                for detune in (0.9985, 1.0015) for k in range(1, 9) if hz(note) * k < 7000)
    rise, fall = min(count // 3, int(.06 * RATE)), min(count // 3, int(.09 * RATE))
    sound[:rise] *= np.linspace(0, 1, rise)
    sound[count - fall:] *= np.linspace(1, 0, fall)
    return sound


def chime(note, count):
    """One tooth of the music box."""
    t = np.arange(count) / RATE
    return sum(size * np.sin(2 * np.pi * hz(note) * times * t) * np.exp(-t * fade)
               for times, size, fade in ((1, 1, 3.5), (2.76, .35, 7), (5.4, .12, 14)))


def tuba(note, count):
    """One "oom". It slides up into the note, and stays below the words."""
    t = np.arange(count) / RATE
    turns = 2 * np.pi * np.cumsum(hz(note) * 2 ** (-np.exp(-t / .03) / 12)) / RATE
    sound = sum(size * np.sin(k * turns) for k, size in ((1, 1), (2, .7), (3, .3)))
    return sound * np.minimum(t / .02, 1) * np.exp(-t * 3) * np.minimum((count - np.arange(count)) / (.03 * RATE), 1)


def sleigh(count):
    """One shake of the sleigh bells, all of it above the words."""
    t, dice = np.arange(count) / RATE, np.random.default_rng(25)
    return sum(np.sin(2 * np.pi * (tone * t + dice.random())) for tone in dice.uniform(6500, 10500, 14)) \
        * np.minimum(t / .004, 1) * np.exp(-t * 22) / 14


def third(chord):
    """The note that makes a bare D chord a happy one. The four voices leave it out."""
    return 54 if {note % 12 for note in chord} == {2, 9} else None


def play(seconds, beats=REFRAIN_BEATS, ring=0):
    """The tune's own four parts, on the same beats the singers use. `ring` is for the
    chorus: seconds for the last chord to die away, and sleigh bells."""
    total = int(round((seconds + ring) * RATE))
    out = np.zeros(total + 2 * RATE)
    first = LEAD * FRAME_MS / 1000
    beat = (seconds - first - TAIL * FRAME_MS / 1000) / sum(beats)
    starts = first + (np.cumsum([0, *beats[:-1]])) * beat
    rhythm = np.zeros(len(out))
    for i, (start, length) in enumerate(zip(starts, beats)):
        at, count = int(start * RATE), int(length * beat * RATE * 1.04)
        for step in range(length):  # root, then the fifth
            oom, shake = (int((start + (step + late) * beat) * RATE) for late in (0, .5))
            if ring:  # bells for the chorus only, and off the beat: an s or a k lives where they do
                rhythm[shake: shake + RATE // 4] += .02 * sleigh(RATE // 4)
            size = int(.8 * beat * RATE)
            rhythm[oom: oom + size] += .035 * tuba(PARTS["bass"][i] + (7 if step else 0), size)
        extra = third([PARTS[part][i] for part in PARTS])
        if extra:
            out[at: at + count] += .45 * reed(extra, count)
        for part, size in (("bass", 1), ("tenor", .55), ("alto", .5), ("soprano", .4)):
            out[at: at + count] += size * reed(PARTS[part][i], count)
        left = min(int(1.4 * RATE), len(out) - at)
        out[at: at + left] += 1.5 * chime(PARTS["soprano"][i] + 12, left)
    if ring:
        at = int((seconds - .5) * RATE)
        for note in (38, 50, 54, 57, 62):
            out[at: total] += .5 * reed(note, total - at) * np.exp(-np.arange(total - at) / RATE * 3)
    out, rhythm = out[:total], rhythm[:total]
    fade = RATE // 20
    out[-fade:] *= np.linspace(1, 0, fade)
    return out * LOUDNESS / np.sqrt(np.mean(out[:int(seconds * RATE)] ** 2)) + rhythm


def hall(audio, wet=0.22, seconds=0.9):
    """Put a dry voice in a small cold church. The length does not change."""
    count = int(seconds * RATE)
    noise = np.random.default_rng(3).standard_normal(count) * np.exp(-np.arange(count) / RATE * 6.5)
    noise = np.convolve(noise, np.ones(5) / 5, "same")  # soften the hiss
    noise[: int(.018 * RATE)] = 0
    noise /= np.sqrt(np.sum(noise ** 2))
    size = len(audio) + count
    echo = np.fft.irfft(np.fft.rfft(audio, size) * np.fft.rfft(noise, size), size)[:len(audio)]
    out = audio + wet * echo
    fade = min(RATE // 50, len(out))
    out[-fade:] *= np.linspace(1, 0, fade)
    return out


def amen():
    """Two chords for when nobody is left to sing: G, then D."""
    out = np.zeros(5 * RATE)
    for start, length, chord in ((.1, 1.5, (43, 50, 55, 59, 62)), (1.5, 3.4, (38, 50, 54, 57, 62))):
        at, count = int(start * RATE), int(length * RATE)
        t = np.arange(count) / RATE
        for note in chord:
            out[at: at + count] += .6 * reed(note, count) * np.exp(-np.maximum(t - 1, 0) * 1.6)
        out[at: at + count] += 1.5 * chime(chord[-1] + 12, count)
    return out * 1.6 * LOUDNESS / np.sqrt(np.mean(out ** 2))
