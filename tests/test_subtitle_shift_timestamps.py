import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class RenderedTimestampTests(unittest.TestCase):
    def test_cli_warns_when_rendered_interval_collapses(self):
        fixture = "1\n00:00:01,000 --> 00:00:01,001\nalpha\n"
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "in.srt"
            out = Path(directory) / "out.srt"
            source.write_text(fixture)
            for options, stamp in [(["--stretch", "0.1"], "00:00:00,100"),
                                   (["--shift", "-5"], "00:00:00,000")]:
                with self.subTest(options=options):
                    result = subprocess.run([sys.executable, "-m", "subtitle_shift_cli",
                                             str(source), *options, "-o", str(out)],
                                            capture_output=True, text=True, timeout=10)
                    self.assertEqual(result.returncode, 0)
                    self.assertIn(f"{stamp} --> {stamp}", out.read_text())
                    self.assertIn("non-positive duration", result.stdout)
