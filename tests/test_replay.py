"""Private rehearsal, with invented headers only."""
import json
import unittest

from app import replay


def letter(day, sender, to, *labels):
    return dict(date=f"2026-12-{day:02d}T00:00:00Z", sender=sender, toRecipients=[to], labelIds=list(labels))


ME, FRIEND = "owner@home.example", "gus@friend.example"
ASK = letter(1, FRIEND, ME, "INBOX")
SENT = letter(9, ME, FRIEND, "SENT")


class Replay(unittest.TestCase):
    def run_mail(self, messages, tools=("get_thread", "search_threads")):
        def mail(name, **args):
            if name == "search_threads":
                self.assertEqual(args, dict(query="in:sent", pageSize=20, view="THREAD_VIEW_IDS_ONLY"))
                return {"threads": [{"id": "hidden"}] * 2}
            self.assertEqual((name, args), ("get_thread", dict(threadId="hidden", messageFormat="METADATA_ONLY")))
            return {"messages": messages}
        return replay.sample(tools, mail)

    def test_replay_once_in_time_order_without_mail_in_the_report(self):
        result = self.run_mail([SENT, ASK, letter(4, ME, FRIEND, "DRAFT")])
        self.assertEqual(result, dict(threads=1, stayed_before=1, left_after=1, stayed_closed=1))
        self.assertNotIn("hidden", json.dumps(result))

    def test_false_matches(self):
        for sent in [letter(2, ME, FRIEND, "SENT"), letter(9, ME, FRIEND, "DRAFT", "SENT"),
                     dict(SENT, toRecipients=[], ccRecipients=[FRIEND]), dict(SENT, sender="someone@example.com")]:
            self.assertEqual(self.run_mail([ASK, sent])["left_after"], 0)

    def test_no_tools_or_send_enabled(self):
        for tools in [[], ["search_threads", "get_thread", "forward"]]:
            with self.assertRaises(RuntimeError):
                self.run_mail([], tools)

    def test_only_private_home(self):
        for name, auth in [("carol", "sprite"), ("carol-home", "public"), ("carol-home", None)]:
            self.assertFalse(replay.private(dict(name=name, url_settings=dict(auth=auth))))
        self.assertTrue(replay.private(dict(name="carol-home", url_settings=dict(auth="sprite"))))

    def test_public_service_overrides_private_default(self):
        self.assertFalse(replay.private(dict(name="carol-home", url_settings=dict(
            auth="sprite", services={"http": {"auth": "public"}}))))

    def test_an_unreadable_thread_cannot_pass(self):
        def mail(tool, **kwargs):
            return {"threads": [{"id": "bad"}]} if tool == "search_threads" else {}
        with self.assertRaises(KeyError):
            replay.sample(["search_threads", "get_thread"], mail)
