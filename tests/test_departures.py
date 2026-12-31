import contextlib
import io
import json
import pathlib
import runpy
import subprocess
import sys
import unittest
from unittest.mock import patch

from app import waiting
from tests.threads import ME

CHECK = pathlib.Path(__file__).resolve().parents[1] / "bin" / "check_departures.py"


class DepartureEvidence(unittest.TestCase):
    def test_repeatable_private_rule_report(self):
        report = subprocess.check_output([sys.executable, CHECK])
        self.assertEqual(report, subprocess.check_output([sys.executable, CHECK]))
        self.assertNotIn(b"@", report)
        result = json.loads(report)
        self.assertEqual(result["source"], "synthetic")
        self.assertEqual(result["cases"], 120)
        self.assertEqual(result["expected_stays"], 114)
        self.assertEqual(result["positive_controls"], 6)
        self.assertEqual(result["verified_departures"], 6)
        self.assertEqual(result["missed_departures"], 0)
        self.assertEqual(result["false_departures"], 0)
        self.assertEqual(result["failures"], [])

    def test_rule_regressions_fail_the_command_and_identify_cases(self):
        for verdict, metric in [(True, "false_departures"), (False, "missed_departures")]:
            with self.subTest(metric):
                output = io.StringIO()
                def broken(message, address):
                    return message["sender"] == ME and verdict

                with patch.object(waiting, "answers", broken):
                    with contextlib.redirect_stdout(output), self.assertRaises(SystemExit) as stop:
                        runpy.run_path(str(CHECK), run_name="__main__")
                self.assertEqual(stop.exception.code, 1)
                result = json.loads(output.getvalue())
                self.assertGreater(result[metric], 0)
                self.assertEqual(len(result["failures"]), result[metric])
                self.assertNotIn("@", output.getvalue())
