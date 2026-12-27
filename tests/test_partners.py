"""Box and WorkOS keep records for the private choir. Neither is ever given a name or a word of mail."""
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

SHOW = {"night": "2026-12-27", "singers": [{"name": "Meera"}, {"name": "Tomas"}]}


class Keepers(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.data = pathlib.Path(folder.name)
        self.db = store.connect(self.data / "carol.db")
        gmail, ask, _ = world([ALL[0]])
        waiting.find(self.db, gmail, ask, NOW)
        waiting.confirm(self.db, 1, NOW)
        self.connected, self.box, self.workos = set(), [], []
        self.box_says = lambda method, path, body: (201, {"id": f"f{len(self.box)}"})
        self.workos_says = lambda method, path, body: (
            (200, {"data": [{"id": "org_1"}]}) if method == "GET" else (201, {"success": True}))

        def box(method, path, body=None):
            self.box.append((method, path, body))
            return self.box_says(method, path, body)

        def workos(method, path, body=None, key=None):
            self.workos.append((method, path, body, key))
            return self.workos_says(method, path, body)

        for name, fake in (("has", lambda provider: provider in self.connected), ("box", box), ("workos", workos)):
            patch = mock.patch.object(gateway, name, fake)
            patch.start()
            self.addCleanup(patch.stop)

    def keep(self):
        partners.keep(self.db, self.data, SHOW, waiting.text_time(NOW))

    def logged(self):
        return [(r["kind"], r["detail"]) for r in self.db.execute(
            "select kind, detail from event where kind like 'Box%' or kind like 'WorkOS%'")]

    def test_a_night_at_home_files_itself_and_the_public_stage_never_does(self):
        from app import night
        from tests.test_night import voice
        self.connected = {"box", "workos"}
        self.assertTrue(night.rehearse(self.db, self.data, voice, None, None, NOW))  # no Gmail: the stage
        self.assertEqual((self.box, self.workos), ([], []))
        gmail, _, _ = world([ALL[0]])
        self.assertTrue(night.rehearse(self.db, self.data, voice, None, gmail, NOW))
        self.assertEqual(self.box[-1][2]["name"], f"{NOW.date().isoformat()} - 1 singing - 0 answered")
        self.assertIn("carol.choir.rehearsed", [b["event"]["action"] for m, _, b, _ in self.workos if m == "POST"])

    def test_nothing_is_called_unless_you_connected_it(self):
        self.keep()
        self.assertEqual((self.box, self.workos, self.logged()), ([], [], []))

    def test_box_gets_one_folder_a_night_with_counts_and_no_names(self):
        self.connected = {"box"}
        self.keep()
        self.assertEqual(self.box, [
            ("POST", "/2.0/folders", {"name": "Carol box office", "parent": {"id": "0"}}),
            ("POST", "/2.0/folders", {"name": "2026-12-27 - 2 singing - 0 answered", "parent": {"id": "f1"}})])
        self.keep()  # the next night finds the same office
        self.assertEqual(self.box[2][2]["parent"], {"id": "f1"})
        self.assertEqual(len(self.box), 3)
        self.assertNotIn("Meera", json.dumps(self.box))
        self.assertEqual(self.logged()[0], ("Box filed", ""))

    def test_an_office_that_is_already_there_is_used(self):
        self.connected = {"box"}
        self.box_says = lambda method, path, body: (
            (409, {"context_info": {"conflicts": [{"id": "old"}]}}) if body["parent"]["id"] == "0" else (409, {}))
        self.keep()
        self.assertEqual(self.box[1][2]["parent"], {"id": "old"})
        self.assertEqual(self.logged(), [("Box filed", "")])  # tonight's folder was there too. That is fine

    def test_a_box_refusal_is_logged_by_its_number_only(self):
        self.connected = {"box"}
        self.box_says = lambda method, path, body: (403, {"message": "something private"})
        self.keep()
        self.assertEqual(self.logged(), [("Box failed", "RuntimeError")])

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

    def test_a_refusal_comes_back_as_its_number(self):
        self.fail = 409
        self.assertEqual(gateway.box("POST", "/2.0/folders", {"name": "x"}), (409, {"context_info": 1}))


if __name__ == "__main__":
    unittest.main()
