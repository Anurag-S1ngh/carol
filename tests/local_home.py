"""Try the private side with an invented inbox:  python -m tests.local_home

Twenty seconds after you save a draft, the pretend Gmail sends it for you.
"""
import datetime
import json
import pathlib
import tempfile
import time

import uvicorn

from app import night, server, store, waiting
from app.local import speak
from tests import threads
from tests.test_waiting import world

NOW = datetime.datetime.now(datetime.timezone.utc)
DELAY = 20


def main():
    late = NOW - threads.NOW
    cases = [c for c in threads.ALL if c["want"] in ("audition", "unsure", "quiet")][:3] + \
            [c for c in threads.ALL if c["want"] in ("unsure", "quiet")]
    for message in {id(m): m for c in cases for m in c["messages"]}.values():
        message["date"] = waiting.text_time(waiting.when(message) + late)
    inbox, ask, _ = world(cases)
    outbox = []

    def gmail(tool, **asked):
        for item in [i for i in outbox if time.time() > i[0]]:
            outbox.remove(item)
            inbox.put(item[1], [item[2]])
        if tool == "get_message":
            return {"subject": "hello"}
        if tool == "create_draft":
            sent = threads.msg(threads.ME, 0, asked["body"], asked["to"])
            sent["date"] = waiting.text_time(datetime.datetime.now(datetime.timezone.utc)
                                             + datetime.timedelta(seconds=DELAY))
            outbox.append((time.time() + DELAY, asked["replyToMessageId"].split("-")[0], sent))
            return {"id": "d1", "viewUrl": "https://mail.google.com/mail/#drafts"}
        return inbox(tool, **asked)

    with tempfile.TemporaryDirectory() as folder:
        data = pathlib.Path(folder)
        db = store.connect(data / "carol.db")
        waiting.find(db, gmail, ask, NOW)
        for row in waiting.open_rows(db)[:2]:
            waiting.confirm(db, row["id"], NOW)
        print("rehearsed:", night.rehearse(db, data, speak, None, gmail, NOW))
        uvicorn.run(server.create_app("home", data, gmail=gmail, speak=speak), port=8081, log_level="warning")


if __name__ == "__main__":
    main()
