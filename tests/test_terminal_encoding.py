import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import Motivational_Quotes as app


class TerminalEncodingTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / "Home fixture"
        self.home.mkdir()
        self.script = self.root / "Motivational_Quotes.py"
        shutil.copyfile(app.__file__, self.script)
        (self.root / "Quotes.txt").write_text("సాయి 💡\n", encoding="utf-8")

    def run_cli(self, encoding, *args):
        env = {**os.environ, "HOME": str(self.home), "USERPROFILE": str(self.home),
               "PYTHONIOENCODING": encoding + ":strict"}
        return subprocess.run([sys.executable, str(self.script), "--offline", *args], cwd=self.root,
                              env=env, text=True, encoding=encoding, capture_output=True, timeout=10)

    def test_ascii_stdout_prints_escaped_quote_and_banner_without_crashing(self):
        for args in ((), ("--plain",)):
            with self.subTest(args=args):
                result = self.run_cli("ascii", *args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, "")
                expected = "సాయి 💡".encode("ascii", errors="backslashreplace").decode("ascii")
                self.assertIn(expected, result.stdout)
                if args:
                    self.assertEqual(result.stdout, expected + "\n")
                else:
                    self.assertIn("Work Motivation", result.stdout)

    def test_utf8_stdout_preserves_telugu_and_emoji(self):
        result = self.run_cli("utf-8", "--plain")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "సాయి 💡\n")
