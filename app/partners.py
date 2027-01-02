"""Box, WorkOS and Pinecone, each only if you connected it. Box also works for the public stage, with a Box of its own.

None is given a name, an address or a word of mail:
Box gets counts and is asked for a list of what it holds, WorkOS gets who decided what about singer number so-and-so, and Pinecone gets eight numbers a night.
"""
import json
import math
import re
import urllib.parse

from app import gateway, store, waiting

OFFICE = "Carol box office"
# What goes in the audit trail, and who made the decision. Code only ever decides "answered".
DECIDED_BY = {"confirmed": "owner", "answered": "code", "let_go": "owner", "elsewhere": "owner",
              "not_a_person": "owner", "rehearsed": "code"}


def _notes(data):
    file = data / "partners.json"
    return json.loads(file.read_text()) if file.exists() else {}


def _save(data, notes):
    (data / "partners.json").write_text(json.dumps(notes))


def box_office(data):
    notes = _notes(data)
    if "box_office" not in notes:
        status, made = gateway.box("POST", "/2.0/folders", {"name": OFFICE, "parent": {"id": "0"}})
        if status == 409:  # it is there from an earlier season
            made = made["context_info"]["conflicts"][0]
        elif status >= 300:
            raise RuntimeError(f"Box refused the office: {status}")
        notes["box_office"] = made["id"]
        _save(data, notes)
    return notes["box_office"]


def file_in_box(db, data, show, folder):
    """At home use the box office. On stage file the counts inside the demo folder."""
    parent = box_office(data) if folder == "0" else folder
    answered = (waiting.tally(db) or {}).get("answered", 0)
    name = f"{show['night']} - {len(show['singers'])} singing - {answered} answered"
    status, _ = gateway.box("POST", "/2.0/folders", {"name": name, "parent": {"id": parent}})
    if status >= 300 and status != 409:  # 409: tonight is already filed
        raise RuntimeError(f"Box refused tonight's folder: {status}")


def words_in(text):
    return set(re.findall(r"\w+", text.lower()))


def public_folder(data):
    """The stage operator must choose a demo folder. The root is never public."""
    try:
        folder = (data / "box-public-folder").read_text(encoding="ascii").strip()
    except (OSError, UnicodeError):
        return None
    return folder if re.fullmatch(r"[1-9][0-9]{0,19}", folder) else None


def box_link(link):
    if not isinstance(link, str) or "\\" in link:
        return False
    try:
        url = urllib.parse.urlsplit(link)
        return url.scheme == "https" and (url.hostname or "").endswith(".box.com") and not url.username
    except ValueError:
        return False


def look_in_box(db, data, show, folder="0"):
    """Is a thing they asked for already in this folder? The matching is done here, so Box never learns who or what.

    Carol never shares anything. She uses a link only if you already opened it to anyone who has it.
    """
    public = folder != "0"
    status, top = gateway.box("GET", f"/2.0/folders/{folder}/items?limit=1000&fields=type,id,name,shared_link")
    if status >= 300:
        raise RuntimeError(f"Box refused to look: {status}")
    entries = top["entries"]
    if top.get("total_count") != len(entries) or top.get("next_marker"):
        return "incomplete listing, no suggestions"
    found, ambiguous = {}, 0
    for singer in show["singers"]:
        row = db.execute("select topic from waiting where id = ?", (int(singer["id"][1:]),)).fetchone()
        asked = words_in(row["topic"] or "") if row else set()
        if not asked:
            continue
        matches = []
        for thing in entries:
            if thing["type"] not in ("file", "folder") or not asked <= words_in(thing["name"]):
                continue
            shared = thing.get("shared_link") or {}
            link = shared.get("url") or ""
            opened = shared.get("effective_access") == "open" and box_link(link)
            if public and not opened:
                continue
            matches.append((thing, link if opened else ""))
            if len(matches) == 2:
                break  # Neither the listing order nor a shorter name tells us which one they want.
        if len(matches) != 1:
            ambiguous += int(len(matches) > 1)
            continue
        thing, link = matches[0]
        files = 1
        if thing["type"] == "folder":
            status, inside = gateway.box("GET", f"/2.0/folders/{thing['id']}/items?limit=1&fields=id")
            files = inside.get("total_count", 0) if status < 300 else 0
        if files:
            found[singer["id"]] = {"name": thing["name"], "files": files, "link": link}
    target = data / ("box-public.json" if public else "box.json")
    fresh = target.with_suffix(".new")
    fresh.write_text(json.dumps({"folder": folder, "matches": found} if public else found))
    fresh.replace(target)
    detail = f"found {len(found)} of {len(show['singers'])}"
    return f"{detail}, {ambiguous} ambiguous" if ambiguous else detail


def found_in_box(data, *, stage=False):
    """What the last look found, by singer."""
    if stage:
        folder = public_folder(data)
        if not folder:
            return {}
        try:
            saved = json.loads((data / "box-public.json").read_text())
        except (OSError, ValueError):
            return {}
        if not isinstance(saved, dict) or saved.get("folder") != folder or not isinstance(saved.get("matches"), dict):
            return {}
        return {key: {"name": item["name"], "files": item["files"], "link": item["link"]}
                for key, item in saved["matches"].items()
                if isinstance(item, dict) and isinstance(item.get("name"), str)
                and type(item.get("files")) is int and item["files"] > 0 and box_link(item.get("link"))}
    file = data / "box.json"
    try:
        return json.loads(file.read_text())
    except FileNotFoundError:
        return {}


