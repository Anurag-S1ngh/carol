import contextlib
import datetime
import gzip
import json
import pathlib
import re
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import unittest.mock
import urllib.error
import urllib.request

import uvicorn

from app import night, server, stage, store, waiting
from music import melody
from tests.test_night import voice
from tests.test_waiting import world
from tests.threads import ALL, ME, friend, msg

NOW = datetime.datetime.now(datetime.timezone.utc)
EVIL = '<img src=x onerror="alert(1)">'


@contextlib.contextmanager
def running(app):
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    web = uvicorn.Server(uvicorn.Config(app, port=port, log_level="error"))
    thread = threading.Thread(target=web.run)
    thread.start()
    while not web.started:
        time.sleep(0.01)
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        web.should_exit = True
        thread.join()


def call(url, data=None, kind="application/json", **headers):
    if data is not None and not isinstance(data, bytes):
        data = json.dumps(data).encode()
    request = urllib.request.Request(url, data=data, headers={
        "Content-Type": kind, "X-Carol": "1", **headers})
    try:
        with urllib.request.urlopen(request, timeout=20) as reply:
            body, code, heads = reply.read(), reply.status, reply.headers
    except urllib.error.HTTPError as error:
        body, code, heads = error.read(), error.code, error.headers
    return code, (json.loads(body) if "json" in heads.get("Content-Type", "") else body), heads


def clip(seconds):
    return subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"sine=d={seconds}",
                           "-c:a", "libopus", "-f", "webm", "-"], capture_output=True, check=True).stdout


class Base(unittest.TestCase):
    @classmethod
    def serve(cls, **more):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.data = pathlib.Path(folder.name)
        cls.heard = []

        def listen(wav):
            cls.heard.append(len(wav))
            return "tell her i found them"
        cls.app = server.create_app(data=cls.data, listen=listen, **more)
        cls.base = cls.enterClassContext(running(cls.app)) if hasattr(cls, "enterClassContext") \
            else cls._enter(running(cls.app))
        cls.db = store.connect(cls.data / "carol.db")

    @classmethod
    def _enter(cls, manager):
        value = manager.__enter__()
        cls.addClassCleanup(manager.__exit__, None, None, None)
        return value


class Door(Base):
    """The door must not say "nobody is waiting" when Carol doesn't know."""

    def setUp(self):
        self.gmail, self.ask, _ = world([ALL[0]])
        self.serve(mode="home", gmail=self.gmail, speak=voice, ask=None)

    def door(self):
        show = call(self.base + "/api/programme")[1]
        return show["last"], show["singers"], show["quiet"]

    def test_before_any_rehearsal(self):
        self.assertEqual(self.door(), (None, [], 0))
        self.assertEqual(call(self.base + "/api/programme")[1]["answered"], 0)

    def test_the_ending_counts_only_replies_code_found(self):
        waiting.find(self.db, self.gmail, self.ask, NOW)
        waiting.confirm(self.db, 1, NOW)
        self.gmail.put("t0", [{**msg(ME, 0, "Found!", [friend("meera")]), "date": waiting.text_time(NOW)}])
        waiting.close_answered(self.db, self.gmail, NOW)
        self.assertEqual(call(self.base + "/api/programme")[1]["answered"], 1)

    def test_not_waiting_now_is_kinder_than_not_a_person(self):
        """A real friend who needs no answer must be able to come back with a new letter."""
        waiting.find(self.db, self.gmail, self.ask, NOW)
        say = lambda answer: call(self.base + "/api/audition/1", answer)
        self.assertEqual(say({"yes": False, "person": "maybe"})[0], 400)
        self.assertEqual(say({"yes": False, "person": True})[:2], (200, {"ok": True}))
        row = self.db.execute("select status from waiting where id = 1").fetchone()
        self.assertEqual(row["status"], "let_go")
        self.assertEqual(say({"yes": False})[0], 404)  # already decided

    def test_a_good_night_with_nobody(self):
        self.assertTrue(night.rehearse(self.db, self.data, voice, None, self.gmail, NOW))
        self.assertEqual(self.door(), ({"ok": True, "model": True}, [], 0))

    def test_the_model_was_down(self):
        def down(prompt):
            raise TimeoutError("something private")
        self.assertTrue(night.rehearse(self.db, self.data, voice, down, self.gmail, NOW))
        self.assertEqual(self.door(), ({"ok": True, "model": False}, [], 0))

    def test_gmail_was_down_after_a_good_night(self):
        def dead(tool, **ask):
            raise RuntimeError("Gmail refused")
        self.assertTrue(night.rehearse(self.db, self.data, voice, None, self.gmail, NOW))
        self.assertFalse(night.rehearse(self.db, self.data, voice, lambda prompt: "{}", dead, NOW))
        self.assertEqual(self.door()[0], {"ok": False, "model": True})

    def test_quiet_letters_are_counted(self):
        sad = next(c for c in ALL if c["want"] == "quiet")
        gmail, ask, _ = world([sad])
        waiting.find(self.db, gmail, ask, NOW)
        self.assertEqual(self.door()[2], 1)


