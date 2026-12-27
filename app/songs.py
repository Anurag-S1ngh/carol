"""Songs made ahead of time for the invented cast. See bin/sing_cast.

Vocal: CHiAKi (DiffSinger), https://chiaki.ch/en/character/chiaki
"""
import pathlib
import re

import numpy as np

from music import bend, melody, syllables

FOLDER = pathlib.Path(__file__).resolve().parent.parent / "cast" / "songs"
RATE = 44100
# One singer, four people. Age and effort are CHiAKi's own controls. Highest seat first.
PEOPLE = {"juno": {"genc": -40, "tenc": -30}, "cora": {"genc": -15, "tenc": 0},
          "orpheus": {"genc": 70, "tenc": 20}, "zeus": {"genc": 100, "tenc": 40}}
ORDER = list(PEOPLE)
CREDIT = "Singing: CHiAKi (DiffSinger)"
SOLO = 7.5  # seconds. At 6 a long line was too quick to follow
LOWEST = 48  # the voice is thin under C3


def person(voice):
    return voice.split("-")[2]


def path(voice, text, part, cents, folder=None):
    words = "-".join(re.findall(r"[a-z]+", text.lower().replace("'", "").replace("’", "")))
    return (folder or FOLDER) / f"{person(voice)}-{words}-{part}{cents:+d}.ogg"


def in_seats(singers):
    """Highest voice first, or None if someone here has no songs."""
    if not singers or any(person(s["voice"]) not in PEOPLE for s in singers):
        return None
    return sorted(singers, key=lambda s: ORDER.index(person(s["voice"])))


def load(file):
    """A finished take, as loud as every other voice."""
    import soundfile
    audio = soundfile.read(file)[0]
    return audio * bend.LEVEL / bend.loudness(audio)


def score(text, part, seconds, cents=0):
    """(beats per minute, [lyric or None, MIDI note, ticks]) for one line.

    Weak halves of words come late and short, and a word that starts with a vowel gets a
    tiny gap before it. Otherwise "answer us" is heard as "cancer".
    """
    beats, notes = melody.REFRAIN_BEATS, melody.PARTS[part]
    while min(notes) < LOWEST:
        notes = [n + 12 for n in notes]
    total = sum(beats)
    lyrics, firsts = [], set()
    for word in syllables.words(text):
        firsts.add(len(lyrics))
        lyrics += [word if word == "I" else word.lower()] + ["+"] * (syllables.count_word(word) - 1)
    at = syllables.starts(notes, beats, len(lyrics))
    edges = np.cumsum(beats)
    tones = [notes[int(np.searchsorted(edges, a, side="right"))] for a in at]
    at = syllables.swing(text, at, total)
    commas = syllables.pauses(text)
    out = []
    for i, (lyric, tone) in enumerate(zip(lyrics, tones)):
        end = at[i + 1] if i + 1 < len(at) else total
        gap = 0
        if i + 1 in commas:
            gap = 0.3
        elif i + 1 in firsts and lyrics[i + 1][0] in "aeiouI":
            gap = 0.14
        out.append([lyric, tone, round((end - at[i] - gap) * 480)])
        if gap:
            out.append([None, None, round(gap * 480)])
    beat = (seconds - (bend.LEAD + bend.TAIL) * bend.FRAME_MS / 1000) / total
    # The take is sung in tune and slightly slow or fast, then played back at the wrong
    # speed. That puts it exactly `cents` out and exactly on the beat.
    return 60 / beat / 2 ** (cents / 1200), out


def notes(text):
    """The solo as it was sung: one note for each syllable."""
    return [note for lyric, note, _ in score(text, "soprano", SOLO)[1] if lyric]


def finish(audio, first_ms, seconds, cents):
    """Cut a raw take to length, put it out of tune, and line it up with the band."""
    speed = 2 ** (cents / 1200)
    begin = first_ms / 1000 * RATE - bend.LEAD * bend.FRAME_MS / 1000 * RATE * speed
    at = begin + np.arange(int(round(seconds * bend.RATE))) * RATE * speed / bend.RATE
    # Halve the rate cleanly first: nothing above 11 kHz may fold back
    n = np.arange(-32, 33)
    low = np.sinc(n * 22000 / RATE) * np.hanning(65)
    audio = np.convolve(audio, low / low.sum(), "same")
    out = np.interp(at, np.arange(len(audio)), audio, left=0, right=0)
    fade = np.linspace(0, 1, bend.RATE // 50)
    out[:len(fade)] *= fade
    out[-len(fade):] *= fade[::-1]
    return out * bend.LEVEL / bend.loudness(out)
