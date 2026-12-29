"""The night run: close, find, cast, write, sing, publish. In that order."""
import concurrent.futures
import contextlib
import datetime
import fcntl
import hashlib
import json
import subprocess
import threading
import time

import numpy as np

from app import partners, season, songs, store, sweater, verses, waiting
from music import band, bend, melody, syllables
from music.pitch import cents_off

VOICES = [f"aura-2-{name}-en" for name in
          "draco cora zeus juno orpheus pandora mars helena".split()]
AUNT = "aura-2-athena-en"
SOLO, REFRAIN, ALONE = 6, 10, 10  # seconds. At 8, "answer us" was hard to make out
FORWARD = 1.35  # whoever sings alone steps forward, to stand level with Aunt Marzipan
WORKERS = 4
LONGEST = datetime.timedelta(minutes=15)  # bin/deploy stops the nightly run after this


class Busy(Exception):
    pass


@contextlib.contextmanager
def lock(data):
    with open(data / "rehearsal.lock", "w") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise Busy("another rehearsal is running") from None
        yield


def parts_needed(seat, singers):
    """Every part this seat could be given after any of the others leave."""
    found = set()
    for left in range(2, singers + 1):
        for place, part in enumerate(melody.parts_for(left)):
            if place <= seat and left - 1 - place <= singers - 1 - seat:
                found.add(part)
    return found


def in_reach(notes, voice):
    """Keep a part where it was written, unless this voice can't get near it."""
    middle = 69 + 12 * np.log2(voice / 440)
    if abs(np.mean(notes) - middle) <= 9:
        return notes
    return melody.fit_octave(notes, voice)


def save(audio, path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(bend.RATE), "-ac", "1",
                    "-i", "-", "-b:a", "64k", str(path)],
                   input=np.asarray(audio, dtype="<f4").tobytes(), check=True, timeout=60)


def speech(data, speak, line):
    """Raw speech is saved, so singing it again costs nothing. `line` is (text, voice)."""
    label = getattr(speak, "label", "deepgram")  # a stand-in is never reused as the real voice
    folder = data / "speech"
    folder.mkdir(parents=True, exist_ok=True)
    file = folder / (hashlib.sha256("|".join((label, *line)).encode()).hexdigest() + ".npy")
    if not file.exists():
        np.save(file, np.asarray(speak(line[0], line[1]), dtype=np.float32))
    return np.load(file).astype(np.float64)


def times(text, seconds):
    """The caption follows the top line. Lower parts may move a word by a fraction of a beat."""
    return syllables.word_times(text, melody.PARTS["soprano"], melody.REFRAIN_BEATS, seconds,
                                bend.LEAD * bend.FRAME_MS / 1000, bend.TAIL * bend.FRAME_MS / 1000)


def mix(file, seconds, lone, backed):
    """A song that was sung ahead of time, ready to play."""
    voice = songs.load(file)
    if not lone:
        return band.hall(voice)
    voice = band.hall(voice, wet=0.1)  # one clean voice, so the band and the echo step back
    return FORWARD * (voice + 0.6 * band.play(seconds) if backed else voice)


def ready_songs(singers):
    """The cast in seat order, if every line they need was sung ahead of time. Else None.

    All or nothing, so a real singing voice never stands next to a bent one.
    """
    seated = songs.in_seats(singers)
    for seat, s in enumerate(seated or []):
        cents = cents_off(s["days"], seat)
        lines = [(s["verse"], "soprano"), (melody.REFRAIN_ONE, "soprano")]
        lines += [(melody.REFRAIN_ALL, part) for part in parts_needed(seat, len(seated))]
        if not all(songs.path(s["voice"], text, part, cents).exists() for text, part in lines):
            return None
    return seated


