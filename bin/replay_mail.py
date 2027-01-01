"""Run from a signed-in laptop. Send code to a temporary directory on private carol-home."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app import replay  # noqa: E402

REMOTE = """
set -eu
umask 077
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
tar -xf -
"$HOME/venv/bin/python" -B -c '
import hashlib
import json
from app import gateway, replay
try:
    route = gateway.mail_url()
    if hashlib.sha256(route.encode()).hexdigest() != "EXPECTED_ROUTE":
        raise RuntimeError("connector changed")
    gateway.mail_url = lambda: route  # Keep this short-lived process on the checked route.
    result = replay.sample(gateway.mail_tools(), gateway.mail)
except Exception:
    raise SystemExit(1) from None
print(json.dumps(result))
'
"""


def connections(org, sprite):
    cmd = ["fly", "sprites", "connectors", "list", "--json", "--org", org, "-s", sprite]
    try:
        raw = subprocess.run(cmd, capture_output=True, timeout=60, check=True)
        data = json.loads(raw.stdout)
        for key in ("connections", "available", "restricted"):
            entries = data.get(key, [] if key == "restricted" else None)
            if not isinstance(entries, list) or not all(isinstance(c, dict) for c in entries):
                raise ValueError
        if not all(isinstance(c.get("provider"), str) and c["provider"] for c in data["connections"]):
            raise ValueError
        return data["connections"]
    except (OSError, ValueError, AttributeError, subprocess.SubprocessError):
        raise SystemExit("Cannot verify connector access. Check the organization and both Sprite names.") from None


def preflight(org, also_stage):
    home = connections(org, "carol-home")
    routes = [c.get("gateway_base_url") for c in home if c["provider"] == "google_workspace" or
              (c["provider"] == "custom_api" and c.get("upstream_host") == "gmailmcp.googleapis.com")]
    if len(routes) != 1 or not isinstance(routes[0], str) or not routes[0].startswith(("http://", "https://")):
        raise SystemExit("Expected exactly one Gmail gateway on carol-home. Check the connector policy.")
    stages = [os.environ.get("CAROL_STAGE") or "carol", *also_stage]
    for stage in dict.fromkeys(stages):
        if not stage or stage.startswith("-") or stage == "carol-home":
            raise SystemExit("Invalid public stage name.")
        if any(c["provider"] not in {"deepgram", "openrouter", "box"} for c in connections(org, stage)):
            raise SystemExit("Unexpected connector on a public stage. Review its access before using Gmail.")
    route = routes[0].rstrip("/") + "/mcp/v1self"
    return hashlib.sha256(route.encode()).hexdigest()


def run(org, check_only=False, also_stage=()):
    fly = ["fly", "sprites"]
    target = ["--org", org, "-s", "carol-home"]
    try:
        info = subprocess.run(fly + ["info", "--json"] + target, capture_output=True, check=True, timeout=45)
        if not replay.private(json.loads(info.stdout)):
            raise SystemExit("Stopped. The private carol-home URL and service settings were not confirmed.")
    except (OSError, ValueError, AttributeError, subprocess.SubprocessError):
        raise SystemExit("Cannot check carol-home. Check fly auth whoami, organization and Sprite access.") from None
    expected = preflight(org, also_stage)
    if check_only:
        print("Private URL and connector lists checked. No Gmail request made.")
        return
    code = io.BytesIO()
    with tarfile.open(fileobj=code, mode="w") as archive:
        for name in ("__init__", "gateway", "replay", "store", "waiting"):
            filename = f"app/{name}.py"
            archive.add(ROOT / filename, arcname=filename)
    try:
        proc = subprocess.run(fly + ["exec"] + target + [
            "--stdin", "--no-port-forward", "--timeout", "4m", "--", "sh", "-c", REMOTE.replace("EXPECTED_ROUTE", expected)],
            input=code.getvalue(), capture_output=True, timeout=270, check=True)
        result = json.loads(proc.stdout)
        counts = {key: result[key] for key in ("threads", "stayed_before", "left_after", "stayed_closed")}
        if not all(type(n) is int and 0 <= n <= 20 for n in counts.values()):
            raise ValueError
        if not (counts["stayed_before"] == counts["left_after"] == counts["stayed_closed"] <= counts["threads"]):
            raise ValueError
    except (OSError, KeyError, TypeError, ValueError, subprocess.SubprocessError):
        raise SystemExit("Replay failed. Check the home venv, Gmail self-mode tools and read access.") from None
    print(json.dumps(counts))
    if not counts["left_after"]:
        raise SystemExit("Inconclusive. No qualifying reply in this sample.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("org", help="Fly organization slug")
    parser.add_argument("--check-only", action="store_true", help="Check access without requesting mail")
    parser.add_argument("--also-stage", action="append", default=[], help="Additional public Sprite to check")
    args = parser.parse_args()
    run(args.org, args.check_only, args.also_stage)