def tell_workos(db, data):
    """Send each new decision to WorkOS Audit Logs, oldest first. Returns how many went."""
    notes = _notes(data)
    if "workos_org" not in notes:
        status, found = gateway.workos("GET", "/organizations?limit=1")
        if status >= 300 or not found.get("data"):
            raise RuntimeError(f"WorkOS has no organization to file under: {status}")
        notes["workos_org"] = found["data"][0]["id"]
        _save(data, notes)
    marks = ", ".join("?" * len(DECIDED_BY))
    new = db.execute(f"select id, at, kind, waiting_id from event where id > ? and kind in ({marks})"
                     " order by id limit 200", (notes.get("workos_sent", 0), *DECIDED_BY)).fetchall()
    for row in new:
        who = DECIDED_BY[row["kind"]]
        one = row["waiting_id"] is not None
        event = {"action": f"carol.{'singer' if one else 'choir'}.{row['kind']}", "occurred_at": row["at"],
                 "version": 1, "actor": {"type": who, "id": "carol" if who == "code" else "owner"},
                 "targets": [{"type": "singer", "id": str(row["waiting_id"])} if one
                             else {"type": "choir", "id": "home"}],
                 "context": {"location": "127.0.0.1"}}  # there is no visitor. The Sprite did this itself
        status, _ = gateway.workos("POST", "/audit_logs/events",
                                   {"organization_id": notes["workos_org"], "event": event},
                                   key=f"carol-{row['id']}-{row['at']}")
        if status >= 300:
            raise RuntimeError(f"WorkOS refused {event['action']}: {status}")
        notes["workos_sent"] = row["id"]
        _save(data, notes)  # after each one, so a refusal never sends the earlier ones twice
    return len(new)


# What Pinecone holds for a night: eight numbers, then scaled so they have length 1. Make the index with
# dimension 8 and the cosine metric.
#   0-3  the share of singers who have waited under 7 days, 7 to 29, 30 to 89, and 90 or more
#   4    how far off the note they sing on average, where 1 is the full 90 cents
#   5    the longest wait, where 1 is a year or more
#   6    how many sing, where 1 is twelve or more
#   7    1 if nobody sings. Without it a silent night is all zeros, which Pinecone will not take
SOUND = 8
BANDS = (7, 30, 90)  # the same steps as music/pitch.py


def sound(show):
    singers = show["singers"]
    if not singers:
        return [0.0] * 7 + [1.0]
    days = [s["days"] for s in singers]
    shares = [sum(1 for d in days if sum(d >= b for b in BANDS) == band) / len(days) for band in range(4)]
    raw = shares + [sum(abs(s["cents_off"]) for s in singers) / len(singers) / 90,
                    min(max(days) / 365, 1), min(len(singers) / 12, 1), 0.0]
    length = math.sqrt(sum(v * v for v in raw))
    return [round(v / length, 6) for v in raw]


def remember_in_pinecone(show):
    """Tonight's eight numbers go in under tonight's date, so a second run writes over the first.

    Returns the earlier night that sounded most like it, as "date score", or "" if there is none yet.
    """
    values, days = sound(show), [s["days"] for s in show["singers"]]
    status, _ = gateway.pinecone("/vectors/upsert", {"vectors": [{
        "id": show["night"], "values": values,
        "metadata": {"singing": len(days), "longest_days": max(days, default=0)}}]})
    if status >= 300:
        raise RuntimeError(f"Pinecone refused tonight: {status}")
    status, found = gateway.pinecone("/query", {"vector": values, "topK": 2, "includeValues": False,
                                                "includeMetadata": False})
    if status >= 300:
        raise RuntimeError(f"Pinecone refused to look: {status}")
    for match in found.get("matches") or []:
        night, score = match.get("id"), match.get("score")
        # Only a date and a number may reach the log, whatever Pinecone answers
        if (isinstance(night, str) and re.fullmatch(r"\d{4}-\d\d-\d\d", night) and night != show["night"]
                and isinstance(score, (int, float)) and not isinstance(score, bool) and math.isfinite(score)):
            return f"{night} {score:.3f}"
    return ""


def keep(db, data, show, at, *, stage=False):
    """After a good night. A record keeper that fails is logged by the kind of error, and the show goes on."""
    folder = "0"
    if stage:
        # A disconnected connector or a failed refresh must leave no old links on the stage.
        (data / "box-public.json").unlink(missing_ok=True)
        folder = public_folder(data)
        if not folder:
            return
    else:  # A failed or incomplete lookup cannot confirm yesterday’s match.
        (data / "box.json").unlink(missing_ok=True)
    for provider, name, done, work in (
            ("box", "Box", "filed", lambda: file_in_box(db, data, show, folder) or ""),
            ("box", "Box", "looked", lambda: look_in_box(db, data, show, folder)),
            ("workos", "WorkOS", "told", lambda: f"{tell_workos(db, data)} events"),
            ("pinecone", "Pinecone", "remembered", lambda: remember_in_pinecone(show))):
        if (stage and provider != "box") or not gateway.has(provider):
            continue
        try:
            detail = work()
            with db:
                store.log(db, at, f"{name} {done}", detail=detail)
        except Exception as error:
            with db:
                store.log(db, at, f"{name} failed", detail=type(error).__name__)