def compose(singers, data, speak, run):
    """Sing everything. `singers` come longest waiting first."""
    audio = data / "audio"
    audio.mkdir(exist_ok=True)

    def say(line):
        return speech(data, speak, line)

    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        recorded = ready_songs(singers)
        if recorded:
            singers = recorded
        else:
            lines = [(text, s["voice"]) for s in singers
                     for text in (s["verse"], melody.REFRAIN_ALL, melody.REFRAIN_ONE)]
            voiced = list(pool.map(lambda line: bend.analyse(say(line)), lines))
            for i, singer in enumerate(singers):
                singer["lines"] = voiced[i * 3: i * 3 + 3]
                singer["hz"] = bend.voice_hz(singer["lines"][0][0])
            singers = sorted(singers, key=lambda s: -s["hz"])  # highest voice takes the top part

        jobs, shown = [], []

        def keep(name, make):
            jobs.append((audio / f"r{run}-{name}.mp3", make))
            return f"/audio/r{run}-{name}.mp3"

        def spoken(name, text):
            def make():
                words = bend.trim(say((text, AUNT)))
                return words * bend.LEVEL * 1.6 / bend.loudness(words)
            return {"caption": text, "audio": keep(name, make)}

        def sung(s, n, text, part, seconds, cents, backed=False):
            lone = text != melody.REFRAIN_ALL

            def make():
                if recorded:
                    return mix(songs.path(s["voice"], text, part, cents), seconds, lone, backed)
                notes = (in_reach(melody.PARTS[part], s["hz"]) if text == melody.REFRAIN_ALL
                         else melody.fit_octave(melody.PARTS[part], s["hz"]))
                voice = band.hall(bend.perform(s["lines"][n], notes, melody.REFRAIN_BEATS, seconds, cents, text))
                if backed:
                    voice = voice + band.play(seconds)
                return FORWARD * voice if lone else voice
            return make

        amen = keep("amen", band.amen)
        solo = songs.SOLO if recorded else SOLO
        for seat, s in enumerate(singers):
            cents = cents_off(s["days"], seat)
            key = f"w{s['id']}"
            shown.append({
                "id": key, "name": s["name"], "days": s["days"], "cents_off": cents,
                "verse": s["verse"], "quote": s["quote"], "why": s["why"], "sweater": s["sweater"],
                "solo": keep(f"{key}-solo", sung(s, 0, s["verse"], "soprano", solo, cents, True)),
                "verse_times": times(s["verse"], solo),
                "notes": songs.notes(s["verse"]) if recorded
                else melody.fit_octave(melody.PARTS["soprano"], s["hz"]),
                "alone": keep(f"{key}-alone", sung(s, 2, melody.REFRAIN_ONE, "soprano", ALONE, cents)),
                "refrain_parts": {
                    part: keep(f"{key}-{part}", sung(
                        s, 1, melody.REFRAIN_ALL, part, REFRAIN, cents))
                    for part in sorted(parts_needed(seat, len(singers)))},
                "intro": spoken(f"{key}-intro", verses.introduce(s["name"], s["days"], cents)),
                "farewell": spoken(f"{key}-farewell", verses.farewell(s["days"])),
            })
        finale = spoken("finale", verses.FINALE)
        music = keep("band", lambda: band.play(REFRAIN, ring=1))  # its own track: it plays on when a singer leaves
        list(pool.map(lambda job: save(job[1](), job[0]), jobs))
    return {"refrain": melody.REFRAIN_ALL, "refrain_alone": melody.REFRAIN_ONE,
            "refrain_times": times(melody.REFRAIN_ALL, REFRAIN), "alone_times": times(melody.REFRAIN_ONE, ALONE),
            "parts": {n: melody.parts_for(n) for n in (2, 3, 4)},
            "finale": finale, "amen": amen, "band": music, "singers": shown,
            "credit": songs.CREDIT if recorded else ""}


def first_name(full):
    full = "".join(c for c in full if c.isprintable() or c in " \u200c\u200d")  # those two join letters in some scripts
    family, comma, given = full.partition(",")  # some mail programs write "Kapoor, Meera"
    words = [word for word in f"{given} {family}".split() if word.strip("\u200c\u200d")]
    return words[0][:24] if words else "Someone"


class ModelDown(Exception):
    pass


def until_it_fails(db, ask, at):
    """The model, asked no more after its first failure: each try can hang for a minute."""
    failed = False

    def asked(prompt):
        nonlocal failed
        if failed:
            raise ModelDown
        try:
            return ask(prompt)
        except Exception as error:  # the kind of error only: its text could hold mail
            failed = True
            with db:
                store.log(db, at, "model failed", detail=type(error).__name__)
            raise ModelDown from None
    return ask and asked


def rehearse(db, data, *night):
    """One night, unless another rehearsal is running. The rest is what perform() takes."""
    data.mkdir(parents=True, exist_ok=True)
    with lock(data):
        return perform(db, data, *night)


def begin(data, work):
    """Do `work` in the background, under the lock. Raises Busy at once if someone has it."""
    held = lock(data)
    held.__enter__()

    def run():
        try:
            work()
        finally:
            held.__exit__(None, None, None)
    threading.Thread(target=run, daemon=True).start()


def running(row, now):
    """Is this programme still being made? One that was cut off never finishes."""
    young = now - waiting.when({"date": row["started_at"]}) < LONGEST
    return row["seconds"] is None and young


