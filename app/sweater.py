"""What each singer wears. Every part of it means something."""
import re
import zlib

MOTIFS = {  # words in the topic, and the picture they put on the sweater
    "camera": "photo picture camera film video",
    "telephone": "call phone ring talk chat catch",
    "house": "house home move moving flat rent keys door visit stay",
    "bowl": "soup recipe dinner lunch food cook casserole dish meal supper",
    "book": "book read story writing essay thesis chapter",
    "note": "music song piano guitar concert band choir",
    "cake": "birthday party cake wedding celebration anniversary",
    "boat": "boat trip travel holiday flight beach sea",
    "cup": "coffee tea drink pub beer wine",
    "heart": "love miss family baby sister brother",
    "chess": "chess game match play football team",
    "envelope": "",
}


def motif(topic):
    words = {form for word in re.findall(r"\w+", topic.lower()) for form in (word, word.rstrip("s"))}
    for name, known in MOTIFS.items():  # the thing they asked for comes before the occasion
        if words & set(known.split()):
            return name
    return "envelope"


def knit(person, days, letters, topic):
    seed = zlib.crc32(str(person).encode())
    return {"motif": motif(topic), "bulbs": days // 7, "threads": max(0, letters - 1),
            "pattern": seed % 4, "colours": person % 6,
            "fit": "too big" if days < 30 else "worn" if days < 90 else "unravelling"}
