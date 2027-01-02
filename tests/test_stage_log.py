"""Only invented data here. The public evidence check never needs a network."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "bin/check_stage_log.py"


def run(number, start, ok=1, running=False):
    return dict(id=number, started_at=start, seconds=1.5 if ok else None, ok=ok, running=running,
                calls=dict(deepgram=number, gmail=0, model=0), error="private detail")


class StageLog(unittest.TestCase):
    def check(self, rows, mode="stage", valid=True):
        data = dict(mode=mode, nights=rows, people=["private detail"])
        result = subprocess.run([sys.executable, CHECK], input=json.dumps(data), text=True, capture_output=True)
        self.assertNotIn("private detail", result.stdout + result.stderr)
        if valid:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(result.stdout)

    def test_dates_cross_midnight_and_runs_in_the_same_minute_count_once(self):
        rows = [run(3, "2027-01-01T23:00:02Z"), run(2, "2026-12-31T23:00:59Z"),
                run(1, "2026-12-31T23:00:01Z"), run(4, "2027-01-01T23:01:00Z")]
        report = self.check(rows)
        self.assertEqual(report["successful_starts_at_0430_ist"], ["2027-01-01", "2027-01-02"])
        self.assertEqual(report["longest_consecutive_days"], 2)
        self.assertEqual(report["calls"], dict(deepgram=10, gmail=0, model=0))
        self.assertEqual(report, self.check(rows[::-1]))

    def test_unsuccessful_runs_break_the_streak_but_keep_their_calls(self):
        report = self.check([run(1, "2026-12-30T23:00:01Z"), run(2, "2026-12-31T23:00:01Z", 0),
                             run(3, "2027-01-01T23:00:01Z"), run(4, "2027-01-02T23:00:01Z", 0, True)])
        self.assertEqual(report["longest_consecutive_days"], 1)
        self.assertEqual(report["outcomes"], dict(finished=2, failed=1, running=1))
        self.assertEqual(report["calls"]["deepgram"], 10)

    def test_rejects_private_ambiguous_and_malformed_input(self):
        row = run(1, "2027-01-01T23:00:02Z")
        self.check([row], mode="home", valid=False)
        self.check([row, row], valid=False)
        for bad in [dict(seconds=-1), dict(ok=1, running=True), dict(started_at="private detail"),
                    dict(calls={"gmail": 0}), dict(calls={**row["calls"], "deepgram": -1})]:
            self.check([{**row, **bad}], valid=False)

    def test_missing_counters_are_reported_separately(self):
        row = run(1, "2027-01-01T23:00:02Z", 0, True)
        row["calls"] = {}
        self.assertEqual(self.check([row])["runs_without_counters"], 1)

    def test_public_snapshot_recomputes_from_its_rows(self):
        saved = json.loads((ROOT / "docs/stage-log.json").read_text())
        self.assertEqual(self.check(saved["nights"]), saved)
