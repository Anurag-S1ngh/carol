"""bin/deploy against a pretend fly, in a throwaway copy of the repo."""
import os
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
FLY = """#!/bin/sh
echo "$*" >> "$FLY_LOG"
case "$*" in
  *connectors*) [ "$MATCH" = broken ] && exit 1; echo "{\\"match\\": \\"$MATCH\\"}" ;;
  *mail_tools*) echo "$MAIL" ;;
esac
"""


class Deploy(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        base = pathlib.Path(folder.name)
        self.repo, self.log = base / "repo", base / "log"
        for part in ("bin", "docs"):
            (self.repo / part).mkdir(parents=True)
        (self.repo / "bin/deploy").write_text((ROOT / "bin/deploy").read_text())
        (base / "tools").mkdir()
        (base / "tools/fly").write_text(FLY)
        (base / "tools/fly").chmod(0o755)
        self.env = {**os.environ, "PATH": f"{base / 'tools'}:{os.environ['PATH']}",
                    "FLY_LOG": str(self.log), "CAROL_TZ": "Asia/Kolkata"}
        for args in (["init", "-q"], ["add", "."],
                     ["-c", "user.name=t", "-c", "user.email=t@t.example", "commit", "-qm", "x"]):
            subprocess.run(["git", *args], cwd=self.repo, check=True)

    def deploy(self, *args, match="none", mail="refused: RuntimeError", typed=""):
        done = subprocess.run(["sh", "bin/deploy", *args], cwd=self.repo, input=typed, text=True,
                              capture_output=True, env={**self.env, "MATCH": match, "MAIL": mail})
        return done.returncode, self.log.read_text() if self.log.exists() else ""

    def test_stage_is_served_and_scheduled_but_stays_private(self):
        code, log = self.deploy("stage")
        self.assertEqual(code, 0)
        self.assertIn("services register carol-stage http --port 8080", log)
        self.assertIn("CAROL_MODE=stage", log)
        self.assertIn("--cron 30 4 * * * --timezone Asia/Kolkata", log)
        self.assertNotIn("public", log)
        self.assertNotIn("carol-home", log)

    def test_stage_never_goes_up_with_mail_or_without_a_clear_answer(self):
        for match in ("connected", "broken", ""):
            for step in ("stage", "open", "refusal"):
                self.log.unlink(missing_ok=True)
                code, log = self.deploy(step, match=match, typed="open\n")
                self.assertNotEqual(code, 0, (step, match))
                self.assertNotIn("register", log)
                self.assertNotIn("public", log)

    def test_home_needs_mail(self):
        self.assertNotEqual(self.deploy("home", match="available")[0], 0)
        code, log = self.deploy("home", match="connected")
        self.assertEqual(code, 0)
        self.assertNotIn("carol-stage", log)

    def test_uncommitted_work_is_not_sent(self):
        (self.repo / "note").write_text("x")
        code, log = self.deploy("stage")
        self.assertNotEqual(code, 0)
        self.assertNotIn("push", log)

    def test_opening_needs_the_word(self):
        self.assertNotEqual(self.deploy("open", typed="yes\n")[0], 0)
        self.assertNotIn("public", self.log.read_text())
        self.assertEqual(self.deploy("open", typed="open\n")[0], 0)
        self.assertIn("--url-auth public", self.log.read_text())

    def test_refusal_is_saved_only_as_proof_if_refused(self):
        self.assertEqual(self.deploy("refusal")[0], 0)
        self.assertIn("refused:", (self.repo / "docs/stage-refusal.txt").read_text())
        self.assertNotEqual(self.deploy("refusal", mail="REACHED MAIL")[0], 0)
        self.assertNotEqual(self.deploy("refusal", mail="")[0], 0)


if __name__ == "__main__":
    unittest.main()
