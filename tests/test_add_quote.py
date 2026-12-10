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

    def test_add_keeps_an_unterminated_existing_quote_on_its_own_line(self):
        self.user_quotes.parent.mkdir(parents=True)
        old = "Existing Telugu: సాయి.".encode("utf-8")
        self.user_quotes.write_bytes(old)
        result = self.run_add("Next.")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.user_quotes.read_bytes(), old + b"\nNext.\n")
        self.assertEqual(self.user_quotes.read_text(encoding="utf-8").splitlines(), ["Existing Telugu: సాయి.", "Next."])

    def test_add_preserves_existing_crlf_and_lf_bytes(self):
        self.user_quotes.parent.mkdir(parents=True)
        for newline in (b"\n", b"\r\n", b"\r"):
            with self.subTest(newline=newline):
                old = b"Existing." + newline
                self.user_quotes.write_bytes(old)
                result = self.run_add("Next.")
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.user_quotes.read_bytes(), old + b"Next." + newline)

    def test_add_does_not_insert_blank_line_into_empty_file(self):
        self.user_quotes.parent.mkdir(parents=True)
        self.user_quotes.write_bytes(b"")
        result = self.run_add("Next.")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.user_quotes.read_bytes(), b"Next.\n")

    def test_add_reports_blocked_data_directory_without_traceback(self):
        blocker = self.home / "The_Computer"
        blocker.write_bytes(b"Existing fixture.")
        result = self.run_add("A valid quote.")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Could not save quote", result.stderr)
        self.assertIn(str(self.user_quotes), result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertNotIn("successfully", result.stdout)
        self.assertEqual(blocker.read_bytes(), b"Existing fixture.")

    def test_add_reports_directory_at_quote_file_path_without_overwriting_it(self):
        self.user_quotes.mkdir(parents=True)
        result = self.run_add("A valid quote.")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Check that the directory exists and is writable", result.stderr)
        self.assertIn(str(self.user_quotes), result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(list(self.user_quotes.iterdir()), [])
