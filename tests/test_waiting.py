import datetime
import json
import re
import unittest

from app import store, waiting
from tests import threads
from tests.threads import ALL, ME, NOW, friend, msg, says, stamp


class FakeGmail:
    """Enough of Gmail's search to try the rules. Drafts are left out, as Gmail does."""

    def __init__(self):
        self.threads, self.broken, self.gone = {}, False, set()

    def put(self, thread_id, messages):
        kept = self.threads.setdefault(thread_id, [])
        for message in messages:
            kept.append({**message, "id": f"{thread_id}-{len(kept)}", "threadId": thread_id})
        kept.sort(key=lambda m: m["date"])

    def __call__(self, tool, **ask):
        if self.broken:
            raise RuntimeError("Gmail refused")
        if tool == "get_thread" and ask["threadId"] in self.gone:
            raise RuntimeError("Gmail refused get_thread")
        if tool == "get_thread":
            return {"id": ask["threadId"], "messages":
                    [m for m in self.threads[ask["threadId"]] if "DRAFT" not in m["labelIds"]]}
        assert tool == "search_threads", tool
        query, found = ask["query"], []
        to = re.search(r"to:(\S+)", query)
        for key, messages in self.threads.items():
            hits = [m for m in messages if ("SENT" if "in:sent" in query else "INBOX") in m["labelIds"]
                    and (not to or to[1] in m["toRecipients"] + m["ccRecipients"])]
            if hits:
                found.append({"id": key, "messages": hits[:5]})
        start = int(ask.get("pageToken", 0))
        page = {"threads": found[start:start + 7]}  # small pages, so paging is tried
        if start + 7 < len(found):
            page["nextPageToken"] = str(start + 7)
        return page


def world(cases):
    gmail, answers, asked = FakeGmail(), {}, []
    gmail.put("sent-0", [msg(ME, 300, "hi", [friend("someone")])])
    for number, case in enumerate(cases):
        gmail.put(f"t{number}", case["messages"])
        if case.get("elsewhere"):
            gmail.put(f"e{number}", case["elsewhere"])
        answers[f"t{number}"] = list(case["answers"])

    def ask(prompt, thread_id):
        asked.append(thread_id)
        return json.dumps(answers[thread_id].pop(0))
    return gmail, ask, asked


def rows(db):
    return {r["thread_id"]: r for r in db.execute("select * from waiting")}


class FortyThreads(unittest.TestCase):
    def test_there_are_forty(self):
        self.assertEqual(len(ALL), 40)

    def test_each_alone(self):
        for case in ALL:
            with self.subTest(case["name"]):
                gmail, ask, asked = world([case])
                db = store.connect(":memory:")
                waiting.find(db, gmail, ask, NOW)
                row = rows(db).get("t0")
                if case["want"] == "none":
                    self.assertIsNone(row)
                    self.assertEqual(bool(asked), case["calls"])
                    continue
                self.assertEqual(row["status"], "quiet" if case["want"] == "quiet" else "audition")
                self.assertEqual(row["status_reason"] == "do you know this person?",
                                 case["want"] == "unsure")
                self.assertEqual(waiting.days(row, NOW), case["days"])

    def test_all_together(self):
        gmail, ask, _ = world(ALL)
        db = store.connect(":memory:")
        waiting.find(db, gmail, ask, NOW, limit=100)
        self.assertEqual(set(rows(db)), {f"t{i}" for i, c in enumerate(ALL) if c["want"] != "none"})

    def test_ten_at_most(self):
        gmail, ask, _ = world(ALL)
        db = store.connect(":memory:")
        waiting.find(db, gmail, ask, NOW)
        self.assertEqual(sum(r["status"] == "audition" for r in rows(db).values()), 10)


