import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from subtitle_shift_cli.__main__ import parse


class ParserRegressionTests(unittest.TestCase):
    def test_tabs_and_multiple_spaces_at_timing_arrow(self):
        cues = parse("1\n 00:00:01,000\t -->  \t00:00:02,000 \nalpha\n")
        self.assertEqual(len(cues), 1)
        self.assertEqual(cues[0]["start"], 1.0)
        self.assertEqual(cues[0]["end"], 2.0)
        self.assertEqual(cues[0]["text"], "alpha")

    def test_cli_refuses_malformed_block_without_overwriting_destination(self):
        malformed = ("1\n00:00:01,000 -> 00:00:02,000\nalpha\n\n"
                     "2\n00:00:04,000 --> 00:00:05,000\nbeta\n")
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "in.srt"
            output = Path(directory) / "out.srt"
            source.write_text(malformed)
            output.write_text("previous output")
            result = subprocess.run([sys.executable, "-m", "subtitle_shift_cli",
                                     str(source), "-o", str(output)],
                                    capture_output=True, text=True, timeout=10)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("malformed", result.stderr.lower())
            self.assertEqual(output.read_text(), "previous output")
