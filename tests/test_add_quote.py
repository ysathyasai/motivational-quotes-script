import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import Motivational_Quotes as app


class AddQuoteTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.home = self.root / "Home fixture"
        self.home.mkdir()
        self.script = self.root / "Motivational_Quotes.py"
        shutil.copyfile(app.__file__, self.script)
        (self.root / "Quotes.txt").write_text("Original.\n", encoding="utf-8")
        self.user_quotes = self.home / "The_Computer" / "Terminal" / "Quotes.txt"
        self.env = {**os.environ, "HOME": str(self.home), "USERPROFILE": str(self.home), "PYTHONIOENCODING": "utf-8"}

    def run_add(self, quote):
        return subprocess.run([sys.executable, str(self.script), "add_quote", quote], cwd=self.root,
                              env=self.env, capture_output=True, text=True, encoding="utf-8", timeout=10)

    def test_add_cli_preserves_quotes_backslashes_and_unicode(self):
        quote = '“సాయి” said "Hello" and used C:\\Notes.'
        result = self.run_add(quote)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.user_quotes.read_text(encoding="utf-8"), f"Original.\n{quote}\n")
        self.assertEqual((self.root / "Quotes.txt").read_text(encoding="utf-8"), "Original.\n")

    def test_add_cli_rejects_blank_or_multiline_without_writing(self):
        values = [("   ", "nonblank"), ("First\nSecond", "one line"),
                  ("First\r\nSecond", "one line"), ("First\u2028Second", "one line"),
                  ("Trailing\n", "one line")]
        for quote, message in values:
            with self.subTest(quote=quote):
                result = self.run_add(quote)
                self.assertEqual(result.returncode, 2, result.stdout)
                self.assertIn(message, result.stderr)
                self.assertEqual(list(self.home.iterdir()), [])