class Leaving(unittest.TestCase):
    def setUp(self):
        self.gmail, self.ask, _ = world([ALL[0]])
        self.db = store.connect(":memory:")
        waiting.find(self.db, self.gmail, self.ask, NOW)
        self.id = rows(self.db)["t0"]["id"]
        waiting.confirm(self.db, self.id, NOW)

    def status(self):
        waiting.close_answered(self.db, self.gmail, NOW)
        return rows(self.db)["t0"]["status"]

    def reply(self, days=0, to=friend("meera"), thread="t0", **more):
        self.gmail.put(thread, [msg(ME, days, "Sorry!", [to], **more)])

    def test_no_reply_stays(self):
        self.assertEqual(self.status(), "singing")

    def test_draft_stays(self):
        self.reply(labels=["DRAFT"])
        self.assertEqual(self.status(), "singing")

    def test_reply_leaves(self):
        self.reply()
        self.assertEqual(self.status(), "answered")

    def test_a_copy_is_not_an_answer(self):
        for thread in ("t0", "new"):  # in their own thread, then in another
            self.reply(to=friend("other"), thread=thread, cc=[friend("meera")])
            self.assertEqual(self.status(), "singing", thread)
        self.reply()
        self.assertEqual(self.status(), "answered")

    def test_a_trailing_forward_does_not_hide_a_wait_or_go_to_the_model(self):
        question = "Could you send the photos?"
        first = msg(friend("meera"), 20, question)
        for cc in ([], [friend("meera")]):
            forwards = [msg(ME, day, "Private forwarded note", [friend("gus")], cc=cc) for day in range(9, 2, -1)]
            gmail, _, _ = world([{"messages": [first, *forwards], "answers": []}])
            db, prompts = store.connect(":memory:"), []
            waiting.find(db, gmail, lambda prompt, _: prompts.append(prompt) or json.dumps(says(question)), NOW)
            self.assertEqual(len(prompts), 1)
            self.assertIn(question, prompts[0])
            self.assertNotIn("Private forwarded note", prompts[0])
            self.assertEqual(waiting.days(rows(db)["t0"], NOW), 20)

    def test_a_forward_after_a_simultaneous_message_keeps_the_wait(self):
        question = "Could you send the photos?"
        messages = [msg(friend("meera"), 20, question), msg(ME, 20, "Hello", [friend("meera")]),
                    msg(ME, 6, "For you", [friend("gus")])]
        gmail, ask, _ = world([{"messages": messages, "answers": [says(question)]}])
        db = store.connect(":memory:")
        waiting.find(db, gmail, ask, NOW)
        self.assertEqual(waiting.days(rows(db)["t0"], NOW), 20)

    def test_a_forward_after_a_direct_reply_does_not_reopen_the_wait(self):
        messages = [msg(friend("meera"), 20, "Photos?"), msg(ME, 10, "Here", [friend("meera")]),
                    msg(ME, 6, "For you", [friend("gus")])]
        gmail, ask, asked = world([{"messages": messages, "answers": []}])
        db = store.connect(":memory:")
        waiting.find(db, gmail, ask, NOW)
        self.assertEqual((rows(db), asked), ({}, []))

    def test_a_copy_does_not_restart_the_wait(self):
        first, again = (msg(friend("meera"), days, "Could you send the photos?") for days in (20, 6))
        copy = msg(ME, 10, "fyi", [friend("other")], cc=[friend("meera")])
        for case in ({"messages": [first, copy, again]}, {"messages": [first, again], "elsewhere": [copy]}):
            gmail, ask, _ = world([{**case, "answers": [says("Could you send the photos?")] * 2}])
            db = store.connect(":memory:")
            waiting.find(db, gmail, ask, NOW)
            self.assertEqual(waiting.days(rows(db)["t0"], NOW), 20)

    def test_new_thread_to_same_address_leaves(self):
        self.reply(thread="new")
        self.assertEqual(self.status(), "answered")

    def test_verified_reply_survives_a_later_page_outage(self):
        self.reply(thread="new")
        calls = []

        def mailbox(tool, **args):
            calls.append(args.get("threadId", "search"))
            if tool == "search_threads":
                if "pageToken" in args:
                    raise RuntimeError("second page unavailable")
                return {"threads": [{"id": "new"}], "nextPageToken": "next"}
            return self.gmail(tool, **args)

        self.assertEqual(waiting.close_answered(self.db, mailbox, NOW), [self.id])
        self.assertEqual(waiting.close_answered(self.db, mailbox, NOW), [])
        self.assertEqual(calls, ["t0", "search", "new"])

    def test_a_malformed_cursor_does_not_count_as_a_complete_search(self):
        for cursor in (False, 0, [], {}, 12):
            with self.subTest(cursor=cursor), self.assertRaisesRegex(RuntimeError, "invalid"):
                list(waiting.search(lambda *args, **kwargs: {"nextPageToken": cursor}, "in:sent"))

    def test_cyclic_search_stops_and_can_be_retried(self):
        tokens = iter(["first", "next", "first"])

        def stalled(tool, **args):
            if tool == "search_threads":
                return {"threads": [], "nextPageToken": next(tokens)}
            return self.gmail(tool, **args)

        with self.assertRaisesRegex(RuntimeError, "repeated"):
            waiting.close_answered(self.db, stalled, NOW)
        self.assertEqual(rows(self.db)["t0"]["status"], "singing")
        self.reply(thread="new")
        self.assertEqual(self.status(), "answered")

    def test_look_past_a_page_of_copies_and_preserve_the_latest_reply_for_auditions(self):
        address = friend("meera")
        for index in range(7):
            self.reply(thread=f"cc{index}", to=friend("other"), cc=[address])
        self.reply(thread="earlier", days=10)
        self.reply(thread="later", days=2)
        self.assertEqual(self.status(), "answered")
        self.gmail.put("fresh", [msg(address, 15, "Have you seen the photos?"),
                                 msg(address, 5, "Can you send them?")])
        self.assertIsNone(waiting.candidate(self.db, self.gmail, {ME}, set(), "fresh", NOW))

    def test_older_mail_to_them_stays(self):
        self.reply(days=41, thread="old")
        self.assertEqual(self.status(), "singing")

    def test_mail_to_someone_else_stays(self):
        self.reply(to=friend("other"))
        self.assertEqual(self.status(), "singing")

    def test_forged_sender_stays(self):
        self.reply(labels=["INBOX"])
        self.assertEqual(self.status(), "singing")

    def test_capital_letters_in_address(self):
        self.gmail.put("caps", [msg(ME, 0, "Sorry!", ["Meera@Friends.example", friend("meera")])])
        self.assertEqual(self.status(), "answered")

    def test_gmail_failure_changes_nothing(self):
        self.reply()
        self.gmail.broken = True
        with self.assertRaises(RuntimeError):
            waiting.close_answered(self.db, self.gmail, NOW)
        self.assertEqual(rows(self.db)["t0"]["status"], "singing")

    def test_one_unreadable_thread_spoils_nothing_else(self):
        broken = {**msg(friend("odd"), 9, "Hello?"), "date": "last Tuesday"}
        self.gmail.put("odd", [broken])
        self.gmail.put("late", ALL[1]["messages"])
        self.reply()
        waiting.close_answered(self.db, self.gmail, NOW)
        waiting.find(self.db, self.gmail, lambda p, t: json.dumps(ALL[1]["answers"][0]), NOW)
        self.assertEqual({k: r["status"] for k, r in rows(self.db).items()},
                         {"t0": "answered", "late": "audition"})
        kinds = [r["detail"] for r in self.db.execute("select detail from event where kind = 'skipped'")]
        self.assertIn("unreadable thread", kinds)

    def test_an_unreadable_reply_leaves_only_that_person_on_stage(self):
        self.gmail.put("late", ALL[1]["messages"])
        waiting.find(self.db, self.gmail, lambda p, t: json.dumps(ALL[1]["answers"][0]), NOW)
        self.gmail.put("t0", [{**msg(ME, 0, "Sorry!", [friend("meera")]), "date": "never"}])
        self.gmail.put("late", [msg(ME, 0, "Sorry!", [ALL[1]["messages"][0]["sender"]])])
        waiting.close_answered(self.db, self.gmail, NOW)
        self.assertEqual({k: r["status"] for k, r in rows(self.db).items()},
                         {"t0": "singing", "late": "answered"})

    def test_a_deleted_thread_holds_nobody_else_up(self):
        self.gmail.put("late", ALL[1]["messages"])
        waiting.find(self.db, self.gmail, lambda p, t: json.dumps(ALL[1]["answers"][0]), NOW)
        self.gmail.put("late", [msg(ME, 0, "Sorry!", [ALL[1]["messages"][0]["sender"]])])
        self.gmail.gone = {"t0"}
        waiting.close_answered(self.db, self.gmail, NOW)
        waiting.find(self.db, self.gmail, self.ask, NOW)
        self.assertEqual({k: r["status"] for k, r in rows(self.db).items()},
                         {"t0": "singing", "late": "answered"})
        self.reply(thread="new")  # their thread is gone, but a reply elsewhere still counts
        self.assertEqual(self.status(), "answered")

    def test_shapes_gmail_should_never_send(self):
        for n, wrong in enumerate(({"date": "0001-01-01T00:00:00+23:00"}, {"ccRecipients": None},
                                   {"addressDisplayNames": None}, {"sender": None}, {"plaintextBody": None})):
            self.gmail.put(f"odd{n}", [{**msg(friend(f"odd{n}"), 9, "Hello?"), **wrong}])
        self.gmail.put("half", [msg(friend("half"), 9, "Hello?", name="Half \ud83d")])
        self.gmail.put("late", ALL[1]["messages"])
        good = {"late": ALL[1]["answers"][0], "half": says("Hello?")}
        waiting.find(self.db, self.gmail, lambda p, t: json.dumps(good[t]), NOW)
        self.assertEqual(set(rows(self.db)), {"t0", "late", "half"})
        self.assertIsNone(waiting.read_opinion(json.dumps(says("Hello?", topic="boats \ud83d")), "Hello?"))

    def test_a_no_is_remembered_until_they_write_again(self):
        asked = []

        def no(prompt, thread):
            asked.append(thread)
            return json.dumps(says("Hello?", person="no"))
        self.gmail.put("shop", [msg(friend("shop"), 9, "Hello?")])
        for _ in range(3):
            waiting.find(self.db, self.gmail, no, NOW)
        self.assertEqual(asked, ["shop"])
        self.gmail.put("shop", [msg(friend("shop"), 5, "Hello? Anyone?")])
        waiting.find(self.db, self.gmail, no, NOW)
        self.assertEqual(asked, ["shop"] * 2)

    def test_answers_that_make_no_sense_go_to_the_back_of_the_queue(self):
        asked = []

        def nonsense(prompt, thread):
            asked.append(thread)
            return "I would rather sing"
        self.gmail.put("a", [msg(friend("a"), 9, "Hello?"), msg(friend("a"), 8, "Hello?")])
        waiting.find(self.db, self.gmail, nonsense, NOW)
        self.gmail.put("b", [msg(friend("b"), 9, "Hello.")])
        asked.clear()
        waiting.find(self.db, self.gmail, nonsense, NOW)
        self.assertEqual(asked, ["b", "b", "a", "a"])

    def test_someone_let_go_while_the_choir_is_cast_stays_gone(self):
        self.db.execute("update waiting set status = 'let_go', closed_at = '2026-12-28T00:00:00Z'")
        real, db = self.db, self.db

        class Late:  # reads the list from just before they were let go
            def execute(self, sql, args=()):
                return db.execute("select id from waiting") if sql.startswith("select") else db.execute(sql, args)
        waiting.cast(Late())
        self.assertEqual(rows(real)["t0"]["status"], "let_go")

    def test_an_owner_whose_name_is_a_space(self):
        self.gmail.put("sent-0", [msg(ME, 1, "hi", [friend("someone")], name=" ")])
        self.assertEqual(waiting.owner(self.gmail), ({ME}, {"robin"}))

    def again(self, days_later=1):
        later = NOW + datetime.timedelta(days=days_later)
        waiting.find(self.db, self.gmail, lambda p, t: json.dumps(ALL[0]["answers"][1]), later)
        return self.db.execute("select count(*) from waiting").fetchone()[0]

    def test_same_person_is_not_added_twice(self):
        self.assertEqual(self.again(), 1)

    def test_let_go_and_elsewhere_and_not_a_person_do_not_come_back(self):
        for reason in ("let_go", "elsewhere", "not_a_person"):
            with self.subTest(reason):
                self.setUp()
                waiting.close(self.db, self.id, reason, NOW)
                self.assertEqual(rows(self.db)["t0"]["status"], reason)
                self.assertEqual(self.again(), 1)

    def test_only_code_that_found_a_reply_may_say_answered(self):
        with self.assertRaises(ValueError):
            waiting.close(self.db, self.id, "answered", NOW)

    def test_log_holds_no_mail(self):
        self.reply()
        self.status()
        log = " ".join(str(tuple(r)) for r in self.db.execute("select * from event"))
        for secret in ("wedding", "meera", "Meera", "example"):
            self.assertNotIn(secret, log)
        self.assertIn("answered", log)


