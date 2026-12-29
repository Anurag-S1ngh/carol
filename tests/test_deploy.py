"""bin/deploy against a pretend fly, in a throwaway copy of the repo."""
import io
import os
import pathlib
import subprocess
import tarfile
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
# As Fly.io documents it: "create" with a name that exists changes that automation,
# leaving out the zone keeps it, and a different zone is refused.
FLY = """#!/bin/sh
echo "$*" >> "$FLY_LOG"
case "$*" in
  *"automations list"*)
    [ -n "$LIST_BROKEN" ] && exit 1
    if [ -e "$AUTOMATION" ]; then
      printf '{"sprite": "x", "automations": [{"name": "rehearsal", "when": {"timezone": "%s"}}]}' "$(cat "$AUTOMATION")"
    else echo '{"sprite": "x", "automations": []}'; fi ;;
  *"automations create"*)
    zone=$(echo "$*" | sed -n 's/.*--timezone \\([^ ]*\\).*/\\1/p')
    if [ -e "$AUTOMATION" ] && [ -n "$zone" ] && [ "$zone" != "$(cat "$AUTOMATION")" ]; then
      echo "timezone cannot be changed" >&2; exit 1
    fi
    [ -n "$zone" ] && echo "$zone" > "$AUTOMATION" ;;
  *connectors*) [ "$MATCH" = broken ] && exit 1; echo "{\\"match\\": \\"$MATCH\\", \\"connector\\": {\\"provider\\": \\"${FOUND:-google_workspace}\\"}}" ;;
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
                    "FLY_LOG": str(self.log), "CAROL_TZ": "Asia/Kolkata",
                    "AUTOMATION": str(base / "automation")}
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

    def test_a_second_deploy_changes_the_schedule_and_adds_none(self):
        self.assertEqual(self.deploy("stage")[0], 0)
        self.log.unlink()
        code, log = self.deploy("stage")
        self.assertEqual(code, 0)
        self.assertEqual(log.count("automations create carol-stage rehearsal"), 1)
        self.assertIn("--cron 30 4 * * *", log)
        self.assertNotIn("delete", log)

    def test_a_second_deploy_from_anywhere_keeps_the_zone(self):
        self.assertEqual(self.deploy("stage")[0], 0)
        self.log.unlink()
        del self.env["CAROL_TZ"]
        code, log = self.deploy("stage")
        self.assertEqual(code, 0)
        self.assertIn("--timezone Asia/Kolkata", log)

    def test_a_new_zone_stops_before_anything_is_sent(self):
        self.assertEqual(self.deploy("stage")[0], 0)
        self.log.unlink()
        self.env["CAROL_TZ"] = "Europe/Paris"
        code, log = self.deploy("stage")
        self.assertNotEqual(code, 0)
        self.assertNotIn("push", log)
        self.assertNotIn("automations delete", log)  # the owner's step: it also deletes the run history

    def test_no_zone_at_all_stops_it(self):
        self.env["CAROL_TZ"] = ""
        (self.log.parent / "tools/readlink").write_text("#!/bin/sh\nexit 1\n")
        (self.log.parent / "tools/readlink").chmod(0o755)
        code, log = self.deploy("stage")
        self.assertNotEqual(code, 0)
        self.assertNotIn("push", log)

    def test_no_answer_about_the_schedule_stops_it(self):
        self.env["LIST_BROKEN"] = "1"
        code, log = self.deploy("stage")
        self.assertIn("automations list", log)
        self.assertNotEqual(code, 0)
        self.assertNotIn("push", log)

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

    def test_gemini_is_not_mail(self):
        """Seen on Dec 29: asked for google_workspace, Fly.io answers with Google Gemini."""
        self.env["FOUND"] = "gemini"
        self.assertNotEqual(self.deploy("home", match="connected")[0], 0)
        self.assertEqual(self.deploy("stage", match="connected")[0], 0)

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


@unittest.skipUnless((ROOT / ".git").exists(), "needs the repo, not an uploaded copy")
class Bundle(unittest.TestCase):
    """A Sprite refuses a file upload that is too big. 34 MB was refused on Dec 29 with HTTP 413."""

    def test_both_scripts_leave_out_what_a_sprite_never_uses(self):
        for script in ("bin/step0", "bin/deploy"):
            line = next(l for l in (ROOT / script).read_text().splitlines() if "git archive" in l)
            sent = subprocess.run(["sh", "-c", line.replace('-o "$bundle/carol.tar"', "")],
                                  cwd=ROOT, capture_output=True, check=True).stdout
            with tarfile.open(fileobj=io.BytesIO(sent)) as bundle:
                names = bundle.getnames()
            self.assertLess(len(sent), 5_000_000, script)
            self.assertIn("app/main.py", names)
            self.assertTrue(any(n.startswith("cast/songs/") for n in names))
            self.assertFalse([n for n in names if n.startswith(("film/", "docs/media/", ".claude/"))])


if __name__ == "__main__":
    unittest.main()
