import io
import json
import pathlib
import unittest
import urllib.error
from unittest import mock

from app import gateway


class Connector(unittest.TestCase):
    def find(self, provider, match="connected"):
        gateway.connector_url.cache_clear()
        self.addCleanup(gateway.connector_url.cache_clear)
        answer = json.dumps({"match": match, "connector": {"provider": provider, "gateway_base_url": "http://gate/c1/"}})
        with mock.patch("subprocess.run", return_value=mock.Mock(stdout=answer)):
            return gateway.connector_url("google_workspace")

    def test_only_the_service_that_was_asked_for(self):
        self.assertEqual(self.find("google_workspace"), "http://gate/c1")
        with self.assertRaises(RuntimeError):  # Fly.io matches loosely, and offers Gemini for this
            self.find("gemini")
        with self.assertRaises(RuntimeError):
            self.find("google_workspace", match="restricted")

    def test_mail_can_come_through_a_connector_made_by_hand(self):
        def run(command, **_):
            asked = command[-1]
            hand = {"provider": self.provider, "gateway_base_url": "http://gate/hand"}
            found = {"match": "connected", "connector": hand} if asked == gateway.MAIL_HOST else {"match": "none"}
            return mock.Mock(stdout=json.dumps(found))
        for self.provider, works in (("custom_api", True), ("gemini", False)):
            gateway.connector_url.cache_clear()
            self.addCleanup(gateway.connector_url.cache_clear)
            with mock.patch("subprocess.run", run):
                if works:
                    self.assertEqual(gateway.mail_url(), "http://gate/hand/mcp/v1self")
                else:
                    self.assertRaises(RuntimeError, gateway.mail_url)


class Mail(unittest.TestCase):
    def setUp(self):
        self.sent = []
        self.reply = {"result": {"structuredContent": {}}}
        self.stream = False

        def urlopen(request, timeout):
            self.sent.append((request.full_url, json.loads(request.data)))
            text = json.dumps({"jsonrpc": "2.0", "id": 1, **self.reply})
            if self.stream:
                text = f"event: message\ndata: {text}\n\n"
            return io.BytesIO(text.encode())

        for target, fake in [("urllib.request.urlopen", urlopen),
                             ("app.gateway.connector_url", lambda _: "http://gate/g/c1")]:
            patch = mock.patch(target, fake)
            patch.start()
            self.addCleanup(patch.stop)

    def test_only_four_tools_can_be_called(self):
        self.assertEqual(gateway.MAIL_TOOLS, {"search_threads", "get_thread",
                                              "get_message", "create_draft"})
        for tool in ("send_message", "reply", "forward", "create_filter", "trash_thread", ""):
            with self.assertRaises(PermissionError):
                gateway.mail(tool)
        self.assertEqual(self.sent, [])  # refused before anything left the machine

    def test_calls_go_to_self_mode_only(self):
        gateway.mail("search_threads", query="in:inbox")
        url, body = self.sent[0]
        self.assertEqual(url, "http://gate/g/c1/mcp/v1self")
        self.assertEqual(body["params"], {"name": "search_threads",
                                          "arguments": {"query": "in:inbox"}})

    def test_reads_every_reply_shape(self):
        self.reply = {"result": {"structuredContent": {"id": "d1"}}}
        self.assertEqual(gateway.mail("create_draft"), {"id": "d1"})
        self.reply = {"result": {"content": [{"type": "text", "text": '{"id": "d2"}'}]}}
        self.stream = True
        self.assertEqual(gateway.mail("create_draft"), {"id": "d2"})

    def test_a_model_that_says_nothing_is_an_empty_answer(self):
        with mock.patch("urllib.request.urlopen",
                        lambda *a, **k: io.BytesIO(b'{"choices": [{"message": {"content": null}}]}')):
            self.assertEqual(gateway.ask("hello"), "")

    def test_errors_do_not_repeat_mail_text(self):
        for reply in ({"error": {"code": -1, "message": "secret words"}},
                      {"result": {"isError": True, "content": [{"text": "secret words"}]}}):
            self.reply = reply
            with self.assertRaises(RuntimeError) as caught:
                gateway.mail("get_thread", threadId="t1")
            self.assertNotIn("secret", str(caught.exception))

    def test_an_http_error_is_a_refusal_too(self):
        """However the connector says "no such thread", one thread must not look like an outage."""
        def refuse(request, timeout):
            raise urllib.error.HTTPError(request.full_url, 404, "secret words", {}, io.BytesIO(b"secret words"))
        with mock.patch("urllib.request.urlopen", refuse), self.assertRaises(RuntimeError) as caught:
            gateway.mail("get_thread", threadId="t1")
        self.assertEqual(str(caught.exception), "Gmail refused get_thread")
        self.assertTrue(caught.exception.__suppress_context__)

    def test_box_is_reached_whether_or_not_its_address_has_the_version(self):
        for address in ("https://gateway.example/box", "https://gateway.example/box/2.0"):
            asked = []

            def answer(request, timeout):
                asked.append(request.full_url)
                return io.BytesIO(b"{}")
            with mock.patch.object(gateway, "connector_url", lambda provider: address), \
                    mock.patch("urllib.request.urlopen", answer):
                gateway.box("GET", "/2.0/folders/0/items")
            self.assertEqual(asked, ["https://gateway.example/box/2.0/folders/0/items"])

    def test_the_standard_address_is_nowhere_in_the_code(self):
        root = pathlib.Path(gateway.__file__).parent.parent
        for folder in ("app", "bin", "music"):
            for path in (root / folder).glob("*.py"):
                rest = path.read_text().replace("/mcp/v1self", "")
                self.assertNotIn("/mcp/v1", rest, path)


if __name__ == "__main__":
    unittest.main()
