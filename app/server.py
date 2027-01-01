"""The web server. The stage gets no mail routes at all, not just blocked ones."""
import datetime
import json
import pathlib
import re

from fastapi import FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app import night, partners, reply, season, stage, store, waiting, yours
from music import melody
from music.pitch import cents_off

WEB = pathlib.Path(__file__).resolve().parent.parent / "web"
MOST_BYTES = 2_000_000
MOST_WORDS = 3000
NONSENSE = (KeyError, OverflowError, RecursionError, TypeError, ValueError)
POLICY = ("default-src 'self'; img-src 'self' data:; object-src 'none';"
          " base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
# Only for the public front door, and only for a visitor who connects their own Gmail. Their browser talks
# to Google itself. This server never does, and it is never told what the browser saw.
GOOGLE = (POLICY + "; script-src 'self' https://accounts.google.com/gsi/client"
          "; style-src 'self' https://accounts.google.com/gsi/style; frame-src https://accounts.google.com/gsi/"
          "; connect-src 'self' https://accounts.google.com/gsi/ https://gmail.googleapis.com https://oauth2.googleapis.com/revoke")
HEADERS = {
    "Content-Security-Policy": POLICY,
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
}


DECIDED = {"answered": "Code, from your sent mail", "quiet": "Code, because the model called it sensitive",
           "audition": "Nobody yet", "singing": "You, at the audition", "wings": "You, at the audition"}


def utc():
    return datetime.datetime.now(datetime.timezone.utc)


async def body_of(request, most):
    data = b""
    async for piece in request.stream():
        data += piece
        if len(data) > most:
            raise HTTPException(413, "That is too long.")
    return data


async def words_of(request, field):
    try:
        text = json.loads(await body_of(request, 20_000))[field]
        str(text).encode()  # half an emoji can't be saved
    except NONSENSE:
        raise HTTPException(400, "That didn't make sense.") from None
    if not isinstance(text, str) or not text.strip():
        raise HTTPException(400, "Say something first.")
    if len(text) > MOST_WORDS:
        raise HTTPException(413, "That is too long.")
    return text.strip()


def create_app(mode, data, gmail=None, ask=None, listen=None, speak=None, daily_voice=200, google=""):
    if mode not in ("home", "stage"):
        raise ValueError(f"unknown mode {mode!r}")
    if mode == "stage" and gmail:
        raise ValueError("the stage must never be given mail")
    if mode == "home" and google:
        raise ValueError("home has your mail already, so nobody signs in")
    if mode == "home" and not gmail:
        raise ValueError("home needs mail")
    if mode == "home" and not speak:
        raise ValueError("home needs a voice to rehearse with")
    data = pathlib.Path(data)
    data.mkdir(parents=True, exist_ok=True)
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(GZipMiddleware, compresslevel=6)  # it leaves songs and pictures alone
    longest = 60 if mode == "home" else 20

    def db():
        return store.connect(data / "carol.db")

    def person(base, waiting_id):
        for row in waiting.open_rows(base):
            if row["id"] == waiting_id:
                return row
        raise HTTPException(404, "Nobody by that name is waiting.")

    def session_of(request):
        session = request.headers.get("x-session", "")
        if not re.fullmatch(r"[\w-]{8,64}", session):
            raise HTTPException(400, "Reload the page and try again.")
        return session

    @app.middleware("http")
    async def guard(request: Request, call_next):
        # Another site can't add this header, so it can't press your buttons.
        if request.method not in ("GET", "HEAD") and request.headers.get("x-carol") != "1":
            answer = JSONResponse({"detail": "Not from this page."}, 403)
        else:
            answer = await call_next(request)
        answer.headers.update(HEADERS)
        if google and request.url.path == "/":  # Google's window needs to know which site asked, never which page
            answer.headers.update({"Content-Security-Policy": GOOGLE, "Referrer-Policy": "origin"})
        if request.url.path.startswith("/api/"):
            answer.headers["Cache-Control"] = "no-store"
        return answer

    @app.get("/api/programme")
    def programme():
        base = db()
        show = night.current(base) or {"night": None, "wings": 0, "singers": []}
        found = partners.found_in_box(data, stage=mode == "stage")
        for singer in show["singers"]:
            singer["box"] = found.get(singer["id"])
        count = {status: base.execute("select count(*) from waiting where status = ?", (status,)).fetchone()[0]
                 for status in ("audition", "quiet")}
        return {**show, "invented": mode == "stage", "longest": longest, "auditions": count["audition"],
                "google": google if yours.catalogue(data) else "",  # not a secret: Google shows it to everyone
                "quiet": count["quiet"], "last": night.last(base),
                "answered": (waiting.tally(base) or {"answered": 0})["answered"]}

    @app.get("/audio/{name}")
    def audio(name: str):
        file = data / "audio" / name
        if not re.fullmatch(r"(r\d+|yours)-[\w-]+\.mp3", name) or not file.is_file():
            raise HTTPException(404)
        return FileResponse(file, media_type="audio/mpeg",
                            headers={"Cache-Control": "private, max-age=86400"})

    @app.post("/api/waiting/{waiting_id}/say")
    async def say(waiting_id: int, request: Request):
        base = db()
        who = person(base, waiting_id)
        session = session_of(request) if mode == "stage" else None
        model = ask
        if request.headers.get("content-type", "").startswith("audio/"):
            recording = await body_of(request, MOST_BYTES)
            tired = HTTPException(429, "The choir's ears are tired. Type it instead.")
            limits = base, session, utc().date().isoformat(), daily_voice
            if session and not stage.may_record(*limits, count=False):  # before any work
                raise tired
            try:
                wav = await run_in_threadpool(reply.decode, recording, longest)
            except reply.BadClip as bad:
                raise HTTPException(bad.status, bad.message) from None
            if not listen:
                raise HTTPException(503, "Nobody here can listen yet. Type it instead.")
            if session and not stage.may_record(*limits):  # junk doesn't count, only what costs money
                raise tired
            try:
                words = await run_in_threadpool(listen, wav)
            except Exception:
                raise HTTPException(503, "Couldn't hear that. Type it instead.") from None
            if not words:
                raise HTTPException(400, "That was silence. We get enough of that from you.")
        else:
            words = await words_of(request, "text")
            if mode == "stage":
                model = None  # typing is unlimited for visitors, so it must be free
        name = night.first_name(who["display_name"])
        return {"transcript": words, "draft": await run_in_threadpool(reply.draft, model, name, words)}

    @app.get("/api/stage-door")
    def stage_door():
        base, now = db(), utc()
        notes = night.notes_sung(base)
        people = [{
            "id": r["id"], "name": night.first_name(r["display_name"]), "status": r["status"],
            "status_reason": r["status_reason"], "since": r["waiting_since"],
            "days": waiting.days(r, waiting.when({"date": r["closed_at"]}) if r["closed_at"] else now),
            "quote": r["quote"], "topic": r["topic"], "signals": r["signals"], "closed_at": r["closed_at"],
            "notes": notes.get(r["id"], []),
            "decided": "Nobody: this cast is invented" if mode == "stage" else DECIDED.get(r["status"], "You"),
        } for r in base.execute("select w.*, p.display_name from waiting w join person p"
                                " on p.id = w.person_id order by w.closed_at is not null, w.waiting_since")]
        for entry in people:
            entry["cents"] = abs(cents_off(max(0, entry["days"])))
        nights = [{**dict(r), "calls": json.loads(r["calls"]), "running": night.running(r, now)} for r in base.execute(
            "select id, night, started_at, seconds, ok, error, calls from programme"
            " order by id desc limit 14")]
        names = {p["id"]: p["name"] for p in people}
        dates = {r["id"]: r["night"] for r in base.execute("select id, night from programme")}
        choirs = [{"night": dates.get(run, "Earlier"), "names": [names.get(n, "Someone") for n in who]}
                  for run, who in season.choirs(data)]
        box = base.execute("select at, kind, detail from event where kind like 'Box %' order by id desc limit 2").fetchall()
        return {"mode": mode, "box": [dict(r) for r in box], "people": people, "nights": nights, "tally": waiting.tally(base),
                "season": choirs, "refrain": [melody.REFRAIN_ALL, melody.REFRAIN_ONE]}

    if mode == "stage":
        @app.get("/api/yours")
        def songs_for_anybody():  # the same answer for everyone. The visitor's browser does the rest
            found = yours.catalogue(data)
            if not found:
                raise HTTPException(503, "The choir hasn't learned your songs yet. Try again later.")
            return found

        @app.post("/api/stage/{session}/send")
        async def mock_send(session: str, request: Request):
            if not re.fullmatch(r"[\w-]{8,64}", session):
                raise HTTPException(400, "Reload the page and try again.")
            try:
                asked = json.loads(await body_of(request, 20_000))
                waiting_id, text = int(asked["id"]), str(asked["body"]).strip()
                text.encode()
            except NONSENSE:
                raise HTTPException(400, "That didn't make sense.") from None
            if not 0 < len(text) <= MOST_WORDS:
                raise HTTPException(413 if text else 400, "Write something shorter than a novel.")
            base = db()
            person(base, waiting_id)
            found = stage.send(base, session, utc().date().isoformat(), waiting_id, text)
            if not found:
                raise HTTPException(429, "That's plenty of replies for one day.")
            return found

    if mode == "home":
        @app.get("/season.mp3")
        def whole_season():
            if not season.whole(data).is_file():
                raise HTTPException(404)
            return FileResponse(season.whole(data), media_type="audio/mpeg",
                                headers={"Cache-Control": "private, no-cache"})

        @app.post("/api/rehearse", status_code=202)
        def rehearse():
            try:
                night.begin(data, lambda: night.perform(db(), data, speak, ask, gmail, utc()))
            except night.Busy:
                raise HTTPException(409, "They are already rehearsing.") from None
            return {"started": True}

        @app.post("/api/waiting/{waiting_id}/draft")
        async def draft(waiting_id: int, request: Request):
            text = await words_of(request, "body")
            return await run_in_threadpool(save_draft, waiting_id, text)

        def save_draft(waiting_id, text):
            base = db()
            who = person(base, waiting_id)
            old = base.execute("select * from draft where waiting_id = ? order by id desc",
                               (waiting_id,)).fetchone()
            if old and old["body"] == text:
                return {"url": old["view_url"]}
            try:
                subject = gmail("get_message", messageId=who["message_id"]).get("subject", "")
                if not subject.lower().startswith("re:"):
                    subject = f"Re: {subject}".strip()
                made = gmail("create_draft", to=[who["email"]], subject=subject, body=text,
                             replyToMessageId=who["message_id"])
            except Exception:
                raise HTTPException(502, "Gmail didn't take the draft. Your words are still here.") from None
            url = made.get("viewUrl", "")
            if not url.startswith("https://mail.google.com/"):
                url = "https://mail.google.com/mail/#drafts"
            with base:
                base.execute("insert into draft (waiting_id, body, gmail_draft_id, view_url, created_at)"
                             " values (?, ?, ?, ?, ?)", (waiting_id, text, made["id"], url,
                                                         waiting.text_time(utc())))
                store.log(base, waiting.text_time(utc()), "draft saved", waiting_id)
            return {"url": url}

        @app.post("/api/waiting/{waiting_id}/check")
        def check(waiting_id: int):
            base = db()
            if base.execute("select 1 from waiting where id = ? and status = 'answered'", (waiting_id,)).fetchone():
                return {"left": True}  # found already, by the night run or another tab
            who = person(base, waiting_id)
            try:
                return {"left": waiting.check(base, gmail, who, utc())}
            except Exception:
                raise HTTPException(502, "Couldn't reach Gmail, so nobody moves.") from None

        def choose(waiting_id, status):
            base = db()
            person(base, waiting_id)
            return {"left": waiting.close(base, waiting_id, status, utc())}

        @app.post("/api/waiting/{waiting_id}/let-go")
        def let_go(waiting_id: int):
            return choose(waiting_id, "let_go")

        @app.post("/api/waiting/{waiting_id}/elsewhere")
        def elsewhere(waiting_id: int):
            return choose(waiting_id, "elsewhere")

        @app.post("/api/waiting/{waiting_id}/not-a-person")
        def not_a_person(waiting_id: int):
            return choose(waiting_id, "not_a_person")

        @app.post("/api/audition/{waiting_id}")
        async def audition(waiting_id: int, request: Request):
            try:
                answer = json.loads(await body_of(request, 1000))
                yes, person = answer["yes"], answer.get("person", False)
            except NONSENSE:
                raise HTTPException(400, "Yes or no?") from None
            if not isinstance(person, bool):
                raise HTTPException(400, "Yes or no?")
            if yes is True:
                return {"ok": waiting.confirm(db(), waiting_id, utc())}
            # A person who needs no answer may write again. Something that is not a person never sings.
            return {"ok": choose(waiting_id, "let_go" if person else "not_a_person")["left"]}

    @app.get("/stage-door")
    def door_page():
        return FileResponse(WEB / "stage-door.html")

    @app.get("/connect")
    def connect():  # words only. The signing in happens at the front door
        return FileResponse(WEB / "connect.html")

    @app.get("/leaflet")
    def leaflet():
        return FileResponse(WEB / "leaflet.html")

    app.mount("/", StaticFiles(directory=WEB, html=True))
    return app