class Home(Base):
    @classmethod
    def setUpClass(cls):
        first = msg(friend("meera"), 40, ALL[0]["messages"][0]["plaintextBody"],
                    name=f"{EVIL} Kapoor", subject="Photos")
        first["date"] = waiting.text_time(NOW - datetime.timedelta(days=40))
        cls.case = {**ALL[0], "messages": [first]}
        cls.gmail, _, _ = world([cls.case])
        cls.drafts, cls.dead = [], False

        def gmail(tool, **ask):
            if cls.dead:
                raise RuntimeError("Gmail refused")
            if tool == "create_draft":
                cls.drafts.append(ask)
                return {"id": f"d{len(cls.drafts)}", "viewUrl": "https://mail.google.com/mail/#drafts/1"}
            if tool == "get_message":
                return {"subject": "Photos"}
            return cls.gmail(tool, **ask)
        cls.gate = threading.Event()  # shut it, and a rehearsal waits at the first spoken line
        cls.gate.set()

        def speak(text, name):
            cls.gate.wait(20)
            return voice(text, name)
        cls.serve(mode="home", gmail=gmail, speak=speak, ask=lambda prompt: "Meera, I found them. Sorry it took so long.")
        waiting.find(cls.db, cls.gmail, lambda p, t: json.dumps(cls.case["answers"][0]), NOW)

    def test_whole_loop(self):
        """A1, A4 and A5, with an invented Gmail."""
        code, door, _ = call(self.base + "/api/stage-door")
        person = door["people"][0]
        self.assertEqual((person["status"], person["days"]), ("audition", 40))
        self.assertEqual(call(f"{self.base}/api/audition/{person['id']}", {"yes": True})[0], 200)
        self.assertTrue(night.rehearse(self.db, self.data, voice, None, self.gmail, NOW))
        show = call(self.base + "/api/programme")[1]
        singer = show["singers"][0]
        self.assertEqual(call(self.base + "/season.mp3")[2]["Content-Type"], "audio/mpeg")
        self.assertEqual(call(self.base + "/api/stage-door")[1]["season"][-1],
                         {"night": NOW.date().isoformat(), "names": ["<img"]})
        self.assertEqual(singer["name"], "<img")  # as data; the page may only set it as text
        self.assertEqual(call(self.base + singer["solo"])[2]["Content-Type"], "audio/mpeg")
        at = f"{self.base}/api/waiting/{singer['id'][1:]}"

        code, said, _ = call(at + "/say", clip(1), "audio/webm;codecs=opus")
        self.assertEqual((code, said["transcript"]), (200, "tell her i found them"))
        self.assertIn("I found them", said["draft"])
        self.assertEqual(call(at + "/say", {"text": "typed words"})[1]["transcript"], "typed words")

        code, saved, _ = call(at + "/draft", {"body": "I found them!"})
        self.assertTrue(saved["url"].startswith("https://mail.google.com/"))
        self.assertEqual(self.drafts[-1]["to"], [friend("meera")])
        self.assertEqual(self.drafts[-1]["replyToMessageId"], "t0-0")
        call(at + "/draft", {"body": "I found them!"})
        self.assertEqual(len(self.drafts), 1)  # same words, same draft

        self.assertEqual(call(at + "/check", {})[1], {"left": False})  # A4: only a draft exists
        type(self).dead = True
        self.assertEqual(call(at + "/check", {})[0], 502)
        type(self).dead = False
        self.assertEqual(len(call(self.base + "/api/programme")[1]["singers"]), 1)
        self.gmail.put("t0", [{**msg(ME, 0, "Found!", [friend("meera")]),
                               "date": waiting.text_time(NOW)}])
        self.assertEqual(call(at + "/check", {})[1], {"left": True})  # A5
        self.assertEqual(call(at + "/check", {})[1], {"left": True})  # asked again, from another tab
        self.assertEqual(call(self.base + "/api/programme")[1]["singers"], [])
        door = call(self.base + "/api/stage-door")[1]
        gone = next(p for p in door["people"] if p["id"] == person["id"])
        self.assertEqual((gone["status"], gone["decided"]), ("answered", "Code, from your sent mail"))
        self.assertEqual(len(gone["notes"]), 13)  # still there after they left
        self.assertEqual((door["tally"]["answered"], door["tally"]["now"]), (1, 0))

    def test_who_decided(self):
        with self.db:
            for n, status in enumerate(("quiet", "let_go", "wings"), 70):
                self.db.execute("insert into person values (?, ?, 'Bo', '')", (n, f"bo{n}@friends.example"))
                self.db.execute("insert into waiting (person_id, thread_id, message_id, waiting_since, quote,"
                                " topic, status, closed_at) values (?, 'x', 'm', ?, 'q', 't', ?, ?)",
                                (n, waiting.text_time(NOW), status,
                                 waiting.text_time(NOW) if status == "let_go" else None))
        self.addCleanup(self.forget)
        said = {p["status"]: p["decided"] for p in call(self.base + "/api/stage-door")[1]["people"]
                if p["name"] == "Bo"}
        self.assertEqual(said, {"quiet": "Code, because the model called it sensitive",
                                "let_go": "You", "wings": "You, at the audition"})

    def forget(self):
        with self.db:
            self.db.execute("delete from waiting where person_id between 70 and 79")

    def finished(self, after):
        for _ in range(400):
            newest = call(self.base + "/api/stage-door")[1]["nights"][0]
            if newest["id"] != after and not newest["running"]:
                return newest
            time.sleep(0.05)
        self.fail("the rehearsal never finished")

    def test_rehearse_now(self):
        at = self.base + "/api/rehearse"
        nights = call(self.base + "/api/stage-door")[1]["nights"]
        before = nights[0]["id"] if nights else None
        self.gate.clear()
        self.addCleanup(self.gate.set)
        with self.db:  # someone to sing for, whatever the other tests did
            self.db.execute("insert or ignore into person values (90, 'ada@friends.example', 'Ada', '')")
            self.db.execute("insert into waiting (person_id, thread_id, message_id, waiting_since, quote,"
                            " topic, status) values (90, 'sent-0', 'm', ?, 'Tea?', 'tea', 'wings')",
                            (waiting.text_time(NOW),))
        self.assertEqual(call(at, {})[0], 202)
        self.assertEqual(call(at, {})[0], 409)  # a double click
        with self.assertRaises(night.Busy):  # the nightly run uses the same lock
            night.rehearse(self.db, self.data, voice, None, self.gmail, NOW)
        for _ in range(100):
            newest = call(self.base + "/api/stage-door")[1]["nights"][:1]
            if newest and newest[0]["id"] != before:
                break
            time.sleep(0.05)
        self.assertTrue(newest[0]["running"])
        self.gate.set()
        self.assertEqual(self.finished(before)["ok"], 1)
        for _ in range(200):  # the result shows a moment before the lock is let go, and the next test needs it
            try:
                with night.lock(self.data):
                    break
            except night.Busy:
                time.sleep(0.05)
        else:
            self.fail("the rehearsal never let go of its lock")
        self.assertIn("Ada", [s["name"] for s in call(self.base + "/api/programme")[1]["singers"]])
        with self.db:
            self.db.execute("update waiting set status = 'let_go', closed_at = '' where person_id = 90")

    def test_a_rehearsal_that_died_is_not_shown_as_running(self):
        long_ago = waiting.text_time(NOW - datetime.timedelta(hours=1))
        with self.db:
            dead = self.db.execute("insert into programme (night, started_at) values ('x', ?)",
                                   (long_ago,)).lastrowid
        nights = {n["id"]: n for n in call(self.base + "/api/stage-door")[1]["nights"]}
        self.assertFalse(nights[dead]["running"])

    def test_home_needs_a_voice(self):
        with self.assertRaises(ValueError):
            server.create_app(mode="home", data=self.data, gmail=self.gmail)

    def test_other_sites_cannot_press_buttons(self):
        code, _, _ = call(self.base + "/api/audition/1", {"yes": True}, **{"X-Carol": ""})
        self.assertEqual(code, 403)

    def test_home_has_no_mock_send(self):
        self.assertIn(call(self.base + "/api/stage/abcdefgh/send", {"id": 1, "body": "x"})[0], (404, 405))


