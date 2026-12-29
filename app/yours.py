"""A choir for a visitor's own inbox, made of songs that fit anybody.

The visitor's browser reads their mail and picks the singers. This server only hands out songs.
It is never told a name, an address or how many people are waiting.
"""
import hashlib
import json

from app import night, songs, verses
from music import band, bend, melody, syllables

LEVELS = (0, 25, 50, 90)  # cents, the same steps as music/pitch.py
VERSES = {"juno": "I am still hoping you will write me back",
          "cora": "My letter must be somewhere underneath the others",
          "orpheus": "I only wanted one small answer from you",
          "zeus": "I will hold this note until you write back"}
SEATS = {1: ["juno"], 2: ["juno", "zeus"], 3: ["juno", "cora", "zeus"], 4: songs.ORDER}
# Two for each level. Each is true for the shortest wait at that level, so she never exaggerates
INTROS = {0: ["Only days. There is still hope for you.", "Barely late at all. This one may still like you."],
          25: ["A week at least, darling. They counted.", "You have had a weekend since this one."],
          50: ["A month at least. Only sour because you made them wait.", "Over four weeks, and not a word. Listen to the damage."],
          90: ["Months of this. I would hide too, darling.", "A whole season. You did this to that voice."]}
SHORTEST = {0: 3, 25: 14, 50: 30, 90: 90}  # days, to choose what she says as they leave


def clips():
    """(person, level, kind, text, part, cents, seconds) for every song a visitor could need."""
    for seat, name in enumerate(songs.ORDER):
        for level in LEVELS:
            cents = -level if seat % 2 else level
            yield name, level, "solo", VERSES[name], "soprano", cents, songs.SOLO
            yield name, level, "alone", melody.REFRAIN_ONE, "soprano", cents, night.ALONE
            for part in sorted(night.parts_needed(seat, len(songs.ORDER))):
                yield name, level, part, melody.REFRAIN_ALL, part, cents, night.REFRAIN


def catalogue(data):
    try:
        return json.loads((data / "yours.json").read_text())
    except (OSError, ValueError):
        return None


def make(data, speak):
    """Mix the songs once and list them in data/yours.json. After that a night costs nothing."""
    audio = data / "audio"
    audio.mkdir(parents=True, exist_ok=True)

    def keep(key, sound):
        file = audio / f"yours-{hashlib.sha256(key.encode()).hexdigest()[:16]}.mp3"
        if not file.exists():
            part = audio / f"part-{file.name}"
            night.save(sound(), part)
            part.replace(file)  # a half-made file must never be taken for a finished one
        return f"/audio/{file.name}"

    def aunt(text):
        def sound():
            words = bend.trim(night.speech(data, speak, (text, night.AUNT)))
            return words * bend.LEVEL * 1.6 / bend.loudness(words)
        return {"caption": text, "audio": keep(f"{getattr(speak, 'label', 'deepgram')}|{text}", sound)}

    people = {name: {"verse": text, "notes": songs.notes(text), "levels": {level: {"refrain_parts": {}} for level in LEVELS},
                     "verse_times": night.times(text, songs.SOLO)} for name, text in VERSES.items()}
    for name, level, kind, text, part, cents, seconds in clips():
        file = songs.path(f"aura-2-{name}-en", text, part, cents)
        url = keep(f"{file.name}|{file.stat().st_size}|{kind}",
                   lambda: night.mix(file, seconds, lone=kind in ("solo", "alone"), backed=kind == "solo"))
        mine = people[name]["levels"][level]
        mine["cents_off"] = cents
        (mine if kind in ("solo", "alone") else mine["refrain_parts"])[kind] = url
    found = {"people": people, "seats": SEATS,
             "intros": {level: [aunt(text) for text in texts] for level, texts in INTROS.items()},
             "farewells": {level: aunt(verses.farewell(days)) for level, days in SHORTEST.items()}}
    part = data / "yours.json.part"
    part.write_text(json.dumps(found))
    part.replace(data / "yours.json")
    return found
