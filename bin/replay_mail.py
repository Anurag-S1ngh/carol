"""Run from a signed-in laptop. Send code to a temporary directory on private carol-home."""
import io
import json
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
import json
from app import gateway, replay
try:
    result = replay.sample(gateway.mail_tools(), gateway.mail)
except Exception:
    raise SystemExit(1) from None
print(json.dumps(result))
'
"""


def run(org):
    fly = ["fly", "sprites"]
    target = ["--org", org, "-s", "carol-home"]
    try:
        info = subprocess.run(fly + ["info", "--json"] + target, capture_output=True, check=True, timeout=45)
        if not replay.private(json.loads(info.stdout)):
            raise SystemExit("Stopped. The private carol-home URL and service settings were not confirmed.")
    except (OSError, ValueError, AttributeError, subprocess.SubprocessError):
        raise SystemExit("Cannot check carol-home. Check fly auth whoami, organization and Sprite access.") from None
    code = io.BytesIO()
    with tarfile.open(fileobj=code, mode="w") as archive:
        for name in ("__init__", "gateway", "replay", "store", "waiting"):
            filename = f"app/{name}.py"
            archive.add(ROOT / filename, arcname=filename)
    try:
        proc = subprocess.run(fly + ["exec"] + target + [
            "--stdin", "--no-port-forward", "--timeout", "4m", "--", "sh", "-c", REMOTE],
            input=code.getvalue(), capture_output=True, timeout=270, check=True)
        result = json.loads(proc.stdout)
        counts = {key: result[key] for key in ("threads", "stayed_before", "left_after", "stayed_closed")}
        if not all(type(n) is int and 0 <= n <= 20 for n in counts.values()):
            raise ValueError
    except (OSError, KeyError, TypeError, ValueError, subprocess.SubprocessError):
        raise SystemExit("Replay failed. Check the home venv, Gmail self-mode tools and read access.") from None
    print(json.dumps(counts))
    if not counts["left_after"]:
        raise SystemExit("Inconclusive. No qualifying reply in this sample.")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        sys.exit("Usage: python3 bin/replay_mail.py FLY_ORG")
    run(sys.argv[1])