class Tally(unittest.TestCase):
    """The headline number: how many on day one, how many now."""

    def setUp(self):
        self.cases = [c for c in ALL if c["want"] == "audition"][:7]
        self.gmail, ask, _ = world(self.cases)
        self.db = store.connect(":memory:")
        waiting.find(self.db, self.gmail, ask, NOW)
        self.ids = [r["id"] for r in rows(self.db).values()]

    def test_nobody_yet(self):
        self.assertIsNone(waiting.tally(self.db))

    def test_only_replies_found_in_sent_count_as_answered(self):
        later = NOW + datetime.timedelta(days=2)
        for waiting_id in self.ids[:5]:
            waiting.confirm(self.db, waiting_id, NOW)
        waiting.confirm(self.db, self.ids[5], later)
        self.gmail.put("t0", [msg(ME, 0, "Sorry!", [self.cases[0]["messages"][0]["sender"]])])
        waiting.close_answered(self.db, self.gmail, later)
        waiting.close(self.db, self.ids[1], "let_go", later)
        waiting.close(self.db, self.ids[2], "elsewhere", later)
        found = waiting.tally(self.db)
        self.assertEqual(found, {"day_one": NOW.date().isoformat(), "then": 5, "joined": 1,
                                 "answered": 1, "closed_by_you": 2, "now": 3})
        self.assertEqual(found["then"] + found["joined"] - found["answered"] - found["closed_by_you"],
                         found["now"])

    def test_someone_who_never_joined_the_choir_is_not_counted(self):
        waiting.confirm(self.db, self.ids[0], NOW)
        self.gmail.put("t1", [msg(ME, 0, "Sorry!", [self.cases[1]["messages"][0]["sender"]])])
        waiting.close_answered(self.db, self.gmail, NOW)
        waiting.close(self.db, self.ids[2], "not_a_person", NOW)
        found = waiting.tally(self.db)
        self.assertEqual((found["then"], found["answered"], found["closed_by_you"]), (1, 0, 0))


