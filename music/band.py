"""A small band under the choir: a wheezy harmonium and a music box. All made here, no samples."""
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


def play(seconds, beats=REFRAIN_BEATS):
    """The tune's own four parts, on the same beats the singers use."""
    total = int(round(seconds * RATE))
    out = np.zeros(total + 2 * RATE)
    first = LEAD * FRAME_MS / 1000
    beat = (seconds - first - TAIL * FRAME_MS / 1000) / sum(beats)
    starts = first + (np.cumsum([0, *beats[:-1]])) * beat
    for i, (start, length) in enumerate(zip(starts, beats)):
        at, count = int(start * RATE), int(length * beat * RATE * 1.04)
        for part, size in (("bass", 1), ("tenor", .55), ("alto", .5), ("soprano", .4)):
            out[at: at + count] += size * reed(PARTS[part][i], count)
        ring = min(int(1.4 * RATE), len(out) - at)
        out[at: at + ring] += 1.5 * chime(PARTS["soprano"][i] + 12, ring)
    out = out[:total]
    fade = RATE // 20
    out[-fade:] *= np.linspace(1, 0, fade)
    return out * LOUDNESS / np.sqrt(np.mean(out ** 2))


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