class Stage(Base):
    @classmethod
    def setUpClass(cls):
        cls.modelled = []
        cls.serve(mode="stage", ask=lambda prompt: cls.modelled.append(1) or "A tidy reply.",
                  daily_voice=8)
        ids = stage.seed(cls.db, NOW)
        assert night.rehearse(cls.db, cls.data, voice, None, None, NOW, ids)

    def say(self, session, body, kind="application/json"):
        return call(self.base + "/api/waiting/1/say", body, kind, **{"X-Session": session})

    def test_four_sing_so_a_visitor_can_reach_the_silence(self):
        show = call(self.base + "/api/programme")[1]
        self.assertEqual((len(show["singers"]), show["wings"], show["invented"]), (4, 0, True))

    def test_the_stage_says_its_cast_is_invented_not_auditioned(self):
        door = call(self.base + "/api/stage-door")[1]
        self.assertEqual({p["decided"] for p in door["people"]}, {"Nobody: this cast is invented"})
        self.assertEqual((door["tally"]["then"], door["tally"]["now"]), (4, 4))
        self.assertTrue(all(p["notes"] for p in door["people"]))

    def test_stage_ignores_legacy_box_matches_and_checks_folder_on_every_request(self):
        found = {"name": "Wedding photos", "files": 4, "link": "https://app.box.com/s/abc"}
        (self.data / "box.json").write_text(json.dumps({"w1": found}))
        self.addCleanup((self.data / "box.json").unlink)
        def matches():
            return {s["id"]: s["box"] for s in call(self.base + "/api/programme")[1]["singers"]}

        self.assertFalse(any(matches().values()))
        folder = self.data / "box-public-folder"
        folder.write_text("123")
        self.addCleanup(folder.unlink)
        self.assertFalse(any(matches().values()))
        public = self.data / "box-public.json"
        public.write_text(json.dumps({"folder": "123", "matches": {"w1": found, "w2": dict(found, link="")}}))
        self.addCleanup(public.unlink)
        boxes = matches()
        folder.write_text("456")
        self.assertFalse(any(matches().values()))
        self.assertEqual(boxes.pop("w1"), found)
        self.assertEqual(set(boxes.values()), {None})
        self.assertEqual(call(self.base + "/api/stage-door")[1]["box"], [])  # the log says only what really ran

    def test_a_shared_link_has_a_picture_of_the_invented_choir(self):
        page = urllib.request.urlopen(self.base + "/").read().decode()
        for tag in ('property="og:title"', 'property="og:description"', '.sprites.app/share.jpg"', "summary_large_image"):
            self.assertIn(tag, page)
        picture = urllib.request.urlopen(self.base + "/share.jpg")
        self.assertEqual(picture.headers["content-type"], "image/jpeg")

    def test_the_animation_library_is_served_from_here_not_from_another_site(self):
        page = urllib.request.urlopen(self.base + "/").read().decode()
        self.assertIn('src="vendor/gsap.min.js"', page)
        self.assertNotIn("//cdn", page)
        self.assertIn(b"GSAP", urllib.request.urlopen(self.base + "/vendor/gsap.min.js").read(300))

    def test_the_door_says_the_choir_is_invented_and_leaves_the_credits_backstage(self):
        door = urllib.request.urlopen(self.base + "/").read().decode()
        self.assertIn("This choir is invented. No real mail is anywhere near it.", door)
        self.assertNotIn('id="credit"', door)
        self.assertIn('id="credit"', urllib.request.urlopen(self.base + "/stage-door").read().decode())

    def test_the_page_about_your_mail_says_what_is_read_and_asks_for_nothing(self):
        door = urllib.request.urlopen(self.base + "/").read().decode()
        self.assertIn('href="/connect"', door)
        page = urllib.request.urlopen(self.base + "/connect").read().decode()
        self.assertIn("not yet on a Sprite", page)
        for control in ("<form", "<input", "<script", "accounts.google.com"):  # the signing in happens at the front door
            self.assertNotIn(control, page)

    def test_the_3d_library_is_served_from_here_and_no_script_comes_from_another_site(self):
        page = urllib.request.urlopen(self.base + "/").read().decode()
        scripts = re.findall(r"<script[^>]*\bsrc=\"([^\"]+)\"", page)
        self.assertTrue(scripts)
        for src in scripts:
            self.assertNotRegex(src, r"^(https?:)?//")
        self.assertNotIn("three", page)  # it is loaded late, by hall.js, never by the page itself
        hall = urllib.request.urlopen(self.base + "/hall.js").read().decode()
        imports = re.findall(r"from '([^']+)'", hall)
        self.assertEqual(imports, ["./vendor/three.min.js", "./scenery.js"])
        self.assertNotRegex(hall, r"https?://")
        with urllib.request.urlopen(self.base + "/vendor/three.min.js") as reply:
            self.assertIn("javascript", reply.headers["Content-Type"])
            start = reply.read(300)
        self.assertIn(b"three.js", start)
        self.assertIn(b"MIT License", start)

    def test_the_conducting_game_plays_the_real_refrain_and_decides_nothing(self):
        page = urllib.request.urlopen(self.base + "/").read().decode()
        self.assertRegex(page, r'<button id="conduct"[^>]*\bdisabled')  # it waits until the choir rests
        self.assertRegex(page, r'<p id="cue"[^>]*aria-live="polite"')  # a screen reader hears which singer is next
        game = urllib.request.urlopen(self.base + "/conduct.js").read().decode()
        notes = json.loads(re.search(r"NOTES = (\[[\d, ]+\])", game).group(1))
        self.assertEqual(notes, melody.PARTS["soprano"])  # the tune the choir sings, not one made up for the page
        self.assertNotRegex(game, r"fetch|/api/|https?://|\bimport\b")  # it asks the server nothing and loads nothing
        self.assertIn("conduct.js", urllib.request.urlopen(self.base + "/show.js").read().decode())

    def test_the_stage_door_gets_its_animation_library_from_here(self):
        page = urllib.request.urlopen(self.base + "/stage-door").read().decode()
        self.assertEqual(re.findall(r"<script[^>]*\bsrc=\"([^\"]+)\"", page), ["vendor/gsap.min.js", "stage-door.js"])

    def test_limits(self):
        self.assertEqual(self.say("session-long", clip(21), "audio/webm")[0], 413)
        try:  # the stage may hang up before the whole upload has left. That is a refusal too
            self.assertEqual(self.say("session-huge", b"x" * 3_000_000, "audio/webm")[0], 413)
        except (urllib.error.URLError, ConnectionError):
            pass
        self.assertEqual(self.say("session-junk", b"not audio", "audio/webm")[0], 400)
        self.assertEqual(self.say("bad session!", {"text": "hi"})[0], 400)
        self.heard.clear()
        short = clip(1)
        codes = [self.say("session-five", short, "audio/webm")[0] for _ in range(6)]
        self.assertEqual(codes, [200] * 5 + [429])
        codes = [self.say(f"session-day{n}", short, "audio/webm")[0] for n in range(6)]
        self.assertIn(429, codes)  # the daily cap
        self.assertLessEqual(len(self.heard), 8)
        before = len(self.modelled)
        code, said, _ = self.say("session-typed", {"text": "I am sorry, Meera"})
        self.assertEqual((code, said["draft"]), (200, "I am sorry, Meera"))  # typing still works, unpaid
        self.assertEqual(len(self.modelled), before)

    def test_no_work_is_done_for_someone_over_the_limit(self):
        for _ in range(stage.TRIES):
            self.db.execute("insert into stage_try values ('session-over', ?)", (NOW.date().isoformat(),))
        self.db.commit()
        with unittest.mock.patch.object(server.reply, "decode") as decode:
            self.assertEqual(self.say("session-over", b"anything", "audio/webm")[0], 429)
            decode.assert_not_called()

    def test_only_a_few_recordings_are_opened_at_once(self):
        slots = [server.reply.OPENING.acquire(blocking=False) for _ in range(server.reply.AT_ONCE)]
        try:
            with self.assertRaises(server.reply.BadClip) as refused:
                server.reply.decode(b"anything", 20)
        finally:
            for _ in filter(None, slots):
                server.reply.OPENING.release()
        self.assertEqual(refused.exception.status, 429)

    def test_a_small_file_cannot_fill_the_memory(self):
        """A WAV that claims one sample a second would be stretched into hours of sound."""
        size, rate = 100_000, 1
        wav = (b"RIFF" + (size + 36).to_bytes(4, "little") + b"WAVEfmt " + (16).to_bytes(4, "little")
               + b"\x01\x00\x01\x00" + rate.to_bytes(4, "little") * 2 + b"\x01\x00\x08\x00data"
               + size.to_bytes(4, "little") + b"\x80" * size)
        run = "from app import reply; import sys\ntry: reply.decode(sys.stdin.buffer.read(), 20)\n" \
              "except reply.BadClip as bad: print(bad.status)\n" \
              "import resource; print(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)"
        said = subprocess.run([sys.executable, "-c", run], input=wav, capture_output=True, check=True)
        peak = int(said.stdout.split()[-1]) // (1024 if sys.platform != "darwin" else 1024 ** 2)
        self.assertLess(peak, 200, "MB")

    def test_junk_does_not_use_up_the_days_recordings(self):
        before = self.db.execute("select count(*) from stage_try").fetchone()[0]
        self.assertEqual(self.say("session-junk2", b"not audio", "audio/webm")[0], 400)
        self.assertEqual(self.db.execute("select count(*) from stage_try").fetchone()[0], before)

    def test_strange_json_is_a_polite_no(self):
        for body in (b"[" * 19_000, b'{"text": "\\ud800", "body": "\\ud800", "id": 1}',
                     b'{"id": 1e999, "body": "x"}', b"[]", b"1"):
            self.assertEqual(self.say("session-odd", body)[0], 400, body[:20])
            self.assertEqual(call(self.base + "/api/stage/session-odd/send", body)[0], 400, body[:20])

    def test_the_ending_can_be_reached_on_a_busy_day(self):
        db = store.connect(":memory:")
        with unittest.mock.patch.object(stage, "SENDS_PER_DAY", 1):
            stage.send(db, "session-one", "2026-12-20", 1, "first")
            found = stage.send(db, "session-two", "2026-12-20", 1, "second")
        self.assertEqual((found["left"], [m["body"] for m in found["sent"]]), (True, ["second"]))
        self.assertEqual(db.execute("select count(*) from stage_sent").fetchone()[0], 1)

    def test_what_visitors_wrote_is_not_kept(self):
        db = store.connect(":memory:")
        stage.send(db, "session-old", "2026-12-20", 1, "old words")
        stage.may_record(db, "session-old", "2026-12-20", 9)
        stage.send(db, "session-new", "2026-12-22", 1, "new words")
        stage.may_record(db, "session-new", "2026-12-22", 9)
        self.assertEqual([r["body"] for r in db.execute("select body from stage_sent")], ["new words"])
        self.assertEqual(db.execute("select count(*) from stage_try").fetchone()[0], 1)

    def test_mock_send_belongs_to_one_visitor(self):
        code, sent, _ = call(self.base + "/api/stage/session-aaaa/send", {"id": 1, "body": EVIL})
        self.assertEqual((code, sent["left"], sent["sent"][0]["body"]), (200, True, EVIL))
        self.assertEqual(len(call(self.base + "/api/programme")[1]["singers"]), 4)
        self.assertNotIn(EVIL, json.dumps(call(self.base + "/api/stage-door")[1]))
        self.assertEqual(call(self.base + "/api/stage/session-aaaa/send", {"id": 99, "body": "x"})[0], 404)
        self.assertEqual(call(self.base + "/api/stage/session-aaaa/send", {"id": 1, "body": "x" * 5000})[0], 413)

    def test_a8_no_mail_can_be_reached(self):
        for path in ("waiting/1/draft", "waiting/1/check", "waiting/1/let-go", "audition/1", "rehearse"):
            self.assertIn(call(f"{self.base}/api/{path}", {"yes": False, "body": "x"})[0], (404, 405), path)
        with self.assertRaises(ValueError):
            server.create_app(mode="stage", data=self.data, gmail=lambda *a: None)

    def test_audio_path_cannot_wander(self):
        for path in ("/audio/..%2fcarol.db", "/audio/carol.db", "/audio/%2e%2e/carol.db"):
            self.assertEqual(call(self.base + path)[0], 404)
        self.assertEqual(call(self.base + "/season.mp3")[0], 404)
        self.assertEqual(call(self.base + "/api/stage-door")[1]["season"], [])

    def test_page_headers(self):
        for path in ("/", "/stage-door", "/leaflet"):
            code, page, headers = call(self.base + path)
            self.assertEqual(code, 200, path)
            policy = headers["Content-Security-Policy"]
            self.assertIn("default-src 'self'", policy)
            self.assertNotIn("unsafe", policy)