class Stage(unittest.TestCase):
    def test_four_longest_sing_and_two_wait_in_the_wings(self):
        cases = [c for c in ALL if c["want"] == "audition"][:6]
        gmail, ask, _ = world(cases)
        db = store.connect(":memory:")
        waiting.find(db, gmail, ask, NOW)
        for row in rows(db).values():
            waiting.confirm(db, row["id"], NOW)
        on = [waiting.days(r, NOW) for r in rows(db).values() if r["status"] == "singing"]
        off = [waiting.days(r, NOW) for r in rows(db).values() if r["status"] == "wings"]
        self.assertEqual((len(on), len(off)), (4, 2))
        self.assertGreaterEqual(min(on), max(off))


class Opinion(unittest.TestCase):
    good = says("Did you call?")

    def test_only_exact_json_is_accepted(self):
        text = "Did you call?"
        self.assertEqual(waiting.read_opinion(json.dumps(self.good), text), self.good)
        for bad in ("", "sorry", "[]", json.dumps({**self.good, "status": "answered"}),
                    json.dumps({**self.good, "is_person": "maybe"}),
                    json.dumps({**self.good, "quote": ""}),
                    json.dumps({**self.good, "quote": "?"}),
                    json.dumps({**self.good, "quote": 7}),
                    json.dumps({**self.good, "topic": "x" * 200}),
                    json.dumps({**self.good, "sensitive": ["none"]})):
            self.assertIsNone(waiting.read_opinion(bad, text), bad)


if __name__ == "__main__":
    unittest.main()
