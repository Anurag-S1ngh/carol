"""Replay a bounded sample of already sent replies. No mailbox writes or stored headers."""
from contextlib import closing

from app import store, waiting


def private(info):
    settings = info.get("url_settings") or {}
    services = settings.get("services") or {}
    return (info.get("name") == "carol-home" and settings.get("auth") == "sprite"
            and all(service.get("auth") == "sprite" for service in services.values()))


def pair(messages):
    """First direct reply after a 3–365 day wait, at most one per thread."""
    pending = {}
    for message in sorted(messages, key=waiting.when):
        if {"DRAFT", "TRASH", "SPAM"}.intersection(message.get("labelIds", [])):
            continue
        sender = waiting.sender(message)
        if not waiting.ADDRESS.fullmatch(sender):
            continue
        if not waiting.is_mine(message):
            if not waiting.AUTOMATIC.search(sender.split("@")[0]):
                pending.setdefault(sender, message)
            continue
        for person in list(pending):
            if not waiting.answers(message, person):
                continue
            start = pending.pop(person)
            if sender == person or sender not in waiting.recipients(start):
                continue
            if 3 <= (waiting.when(message) - waiting.when(start)).days <= 365:
                return start, message


def verify(start, sent):
    """Exercise the production transition on two snapshots of the same thread."""
    snapshot = [start]

    def history(tool, **kwargs):
        if tool == "get_thread":
            return {"messages": snapshot}
        if tool == "search_threads":
            return {"threads": []}  # This replay has no other threads.
        raise RuntimeError("unexpected mailbox operation")

    with closing(store.connect(":memory:")) as db:
        db.execute("insert into person values (1, ?, '', ?)", (waiting.sender(start), start["date"]))
        db.execute("insert into waiting (person_id, thread_id, message_id, waiting_since, quote, topic, status)"
                   " values (1, 'sample', 'first', ?, '', '', 'singing')", (start["date"],))
        now = waiting.when(sent)
        if waiting.close_answered(db, history, now) or len(waiting.open_rows(db)) != 1:
            raise RuntimeError("early departure")
        snapshot.append(sent)
        if len(waiting.close_answered(db, history, now)) != 1:
            raise RuntimeError("missed reply")
        if waiting.close_answered(db, history, now) or waiting.open_rows(db):
            raise RuntimeError("repeat departure")


def sample(tools, mail):
    if not {"search_threads", "get_thread"}.issubset(tools) or {"send_message", "reply", "forward"}.intersection(tools):
        raise RuntimeError("unexpected Gmail tools")
    found = mail("search_threads", query="in:sent", pageSize=20, view="THREAD_VIEW_IDS_ONLY")
    ids = dict.fromkeys(t["id"] for t in found.get("threads", [])[:20])
    verified = 0
    for thread in ids:
        messages = mail("get_thread", threadId=thread, messageFormat="METADATA_ONLY")["messages"]
        episode = pair(messages)
        if episode:
            verify(*episode)
            verified += 1
    return dict(threads=len(ids), stayed_before=verified, left_after=verified, stayed_closed=verified)
