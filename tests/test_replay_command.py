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


def listing(*connections):
    return subprocess.CompletedProcess([], 0, json.dumps(dict(connections=connections, available=[])))


GOOGLE = dict(provider="google_workspace", gateway_base_url="http://gate/google")


class Command(unittest.TestCase):
    def test_never_executes_on_a_public_sprite(self):
        with patch("subprocess.run", return_value=info("public")) as fly, self.assertRaises(SystemExit):
            run("example")
        self.assertEqual(fly.call_count, 1)

    def test_only_code_in_only_counts_out(self):
        counts = dict(threads=4, stayed_before=1, left_after=1, stayed_closed=1)
        response = subprocess.CompletedProcess([], 0, json.dumps(dict(counts, unexpected="private")))
        with patch("subprocess.run", side_effect=[info("sprite"), listing(GOOGLE), listing(), response]) as fly, redirect_stdout(io.StringIO()) as out:
            run("example")
        self.assertEqual(json.loads(out.getvalue()), counts)
        command = fly.call_args
        self.assertIn("--no-port-forward", command.args[0])
        self.assertIn("carol-home", command.args[0])
        with tarfile.open(fileobj=io.BytesIO(command.kwargs["input"])) as tar:
            self.assertEqual(set(tar.getnames()), {f"app/{f}.py" for f in ("__init__", "gateway", "replay", "store", "waiting")})

    def test_remote_errors_never_echo_details(self):
        error = subprocess.CalledProcessError(1, "fly", stderr=b"private")
        with patch("subprocess.run", side_effect=[info("sprite"), listing(GOOGLE), listing(), error]), self.assertRaises(SystemExit) as stopped:
            run("example")
        self.assertNotIn("private", str(stopped.exception))

    def test_stops_before_upload_when_access_is_unclear(self):
        broken = subprocess.CompletedProcess([], 0, '{"connections":[]}')
        other = dict(provider="custom_api", upstream_host="other.example", gateway_base_url="http://gate/other")
        for home, stage in [(listing(), listing()), (listing(other), listing()), (listing(GOOGLE), listing(GOOGLE)),
                            (listing(GOOGLE), listing(other)), (listing(GOOGLE), broken), (listing(GOOGLE, GOOGLE), listing())]:
            with patch("subprocess.run", side_effect=[info("sprite"), home, stage]) as fly, self.assertRaises(SystemExit):
                run("example")
            self.assertFalse(any("exec" in c.args[0] for c in fly.call_args_list))

    def test_check_only_reads_both_lists_without_running_the_replay(self):
        with patch.dict("os.environ", CAROL_STAGE="carol-stage"), patch("subprocess.run", side_effect=[
                info("sprite"), listing(GOOGLE), listing(dict(provider="deepgram"))]) as fly, redirect_stdout(io.StringIO()) as out:
            run("example", check_only=True)
        self.assertIn("carol-stage", fly.call_args.args[0])
        self.assertEqual(fly.call_count, 3)
        self.assertNotIn("http://", out.getvalue())

    def test_old_stage_still_has_access(self):
        with patch("subprocess.run", side_effect=[
                info("sprite"), listing(GOOGLE), listing(), listing(GOOGLE)]) as fly, self.assertRaises(SystemExit):
            run("example", also_stage=["carol-stage"])
        self.assertIn("carol-stage", fly.call_args.args[0])
        self.assertNotIn("exec", fly.call_args.args[0])

    def test_inconsistent_counts_are_never_reported(self):
        response = subprocess.CompletedProcess([], 0, '{"threads":1,"stayed_before":0,"left_after":1,"stayed_closed":1}')
        with patch("subprocess.run", side_effect=[
                info("sprite"), listing(GOOGLE), listing(), response]), redirect_stdout(io.StringIO()) as out, self.assertRaises(SystemExit):
            run("example")
        self.assertEqual(out.getvalue(), "")
