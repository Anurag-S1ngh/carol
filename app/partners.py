"""Two optional record keepers for the private choir: Box and WorkOS.

Each runs only if you connected it to carol-home. Neither is given a name, an address or a word of mail:
Box gets counts, and WorkOS gets who decided what about singer number so-and-so.
"""
import json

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


def file_in_box(db, data, show):
    """One folder a night in your Box: the date, how many sang, how many replies code has found."""
    notes = _notes(data)
    if "box_office" not in notes:
        status, made = gateway.box("POST", "/2.0/folders", {"name": OFFICE, "parent": {"id": "0"}})
        if status == 409:  # it is there from an earlier season
            made = made["context_info"]["conflicts"][0]
        elif status >= 300:
            raise RuntimeError(f"Box refused the office: {status}")
        notes["box_office"] = made["id"]
        _save(data, notes)
    answered = (waiting.tally(db) or {}).get("answered", 0)
    name = f"{show['night']} - {len(show['singers'])} singing - {answered} answered"
    status, _ = gateway.box("POST", "/2.0/folders", {"name": name, "parent": {"id": notes["box_office"]}})
    if status >= 300 and status != 409:  # 409: tonight is already filed
        raise RuntimeError(f"Box refused tonight's folder: {status}")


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


def keep(db, data, show, at):
    """After a good night at home. A record keeper that fails is logged by the kind of error, and the show goes on."""
    for provider, name, work in (("box", "Box", lambda: file_in_box(db, data, show) or ""),
                                 ("workos", "WorkOS", lambda: f"{tell_workos(db, data)} events")):
        if not gateway.has(provider):
            continue
        try:
            detail = work()
            with db:
                store.log(db, at, f"{name} {'filed' if provider == 'box' else 'told'}", detail=detail)
        except Exception as error:
            with db:
                store.log(db, at, f"{name} failed", detail=type(error).__name__)
