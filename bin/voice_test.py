"""Step 0 voice test: solos at each pitch level, then the refrain with 4, 3, 2 and 1.

  python bin/voice_test.py            real Deepgram voices, inside a Sprite
  python bin/voice_test.py --mac      stand-in macOS voices, for trying the code
"""
import argparse
import concurrent.futures
import pathlib
import subprocess
import sys
import tempfile
import time

import numpy as np
import soundfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from app import gateway  # noqa: E402
from music import bend, melody  # noqa: E402

CAST = [  # Deepgram voice, macOS stand-in, invented line, cents off
    ("aura-2-cora-en", "Moira", "I only asked you for the wedding photos", 0),
    ("aura-2-juno-en", "Karen", "You said you would call me back in October", 25),
    ("aura-2-draco-en", "Daniel", "Are we still friends or should I stop asking", 50),
    ("aura-2-zeus-en", "Fred", "I kept your casserole dish since the summer", 90),
]


def mac_voice(text, voice):
    with tempfile.TemporaryDirectory() as folder:
        path = f"{folder}/line.wav"
        subprocess.run(["say", "-v", voice, "-o", path, "--data-format=LEI16@24000", text],
                       check=True, timeout=30)
        return soundfile.read(path)[0]


def pitch_error(audio, notes, seconds, cents):
    """Median distance in cents between what was asked for and what came out."""
    heard = bend.pyworld.harvest(audio, bend.RATE, frame_period=bend.FRAME_MS)[0]
    wanted = melody.note_track(notes, melody.REFRAIN_BEATS, len(heard), cents)
    voiced = heard > 0
    return float(np.median(np.abs(1200 * np.log2(heard[voiced] / wanted[voiced]))))


def main():
    options = argparse.ArgumentParser()
    options.add_argument("--mac", action="store_true")
    options.add_argument("--out", default="out/voice-test")
    options = options.parse_args()
    out = pathlib.Path(options.out)
    out.mkdir(parents=True, exist_ok=True)
    speak = mac_voice if options.mac else gateway.speak
    voices = [c[1] if options.mac else c[0] for c in CAST]
    save = lambda name, audio: soundfile.write(out / f"{name}.wav", audio, bend.RATE)

    began = time.time()
    lines = [(c[2], v) for c, v in zip(CAST, voices)]
    lines += [(melody.REFRAIN_ALL, v) for v in voices] + [(melody.REFRAIN_ONE, voices[0])]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        speech = list(pool.map(lambda line: speak(*line), lines))
    spoken = time.time()
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        voiced = list(pool.map(bend.analyse, speech))

    errors = []
    for (_, _, _, cents), voice, line in zip(CAST, voices, voiced):
        notes = melody.fit_octave(melody.PARTS["soprano"], bend.voice_hz(line[0]))
        solo = bend.perform(line, notes, melody.REFRAIN_BEATS, 6, cents)
        errors.append((f"solo {voice} {cents} cents", pitch_error(solo, notes, 6, cents)))
        save(f"solo-{cents:02d}-cents-{voice}", solo)

    for count in (4, 3, 2):
        parts = melody.parts_for(count)
        seats = [0, 3] if count == 2 else [0, 1, 3] if count == 3 else [0, 1, 2, 3]
        choir = []
        for part, seat in zip(parts, seats):
            sung = bend.perform(voiced[4 + seat], melody.PARTS[part], melody.REFRAIN_BEATS, 8)
            if count == 4:
                errors.append((f"refrain {part} {voices[seat]}",
                               pitch_error(sung, melody.PARTS[part], 8, 0)))
            choir.append(sung)
        together = bend.mix(choir)
        save(f"refrain-{count}-voices", together)
        print(f"{count} voices: loudest sample {np.abs(together).max():.2f}")

    # The last voice is the weak spot, so it gets a slower line.
    notes = melody.fit_octave(melody.PARTS["soprano"], bend.voice_hz(voiced[8][0]))
    save("refrain-1-voice", bend.perform(voiced[8], notes, melody.REFRAIN_BEATS, 10))
    for name, cents in errors:
        print(f"{name}: {cents:.1f} cents from target")
    print(f"speech {spoken - began:.1f}s, singing and measuring {time.time() - spoken:.1f}s")
    print(f"files in {out}")


if __name__ == "__main__":
    main()
