"""Exercise Carol's private reply check offline. Use only invented mail and in-memory SQLite.

The mailbox deliberately returns even irrelevant hits. This checks that Carol
verifies each message itself, not how a provider filters search results.
"""
import itertools
import json
import pathlib
import sys
from contextlib import closing

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from app import store, waiting
from tests.test_waiting import world
from tests.threads import ME, NOW, friend, msg, says

PERSON, OTHER = friend("meera"), friend("bao")
LABELS = {"sent": ["SENT"], "draft": ["DRAFT"], "both": ["SENT", "DRAFT"], "inbox": ["INBOX"]}
RECIPIENTS = {
    "direct": ([PERSON], []),
    "mixed_case": ([PERSON.upper()], []),
    "group": ([OTHER, PERSON], []),
    "cc_only": ([OTHER], [PERSON]),
    "other": ([OTHER], []),
}
AGES = {"earlier": 41, "equal": 40, "later": 39}


def observe(location, labels, recipients, time):
    question = "Did you ever find the wedding photos?"
    gmail, ask, _ = world([{"messages": [msg(PERSON, 40, question)], "answers": [says(question)]}])
    to, cc = RECIPIENTS[recipients]
    candidate = msg(ME, AGES[time], "Yes!", to, cc, LABELS[labels])

    def mailbox(tool, **request):
        if tool == "get_thread" and request["threadId"] == "t0":
            thread = gmail(tool, **request)
            if location == "same":
                thread["messages"].append(candidate)
            return thread
        if tool == "search_threads":
            return {"threads": [{"id": "other"}] if location == "new" else []}
        if tool == "get_thread" and request["threadId"] == "other":
            return {"messages": [candidate]}
        raise AssertionError("Unexpected mailbox operation")

    with closing(store.connect(":memory:")) as db:
        waiting.find(db, gmail, ask, NOW)
        singer, = waiting.open_rows(db)
        if not waiting.confirm(db, singer["id"], NOW) or waiting.tally(db)["now"] != 1:
            raise RuntimeError("The synthetic singer never joined")
        waiting.close_answered(db, mailbox, NOW)
        return db.execute("select status from waiting where id = ?", (singer["id"],)).fetchone()[0]


def report():
    cases = positives = false_departures = missed = 0
    failures = []
    for location, labels, recipients, time in itertools.product(("same", "new"), LABELS, RECIPIENTS, AGES):
        expected = labels == "sent" and recipients in ("direct", "mixed_case", "group") and time == "later"
        status = observe(location, labels, recipients, time)
        cases += 1
        positives += expected
        if status != ("answered" if expected else "singing"):
            failures.append({"thread": location, "labels": labels, "recipient": recipients,
                             "time": time, "expected": "answered" if expected else "singing",
                             "observed": status})
            missed += expected
            false_departures += not expected
    return {"source": "synthetic", "cases": cases, "expected_stays": cases - positives,
            "positive_controls": positives, "verified_departures": positives - missed,
            "false_departures": false_departures, "missed_departures": missed, "failures": failures}


if __name__ == "__main__":
    result = report()
    print(json.dumps(result, indent=2))
    sys.exit(1 if result["failures"] else 0)
