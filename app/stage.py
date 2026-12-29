"""The public stage: an invented cast, and limits so visitors can't run up a bill."""
import datetime
import json
import pathlib

from app import store, waiting

CAST = pathlib.Path(__file__).resolve().parent.parent / "cast" / "cast.json"
GOOGLE_CLIENT = "351862311961-3ap5ehrjagbc0trgk4gbjvg79bvkgbro.apps.googleusercontent.com"  # not a secret: Google shows it to every visitor. Empty: no visitor can connect their Gmail
TRIES = 5  # recordings per visitor
SENDS_PER_DAY = 5000
SENDS_EACH = 10


def seed(db, now):
    """Put the invented cast on a fresh stage. Returns their written verses by id."""
    with db:
        if not db.execute("select 1 from waiting").fetchone():
            for n, person in enumerate(json.loads(CAST.read_text()), 1):
                since = waiting.text_time(now - datetime.timedelta(days=person["days"]))
                db.execute("insert into person values (?, ?, ?, ?)",
                           (n, f"{person['name'].lower()}@invented.example", person["name"], since))
                db.execute("insert into waiting (id, person_id, thread_id, message_id, waiting_since,"
                           " quote, topic, letters, signals, status) values (?,?,?,?,?,?,?,?,?,'wings')",
                           (n, n, f"t{n}", f"m{n}", since, person["quote"], person["topic"],
                            person["letters"], "invented for this stage"))
                store.log(db, waiting.text_time(now), "confirmed", n)
        for n, person in enumerate(json.loads(CAST.read_text()), 1):  # they never age: their songs are recorded
            db.execute("update waiting set waiting_since = ? where id = ?",
                       (waiting.text_time(now - datetime.timedelta(days=person["days"])), n))
    return {n: p["verse"] for n, p in enumerate(json.loads(CAST.read_text()), 1) if p["verse"]}


def forget(db, day):
    """Keep what visitors did for today and yesterday, no longer."""
    old = (datetime.date.fromisoformat(day) - datetime.timedelta(days=1)).isoformat()
    db.execute("delete from stage_try where day < ?", (old,))
    db.execute("delete from stage_sent where day < ?", (old,))


def may_record(db, session, day, daily, count=True):
    """Has this visitor, or the day, any recordings left? Counts one more if so."""
    with db:
        db.execute("begin immediate")
        forget(db, day)
        mine = db.execute("select count(*) from stage_try where session = ? and day = ?",
                          (session, day)).fetchone()[0]
        today = db.execute("select count(*) from stage_try where day = ?", (day,)).fetchone()[0]
        if mine >= TRIES or today >= daily:
            return False
        if count:
            db.execute("insert into stage_try values (?, ?)", (session, day))
    return True


def send(db, session, day, waiting_id, body):
    """A pretend send. The singer leaves because code finds it in the pretend Sent folder."""
    with db:
        db.execute("begin immediate")
        forget(db, day)
        mine = db.execute("select count(*) from stage_sent where session = ?", (session,)).fetchone()[0]
        today = db.execute("select count(*) from stage_sent where day = ?", (day,)).fetchone()[0]
        if mine >= SENDS_EACH:
            return None
        full = today >= SENDS_PER_DAY  # somebody's prank. The rest still reach the ending; nothing is kept
        if not full:
            db.execute("insert into stage_sent values (?, ?, ?, ?)", (session, day, waiting_id, body))
    found = [dict(r) for r in db.execute(
        "select waiting_id, body from stage_sent where session = ? order by rowid desc", (session,))]
    if full:
        found.insert(0, {"waiting_id": waiting_id, "body": body})
    return {"left": any(r["waiting_id"] == waiting_id for r in found), "sent": found}
