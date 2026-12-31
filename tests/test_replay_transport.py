"""Run the laptop command and its archived code against a loopback mailbox."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

from tests.test_replay import ASK, SENT


FLY = """#!/bin/sh
set -eu
case "$* " in
  "sprites info "*"-s carol-home "*)
    echo '{"name":"carol-home","url_settings":{"auth":"sprite"}}' ;;
  "sprites connectors list "*"-s carol-home "*) echo "$HOME_LIST" ;;
  "sprites connectors list "*"-s carol "*) echo "$STAGE_LIST" ;;
  "sprites exec "*"-s carol-home "*)
    while [ "$1" != "--" ]; do shift; done
    shift
    exec "$@" ;;
  *) exit 1 ;;
esac
"""


class Gmail(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        method = request["method"]
        tool = request["params"]["name"] if method == "tools/call" else method
        self.server.calls.append((self.path, tool))
        data = {
            "tools/list": {"tools": [{"name": "search_threads"}, {"name": "get_thread"}]},
            "search_threads": {"structuredContent": {"threads": [{"id": "private"}]}},
            "get_thread": {"structuredContent": {"messages": [ASK, SENT]}},
        }
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps({"result": data[tool]}).encode())


class ReplayTransport(unittest.TestCase):
    def replay(self, *args, stage_has_mail=False, changed_route=False, custom=False):
        mailbox = HTTPServer(("127.0.0.1", 0), Gmail)
        self.addCleanup(mailbox.server_close)
        mailbox.calls = []
        threading.Thread(target=mailbox.serve_forever, args=(0.02,), daemon=True).start()
        self.addCleanup(mailbox.shutdown)
        connector = dict(provider="google_workspace", gateway_base_url=f"http://127.0.0.1:{mailbox.server_port}")
        with tempfile.TemporaryDirectory() as root:
            home = Path(root)
            (home / "venv").symlink_to(sys.prefix)
            (home / "fly").write_text(FLY)
            actual = connector.copy()
            if changed_route:
                actual["gateway_base_url"] += "/changed"
            reply = json.dumps(dict(match="connected", connector=actual))
            script = f"echo '{reply}'"
            if custom:
                connector.update(provider="custom_api", upstream_host="gmailmcp.googleapis.com")
                manual = json.dumps(dict(match="connected", connector=connector))
                actual["gateway_base_url"] += "/new"
                switched = json.dumps(dict(match="connected", connector=actual))
                script = f"""if [ "$3" = gmailmcp.googleapis.com ]; then
    touch "$TMPDIR/selected"
    echo '{manual}'
elif [ -e "$TMPDIR/selected" ]; then
    echo '{switched}'
else
    echo '{{"match":"none"}}'
fi"""
            (home / "sprite-env").write_text("#!/bin/sh\n" + script + "\n")
            for name in ("fly", "sprite-env"):
                (home / name).chmod(0o700)
            env = dict(PATH=root + os.pathsep + os.defpath, HOME=root, TMPDIR=root,
                       HOME_LIST=json.dumps(dict(connections=[connector], available=[])),
                       STAGE_LIST=json.dumps(dict(connections=[connector] if stage_has_mail else [], available=[])))
            command = Path(__file__).resolve().parents[1] / "bin/replay_mail.py"
            result = subprocess.run([sys.executable, command, "example", *args], cwd=root, env=env,
                                    text=True, capture_output=True, timeout=20)
            if custom:
                (home / "selected").unlink()
            self.assertEqual(sorted(os.listdir(home)), ["fly", "sprite-env", "venv"])
        return result, mailbox.calls

    def test_only_counts_come_back(self):
        result, calls = self.replay()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        self.assertEqual(json.loads(result.stdout), dict(threads=1, stayed_before=1, left_after=1, stayed_closed=1))
        self.assertEqual(calls, [("/mcp/v1self", tool) for tool in ("tools/list", "search_threads", "get_thread")])

    def test_stage_access_stops_before_mail(self):
        result, calls = self.replay(stage_has_mail=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(calls, [])

    def test_check_only_never_reads_mail(self):
        result, calls = self.replay("--check-only")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(calls, [])

    def test_connector_changed_after_check(self):
        result, calls = self.replay(changed_route=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(calls, [])

    def test_new_google_connector_cannot_replace_the_verified_custom_route(self):
        result, calls = self.replay(custom=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(calls, [("/mcp/v1self", tool) for tool in ("tools/list", "search_threads", "get_thread")])
