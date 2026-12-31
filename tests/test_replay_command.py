"""Exercise the laptop command with no Fly account or network."""
import io
import json
import pathlib
import runpy
import subprocess
import tarfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

run = runpy.run_path(str(pathlib.Path(__file__).resolve().parents[1] / "bin/replay_mail.py"))["run"]


def info(auth):
    return subprocess.CompletedProcess([], 0, json.dumps(dict(name="carol-home", url_settings=dict(auth=auth))))


class Command(unittest.TestCase):
    def test_never_executes_on_a_public_sprite(self):
        with patch("subprocess.run", return_value=info("public")) as fly, self.assertRaises(SystemExit):
            run("example")
        self.assertEqual(fly.call_count, 1)

    def test_only_code_in_only_counts_out(self):
        counts = dict(threads=4, stayed_before=1, left_after=1, stayed_closed=1)
        response = subprocess.CompletedProcess([], 0, json.dumps(dict(counts, unexpected="private")))
        with patch("subprocess.run", side_effect=[info("sprite"), response]) as fly, redirect_stdout(io.StringIO()) as out:
            run("example")
        self.assertEqual(json.loads(out.getvalue()), counts)
        command = fly.call_args
        self.assertIn("--no-port-forward", command.args[0])
        self.assertIn("carol-home", command.args[0])
        with tarfile.open(fileobj=io.BytesIO(command.kwargs["input"])) as tar:
            self.assertEqual(set(tar.getnames()), {f"app/{f}.py" for f in ("__init__", "gateway", "replay", "store", "waiting")})

    def test_remote_errors_never_echo_details(self):
        error = subprocess.CalledProcessError(1, "fly", stderr=b"private")
        with patch("subprocess.run", side_effect=[info("sprite"), error]), self.assertRaises(SystemExit) as stopped:
            run("example")
        self.assertNotIn("private", str(stopped.exception))
