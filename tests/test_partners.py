"""Box, WorkOS and Pinecone keep records for the private choir. None is ever given a name or a word of mail."""
import io
import json
import pathlib
import tempfile
import unittest
import urllib.error
from unittest import mock

from app import gateway, partners, store, waiting
from tests.test_waiting import world
from tests.threads import ALL, NOW

SHOW = {"night": "2026-12-27", "singers": [{"id": "w1", "name": "Meera"}, {"id": "w2", "name": "Tomas"}]}
NIGHT = {"night": "2026-12-27", "singers": [
    {"name": "Meera", "days": 3, "cents_off": 0, "verse": "Meera sent the photos"},
    {"name": "Tomas", "days": 40, "cents_off": -50, "verse": "Tomas asked twice"},
    {"name": "Ines", "days": 120, "cents_off": 90, "verse": "Ines is still waiting"}]}


class Keepers(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.data = pathlib.Path(folder.name)
        self.db = store.connect(self.data / "carol.db")
        gmail, ask, _ = world([ALL[0]])
        waiting.find(self.db, gmail, ask, NOW)
        waiting.confirm(self.db, 1, NOW)
        self.connected, self.box, self.workos, self.pinecone = set(), [], [], []
        self.pinecone_says = lambda path, body: (200, {"upsertedCount": 1} if "upsert" in path else {"matches": []})
        self.box_says = lambda method, path, body: (
            (200, {"total_count": 0, "entries": []}) if method == "GET" else (201, {"id": f"f{len(self.box)}"}))
        self.workos_says = lambda method, path, body: (
            (200, {"data": [{"id": "org_1"}]}) if method == "GET" else (201, {"success": True}))

        def box(method, path, body=None):
            self.box.append((method, path, body))
            return self.box_says(method, path, body)

        def workos(method, path, body=None, key=None):
            self.workos.append((method, path, body, key))
            return self.workos_says(method, path, body)

        def pinecone(path, body):
            self.pinecone.append((path, body))
            return self.pinecone_says(path, body)

        for name, fake in (("has", lambda provider: provider in self.connected), ("box", box), ("workos", workos),
                           ("pinecone", pinecone)):
            patch = mock.patch.object(gateway, name, fake)
            patch.start()
            self.addCleanup(patch.stop)

    def keep(self, show=SHOW):
        partners.keep(self.db, self.data, show, waiting.text_time(NOW))

    def cupboard(self, *items, inside=4):
        """A pretend Box: what lies at the top of it, and how many files are in any folder."""
        self.connected = {"box"}
        self.db.execute("update waiting set topic = 'wedding photos' where id = 1")

        def says(method, path, body):
            if method == "POST":
                return 201, {"id": "f1"}
            if path.startswith("/2.0/folders/0/items"):
                return 200, {"total_count": len(items), "entries": list(items)}
            return 200, {"total_count": inside, "entries": []}
        self.box_says = says

    def found(self, show=None):
        self.keep(show or {"night": "2026-12-27", "singers": [{"id": "w1", "name": "Meera"}]})
        return partners.found_in_box(self.data)

    def filed(self):
        return [call for call in self.box if call[0] == "POST"]

    def logged(self):
        return [(r["kind"], r["detail"]) for r in self.db.execute(
            "select kind, detail from event where kind like 'Box%' or kind like 'WorkOS%' or kind like 'Pinecone%'")]

    def test_a_night_at_home_files_itself_and_the_public_stage_never_does(self):
        from app import night
        from tests.test_night import voice
        self.connected = {"box", "workos", "pinecone"}
        self.assertTrue(night.rehearse(self.db, self.data, voice, None, None, NOW))  # no Gmail: the stage
        self.assertEqual((self.box, self.workos, self.pinecone), ([], [], []))
        gmail, _, _ = world([ALL[0]])
        self.assertTrue(night.rehearse(self.db, self.data, voice, None, gmail, NOW))
        self.assertEqual(self.filed()[-1][2]["name"], f"{NOW.date().isoformat()} - 1 singing - 0 answered")
        self.assertIn("carol.choir.rehearsed", [b["event"]["action"] for m, _, b, _ in self.workos if m == "POST"])
        self.assertEqual(self.pinecone[0][1]["vectors"][0]["id"], NOW.date().isoformat())
        self.assertEqual(self.pinecone[0][1]["vectors"][0]["metadata"]["singing"], 1)

    def test_nothing_is_called_unless_you_connected_it(self):
        self.keep()
        self.assertEqual((self.box, self.workos, self.pinecone, self.logged()), ([], [], [], []))

    def test_box_gets_one_folder_a_night_with_counts_and_no_names(self):
        self.connected = {"box"}
        self.keep()
        self.assertEqual(self.filed(), [
            ("POST", "/2.0/folders", {"name": "Carol box office", "parent": {"id": "0"}}),
            ("POST", "/2.0/folders", {"name": "2026-12-27 - 2 singing - 0 answered", "parent": {"id": "f1"}})])
        self.keep()  # the next night finds the same office
        self.assertEqual(self.filed()[2][2]["parent"], {"id": "f1"})
        self.assertEqual(len(self.filed()), 3)
        self.assertNotIn("Meera", json.dumps(self.box))
        self.assertEqual(self.logged()[0], ("Box filed", ""))

    def test_what_they_asked_for_is_found_in_your_box(self):
        self.cupboard({"type": "file", "id": "1", "name": "Tax.pdf"},
                      {"type": "folder", "id": "2", "name": "Photos, Wedding (June)",
                       "shared_link": {"url": "https://app.box.com/s/abc", "effective_access": "open"}})
        self.assertEqual(self.found(), {"w1": {"name": "Photos, Wedding (June)", "files": 4,
                                               "link": "https://app.box.com/s/abc"}})
        self.assertIn(("Box looked", "found 1 of 1"), self.logged())

    def test_looking_tells_box_nothing_about_who_or_what(self):
        self.cupboard({"type": "folder", "id": "2", "name": "Wedding photos"})
        self.found()
        looked = [(method, path, body) for method, path, body in self.box if method == "GET"]
        self.assertEqual(len(looked), 2)
        for word in ("meera", "wedding", "photos", "@"):
            self.assertNotIn(word, json.dumps(self.box).lower())
        self.assertEqual({method for method, _, _ in self.box}, {"GET", "POST"})  # nothing is changed or shared
        self.assertEqual({path for method, path, _ in self.box if method == "POST"}, {"/2.0/folders"})

    def test_a_link_is_used_only_if_you_opened_it_to_everyone(self):
        for shared in (None, {"url": "https://app.box.com/s/abc", "effective_access": "company"},
                       {"url": "https://box.com.evil.example/s/abc", "effective_access": "open"},
                       {"url": "javascript:alert(1)", "effective_access": "open"}):
            self.cupboard({"type": "file", "id": "2", "name": "wedding photos.zip", "shared_link": shared})
            self.assertEqual(self.found(), {"w1": {"name": "wedding photos.zip", "files": 1, "link": ""}}, shared)

    def test_a_second_match_clears_the_suggestion_in_either_order(self):
        first = {"type": "folder", "id": "10", "name": "Wedding photos",
                 "shared_link": {"url": "https://app.box.com/s/demo1", "effective_access": "open"}}
        second = {"type": "file", "id": "11", "name": "June wedding photos.zip",
                  "shared_link": {"url": "https://app.box.com/s/demo2", "effective_access": "open"}}
        self.cupboard(first)
        self.assertTrue(self.found())
        for pair in ((first, second), (second, first)):
            self.box.clear()
            self.cupboard(*pair)
            self.assertEqual(self.found(), {})
            self.assertEqual(len([x for x in self.box if x[0] == "GET"]), 1)
        self.assertIn(("Box looked", "found 0 of 1, 1 ambiguous"), self.logged())
        self.assertNotIn("wedding", str(self.logged()).lower())

    def test_an_ambiguous_request_leaves_other_singers_alone(self):
        gmail, ask, _ = world([ALL[1]])
        waiting.find(self.db, gmail, ask, NOW)
        self.db.execute("update waiting set topic = 'train tickets' where id = 2")
        self.cupboard({"type": "file", "name": "Wedding photos.zip"},
                      {"type": "file", "name": "Other wedding photos.zip"},
                      {"type": "file", "name": "Train tickets.pdf"})
        self.assertEqual(self.found(SHOW), {"w2": {"name": "Train tickets.pdf", "files": 1, "link": ""}})
        self.assertIn(("Box looked", "found 1 of 2, 1 ambiguous"), self.logged())

    def test_partial_listing_or_failed_refresh_cannot_reuse_an_old_suggestion(self):
        item = {"type": "file", "name": "Wedding photos"}
        for response in ((200, {"entries": [item], "total_count": 1001}),
                         (200, {"entries": [item], "total_count": 1, "next_marker": "more"}),
                         (200, {"entries": [item]}), (503, {})):
            self.cupboard(item)
            self.assertTrue(self.found())
            self.box_says = lambda method, path, body: response if method == "GET" else (201, {"id": "1"})
            self.assertEqual(self.found(), {})

    def test_half_a_match_or_an_empty_folder_is_not_a_find(self):
        self.cupboard({"type": "folder", "id": "2", "name": "Photos"}, {"type": "folder", "id": "3", "name": "Wedding"})
        self.assertEqual(self.found(), {})
        self.cupboard({"type": "folder", "id": "2", "name": "Wedding photos"}, inside=0)
        self.assertEqual(self.found(), {})

    def test_a_find_goes_when_the_file_or_box_itself_is_gone(self):
        self.cupboard({"type": "file", "id": "2", "name": "Wedding photos.zip"})
        self.assertTrue(self.found())
        self.cupboard()
        self.assertEqual(self.found(), {})
        self.cupboard({"type": "file", "id": "2", "name": "Wedding photos.zip"})
        self.assertTrue(self.found())
        self.connected = set()
        self.assertEqual(self.found(), {})

    def stage(self):
        partners.keep(self.db, self.data, SHOW, waiting.text_time(NOW), stage=True)
        return partners.found_in_box(self.data, stage=True)

    def test_stage_needs_an_explicit_non_root_folder_before_any_box_call(self):
        self.connected = {"box"}
        for folder in (None, "", "0", "00", "../123", "123/4", "123\n456"):
            if folder is not None:
                (self.data / "box-public-folder").write_text(folder)
            self.assertEqual(self.stage(), {})
        self.assertEqual(self.box, [])

    def test_stage_ignores_malformed_cache_and_extra_fields(self):
        (self.data / "box-public-folder").write_text("123")
        cache = self.data / "box-public.json"
        for bad in ([], {"folder": "123"}, {"folder": "123", "matches": {"w1": None}}):
            cache.write_text(json.dumps(bad))
            self.assertEqual(partners.found_in_box(self.data, stage=True), {})
        item = {"name": "Photos", "files": 1, "link": "https://app.box.com/s/abc"}
        cache.write_text(json.dumps({"folder": "123", "matches": {"w1": dict(item, extra="ignored")}}))
        self.assertEqual(partners.found_in_box(self.data, stage=True), {"w1": item})

    def test_stage_looks_only_in_the_demo_folder_and_skips_closed_matches(self):
        (self.data / "box-public-folder").write_text("123\n")
        self.cupboard()
        link = "https://app.box.com/s/abc"
        entries = [{"type": "file", "name": "Private wedding photos"},
                   {"type": "file", "name": "Wedding photos", "shared_link": {"url": link, "effective_access": "open"}}]
        self.box_says = lambda method, path, body: (201, {"id": "9"}) if method == "POST" else (200, {"entries": entries, "total_count": len(entries)})
        self.assertEqual(self.stage(), {"w1": {"name": "Wedding photos", "files": 1, "link": link}})
        self.assertEqual([path for method, path, _ in self.box if method == "GET"],
                         ["/2.0/folders/123/items?limit=1000&fields=type,id,name,shared_link"])
        self.assertEqual(partners.found_in_box(self.data), {})
        entries.append(dict(entries[1], name="Other wedding photos"))
        self.assertEqual(self.stage(), {})
        entries.pop()
        self.assertTrue(self.stage())
        self.box_says = lambda *args: (403, {})
        self.assertEqual(self.stage(), {})

    def test_the_public_stage_keeps_box_and_nothing_else(self):
        (self.data / "box-public-folder").write_text("123")
        self.connected = {"box", "workos", "pinecone"}
        self.stage()
        self.assertEqual([body["parent"] for _, _, body in self.filed()], [{"id": "123"}])
        self.assertEqual((self.workos, self.pinecone), ([], []))

    def test_an_office_that_is_already_there_is_used(self):
        self.connected = {"box"}
        self.box_says = lambda method, path, body: (
            (200, {"entries": []}) if method == "GET" else
            (409, {"context_info": {"conflicts": [{"id": "old"}]}}) if body["parent"]["id"] == "0" else (409, {}))
        self.keep()
        self.assertEqual(self.box[1][2]["parent"], {"id": "old"})
        self.assertEqual(self.logged()[0], ("Box filed", ""))  # tonight's folder was there too. That is fine

    def test_a_box_refusal_is_logged_by_its_number_only(self):
        self.connected = {"box"}
        self.box_says = lambda method, path, body: (403, {"message": "something private"})
        self.keep()
        self.assertEqual(self.logged(), [("Box failed", "RuntimeError")] * 2)  # filing, then looking

    def test_workos_hears_who_decided_and_never_who_they_are(self):
        self.connected = {"workos"}
        waiting.close(self.db, 1, "let_go", NOW)
        self.keep()
        sent = [body for method, _, body, _ in self.workos if method == "POST"]
        self.assertEqual([(e["event"]["action"], e["event"]["actor"]["type"]) for e in sent],
                         [("carol.singer.confirmed", "owner"), ("carol.singer.let_go", "owner")])
        self.assertEqual(sent[0]["organization_id"], "org_1")
        self.assertEqual(sent[0]["event"]["targets"], [{"type": "singer", "id": "1"}])
        for word in ("meera", "kapoor", "photos", "example"):
            self.assertNotIn(word, json.dumps(self.workos).lower())
        self.assertEqual(len({key for *_, key in self.workos if key}), 2)  # each event has its own key
        self.keep()
        self.assertEqual(len([1 for method, *_ in self.workos if method == "POST"]), 2)  # nothing is sent twice

    def test_workos_picks_up_where_a_refusal_stopped_it(self):
        self.connected = {"workos"}
        waiting.close(self.db, 1, "let_go", NOW)
        good = self.workos_says
        self.workos_says = lambda method, path, body: (
            (422, {}) if method == "POST" and body["event"]["action"].endswith("let_go") else good(method, path, body))
        self.keep()
        self.assertEqual(self.logged(), [("WorkOS failed", "RuntimeError")])
        self.workos_says = good
        self.keep()
        actions = [body["event"]["action"] for method, _, body, _ in self.workos if method == "POST"]
        self.assertEqual(actions, ["carol.singer.confirmed", "carol.singer.let_go", "carol.singer.let_go"])

    def test_pinecone_gets_eight_numbers_a_night_and_not_one_word(self):
        self.connected = {"pinecone"}
        self.pinecone_says = lambda path, body: (200, {"matches": [
            {"id": "2026-12-27", "score": 1.0}, {"id": "2026-12-20", "score": 0.93217}]})
        self.keep(NIGHT)
        (up, sent), (ask, query) = self.pinecone
        self.assertEqual((up, ask), ("/vectors/upsert", "/query"))
        vector, = sent["vectors"]
        self.assertEqual(vector["id"], "2026-12-27")
        self.assertEqual((len(vector["values"]), partners.SOUND), (8, 8))
        self.assertAlmostEqual(sum(v * v for v in vector["values"]), 1, places=4)
        self.assertEqual(vector["metadata"], {"singing": 3, "longest_days": 120})
        self.assertEqual(query, {"vector": vector["values"], "topK": 2, "includeValues": False,
                                 "includeMetadata": False})

        def words(thing):  # every string anywhere in what was sent, keys left out
            if isinstance(thing, dict):
                return [w for v in thing.values() for w in words(v)]
            if isinstance(thing, list):
                return [w for v in thing for w in words(v)]
            return [thing] if isinstance(thing, str) else []
        self.assertEqual(words([body for _, body in self.pinecone]), ["2026-12-27"])  # the date, and only numbers
        for word in ("meera", "tomas", "ines", "photos", "example", "@"):
            self.assertNotIn(word, json.dumps(self.pinecone).lower())
        self.assertEqual(self.logged(), [("Pinecone remembered", "2026-12-20 0.932")])  # it skipped tonight itself

    def test_the_sound_of_a_night_is_its_waits_and_how_far_off_it_sings(self):
        sound = partners.sound(NIGHT)
        self.assertEqual((sound[0], sound[1], sound[2]), (sound[3], 0, sound[3]))  # a third each, none at 7 to 29 days
        self.assertGreater(sound[4], 0)  # two of the three are off the note
        self.assertEqual(sound[7], 0)
        self.assertNotEqual(sound, partners.sound({**NIGHT, "singers": NIGHT["singers"][:1]}))
        self.assertEqual(partners.sound({"night": "2026-12-27", "singers": []}), [0, 0, 0, 0, 0, 0, 0, 1])  # silence

    def test_the_same_night_twice_is_one_night_in_pinecone(self):
        self.connected = {"pinecone"}
        self.keep(NIGHT)
        self.keep(NIGHT)
        ups = [body["vectors"] for path, body in self.pinecone if path == "/vectors/upsert"]
        self.assertEqual(ups[0], ups[1])  # the same id and the same numbers: Pinecone writes over it
        self.assertEqual(self.logged(), [("Pinecone remembered", "")] * 2)  # no earlier night yet

    def test_a_pinecone_refusal_is_logged_by_its_kind_and_the_night_goes_on(self):
        from app import night
        from tests.test_night import voice
        self.connected = {"pinecone"}
        self.pinecone_says = lambda path, body: (403, {"message": "something private"})
        gmail, _, _ = world([ALL[0]])
        self.assertTrue(night.rehearse(self.db, self.data, voice, None, gmail, NOW))
        self.assertEqual(self.logged(), [("Pinecone failed", "RuntimeError")])

    def test_what_pinecone_answers_is_never_trusted_into_the_log(self):
        self.connected = {"pinecone"}
        self.pinecone_says = lambda path, body: (200, {"matches": [{"id": "Meera said hello", "score": "x"}]})
        self.keep(NIGHT)
        self.assertEqual(self.logged(), [("Pinecone remembered", "")])


class Wire(unittest.TestCase):
    def setUp(self):
        self.sent, self.fail = [], None

        def urlopen(request, timeout):
            self.sent.append(request)
            if self.fail:
                raise urllib.error.HTTPError(request.full_url, self.fail, "no", {}, io.BytesIO(b'{"context_info": 1}'))
            return io.BytesIO(b'{"id": "9"}')

        for target, fake in (("urllib.request.urlopen", urlopen),
                             ("app.gateway.connector_url", lambda provider: f"http://gate/{provider}/c1")):
            patch = mock.patch(target, fake)
            patch.start()
            self.addCleanup(patch.stop)

    def test_no_key_ever_leaves_carol(self):
        self.assertEqual(gateway.box("POST", "/2.0/folders", {"name": "x"}), (200, {"id": "9"}))
        self.assertEqual(gateway.workos("POST", "/audit_logs/events", {"a": 1}, key="k1"), (200, {"id": "9"}))
        box, workos = self.sent
        self.assertEqual((box.full_url, workos.full_url), ("http://gate/box/c1/2.0/folders", "http://gate/workos/c1/audit_logs/events"))
        self.assertEqual(workos.get_header("Idempotency-key"), "k1")
        for request in self.sent:
            self.assertIsNone(request.get_header("Authorization"))

    def test_pinecone_is_told_which_api_it_speaks_and_sent_no_key(self):
        self.assertEqual(gateway.pinecone("/query", {"topK": 2}), (200, {"id": "9"}))
        request, = self.sent
        self.assertEqual((request.full_url, request.get_method()), ("http://gate/pinecone/c1/query", "POST"))
        self.assertEqual(request.get_header("X-pinecone-api-version"), "2026-07")
        self.assertIsNone(request.get_header("Api-key"))
        self.assertIsNone(request.get_header("Authorization"))

    def test_a_refusal_comes_back_as_its_number(self):
        self.fail = 409
        self.assertEqual(gateway.box("POST", "/2.0/folders", {"name": "x"}), (409, {"context_info": 1}))


if __name__ == "__main__":
    unittest.main()
