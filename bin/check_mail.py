"""Step 0 mail check, inside carol-home. Leaves one empty-addressed draft in Gmail.

Prints tool names and counts only, never mail, so the output is safe to save.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from app import gateway  # noqa: E402

tools = gateway.mail_tools()
print("tools offered:", ", ".join(tools))
sending = {"send_message", "reply", "forward"} & set(tools)
missing = gateway.MAIL_TOOLS - set(tools)
if sending or missing:
    sys.exit(f"FAIL: can send with {sorted(sending)}, missing {sorted(missing)}")
found = gateway.mail("search_threads", query="in:inbox", pageSize=1, view="THREAD_VIEW_IDS_ONLY")
print("threads found:", len(found.get("threads", [])))
draft = gateway.mail("create_draft", subject="Carol test, safe to delete",
                     body="Carol can write a draft. It has no tool to send one.")
print("draft created:", bool(draft.get("id")), "| has a link:", bool(draft.get("viewUrl")))
print("PASS" if draft.get("id") else "FAIL: no draft")