def perform(db, data, speak, ask, gmail, now, verse_for=None):
    """Returns False, and keeps the last programme, if anything but the model fails."""
    voice = getattr(speak, "label", "deepgram")  # never credit Deepgram for a stand-in
    calls = {"gmail": 0, "model": 0, voice: 0}

    def counted(name, call):
        def wrapped(*args, **more):
            calls[name] += 1
            return call(*args, **more)
        wrapped.label = name  # saved speech is filed under this
        return call and wrapped
    speak, ask, gmail = counted(voice, speak), counted("model", ask), counted("gmail", gmail)

    began, at = time.monotonic(), waiting.text_time(now)
    ask = until_it_fails(db, ask, at)
    with db:
        run = db.execute("insert into programme (night, started_at) values (?, ?)",
                         (now.date().isoformat(), at)).lastrowid
    try:
        if gmail:
            waiting.close_answered(db, gmail, now)
            if ask:
                waiting.find(db, gmail, lambda prompt, _: ask(prompt), now)
        with db:
            waiting.cast(db)
        singers = []
        for seat, row in enumerate(sorted(
                (r for r in waiting.open_rows(db) if r["status"] == "singing"),
                key=lambda r: (r["waiting_since"], r["id"]))):
            days = waiting.days(row, now)
            singers.append({
                "id": row["id"], "name": first_name(row["display_name"]), "days": days,
                "voice": VOICES[row["person_id"] % len(VOICES)],
                "verse": (verse_for or {}).get(row["id"]) or verses.write(
                    ask, row["display_name"], row["topic"], row["quote"], row["id"]),
                "quote": row["quote"],
                "why": [f"{why[0].upper()}{why[1:]}." for why in row["signals"].split(", ") if why],
                "sweater": sweater.knit(row["person_id"], days, row["letters"], row["topic"])})
        show = {"night": now.date().isoformat(), **compose(singers, data, speak, run)}
        if gmail:  # the invented cast never changes, so it has no season
            try:
                season.keep(data, run, show)
            except Exception as error:  # nice to have, so it never costs you the show
                with db:
                    store.log(db, at, "season recording failed", detail=type(error).__name__)
        with db:  # last of all: the page only reads finished programmes
            db.execute("update programme set ok = 1, body = ?, finished_at = ?, seconds = ?,"
                       " calls = ? where id = ?", (json.dumps(show), waiting.text_time(now),
                                                   time.monotonic() - began, json.dumps(calls), run))
            store.log(db, at, "rehearsed", detail=f"{len(singers)} singers")
        if gmail:  # Box, WorkOS and Pinecone, if you connected them. They get counts and numbers, never a name
            partners.keep(db, data, show, at)
    except Exception as error:  # any failure at all must leave last night's show up
        with db:  # the kind of error only: its text could hold mail
            db.execute("update programme set error = ?, seconds = ?, calls = ? where id = ?",
                       (type(error).__name__, time.monotonic() - began, json.dumps(calls), run))
            store.log(db, at, "rehearsal failed", detail=type(error).__name__)
        return False
    tidy(db, data)
    return True


def last(db):
    """How the newest finished rehearsal went, so the door never claims more than Carol knows."""
    row = db.execute("select ok, started_at from programme where seconds is not null"
                     " order by id desc limit 1").fetchone()
    if not row:
        return None
    down = db.execute("select 1 from event where kind = 'model failed' and at = ?", (row["started_at"],)).fetchone()
    return {"ok": bool(row["ok"]), "model": not down}


def tidy(db, data):
    """Keep audio for the last two good programmes."""
    keep = {f"r{r['id']}" for r in db.execute(
        "select id from programme where ok = 1 order by id desc limit 2")}
    for file in (data / "audio").glob("r*-*.mp3"):
        if file.name.split("-")[0] not in keep:
            file.unlink()


def notes_sung(db):
    """The notes of each singer's latest solo, also for those who have left."""
    found = {}
    for row in db.execute("select body from programme where ok = 1 order by id"):
        for singer in json.loads(row["body"])["singers"]:
            found[int(singer["id"][1:])] = singer.get("notes", [])  # older programmes have none
    return found


def current(db):
    """The last good programme, without anyone who has left since."""
    row = db.execute("select body from programme where ok = 1 order by id desc limit 1").fetchone()
    if not row:
        return None
    show = json.loads(row["body"])
    ready = {f"w{r['id']}" for r in db.execute(
        "select id from waiting where status in ('singing', 'wings')")}
    show["singers"] = [s for s in show["singers"] if s["id"] in ready]
    show["wings"] = len(ready) - len(show["singers"])
    return show
