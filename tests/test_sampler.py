"""Check the downloadable sampler without needing a Sprite, a server or Gmail."""
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOWNLOAD = ROOT / "docs/media/Carol.html"


class Sampler(unittest.TestCase):
    def test_no_mail_connector_or_remote_assets(self):
        page = subprocess.check_output([sys.executable, ROOT / "bin/build_sampler.py"]).decode()
        self.assertIn("connect-src 'none'", page)
        self.assertIn('id="patches"', page)
        self.assertIn('id="sampler-save"', page)
        self.assertNotRegex(page, r"googleapis|google\.com|<script src=|url\(fonts|/api/|fetch\(")

    @unittest.skipUnless((ROOT / ".git").exists(), "Sprite archives omit docs/media")
    def test_download_is_current(self):
        built = subprocess.check_output([sys.executable, ROOT / "bin/build_sampler.py"])
        self.assertEqual(built == DOWNLOAD.read_bytes(), True, "Rebuild with python3 bin/build_sampler.py > docs/media/Carol.html")