class FirstVisit(unittest.TestCase):
    """The stage is a long way from some visitors, so little is sent and nothing is found late."""

    def test_text_is_sent_small_and_songs_are_left_alone(self):
        with tempfile.TemporaryDirectory() as data, running(server.create_app("stage", data)) as url:
            code, body, heads = call(url + "/style.css", **{"Accept-Encoding": "gzip"})
            self.assertEqual((code, heads["Content-Encoding"]), (200, "gzip"))
            self.assertEqual(gzip.decompress(body), (server.WEB / "style.css").read_bytes())
            self.assertEqual(call(url + "/style.css")[2]["Content-Encoding"], None)
            self.assertIn("default-src 'self'", heads["Content-Security-Policy"])
            self.assertEqual(call(url + "/share.jpg", **{"Accept-Encoding": "gzip"})[2]["Content-Encoding"], None)

    def test_the_page_names_what_it_needs_up_front(self):
        page = (server.WEB / "index.html").read_text()
        for part in re.findall(r"^import .* from '\./(.+?)';", (server.WEB / "show.js").read_text(), re.M):
            self.assertIn(f'<link rel="modulepreload" href="{part}">', page)
        for font in ('StyleScript', 'Inter'):
            self.assertIn(f'<link rel="preload" href="fonts/{font}.woff2" as="font" type="font/woff2" crossorigin>', page)
        self.assertRegex(page, r'property="og:image" content="https://')  # other sites need the whole address


class Page(unittest.TestCase):
    def test_scripts_only_ever_set_text(self):
        web = pathlib.Path(server.__file__).parent.parent / "web"
        files = list(web.glob("*.js")) + list(web.glob("*.html"))
        self.assertTrue(files)
        for file in files:
            text = file.read_text()
            for risky in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "eval("):
                self.assertNotIn(risky, text, file.name)
            self.assertIsNone(re.search(r"\son\w+=", text) if file.suffix == ".html" else None)


if __name__ == "__main__":
    unittest.main()
