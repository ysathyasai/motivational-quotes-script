import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class QuickstartTests(unittest.TestCase):
    def test_quickstart_commands_work_from_another_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp)
            checkout = fixture / "Checkout with spaces"
            checkout.mkdir()
            for filename in ("Motivational_Quotes.py", "Quotes.txt"):
                shutil.copyfile(ROOT / filename, checkout / filename)
            bundle = checkout / "Quotes.txt"
            bundle_bytes = bundle.read_bytes()
            expected = [line.strip() for line in bundle.read_text(encoding="utf-8-sig").splitlines()
                        if line.strip()]
            self.assertTrue(expected)
            other = fixture / "Working directory"
            other.mkdir()
            decoy = other / "Quotes.txt"
            decoy.write_text("Not the bundled list.\n", encoding="utf-8")
            home = fixture / "Disposable home"
            home.mkdir()
            env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home), "PYTHONIOENCODING": "utf-8"}
            script = checkout / "Motivational_Quotes.py"

            def run(*args):
                result = subprocess.run([sys.executable, str(script), *args], cwd=other, env=env,
                                        capture_output=True, text=True, encoding="utf-8", timeout=10)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stderr, "")
                return result.stdout

            self.assertIn("--offline", run("--help"))
            self.assertEqual(run("quote_source"), f"Local source: {bundle}\n")
            self.assertEqual(run("list_quotes").splitlines(), expected)
            quote = run("--offline", "--plain")
            self.assertEqual(len(quote.splitlines()), 1)
            self.assertIn(quote.strip(), expected)
            self.assertEqual(list(home.iterdir()), [])

            added = "One sample from the quickstart."
            self.assertIn("successfully", run("add_quote", added))
            user = home / "The_Computer" / "Terminal" / "Quotes.txt"
            self.assertEqual(run("quote_source"), f"Local source: {user}\n")
            self.assertEqual(run("list_quotes").splitlines(), expected + [added])
            self.assertEqual(bundle.read_bytes(), bundle_bytes)
            self.assertEqual(decoy.read_text(encoding="utf-8"), "Not the bundled list.\n")
            self.assertFalse(user.with_name("quotes_cache.json").exists())
