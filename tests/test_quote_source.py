import contextlib
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import Motivational_Quotes as app


class QuoteSourceTests(unittest.TestCase):
    def test_quote_source_reports_effective_local_path_without_printing_quotes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "Home fixture"
            data = home / "The_Computer" / "Terminal"
            data.mkdir(parents=True)
            checkout = root / "Checkout fixture"
            checkout.mkdir()
            script = checkout / "Motivational_Quotes.py"
            shutil.copyfile(app.__file__, script)
            bundle = checkout / "Quotes.txt"
            bundle.write_text("Bundled fixture.\n", encoding="utf-8")
            user = data / "Quotes.txt"
            user.write_text("  \n", encoding="utf-8")
            env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home), "PYTHONIOENCODING": "utf-8"}
            for selected in (bundle, user):
                with self.subTest(selected=selected):
                    if selected == user:
                        user.write_text("User fixture.\n", encoding="utf-8")
                    result = subprocess.run([sys.executable, str(script), "quote_source"], cwd=root, env=env,
                                            capture_output=True, text=True, encoding="utf-8", timeout=10)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout, f"Local source: {selected}\n")
                    self.assertEqual(result.stderr, "")
                    self.assertEqual(list(data.iterdir()), [user])

    def test_quote_source_reports_built_ins_without_network_or_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = io.StringIO()
            never = AssertionError("Local source display must not use network or cache")
            with (contextlib.redirect_stdout(out),
                  patch.multiple(app, QUOTES_FILE=str(root / "user.txt"), BUNDLED_QUOTES=str(root / "bundle.txt")),
                  patch.object(app, "fetch_quote_from_web", side_effect=never),
                  patch.object(app, "load_cache", side_effect=never),
                  patch.object(app, "save_cache", side_effect=never)):
                self.assertEqual(app.main(["quote_source"]), 0)
            self.assertEqual(out.getvalue(), "Local source: built-in quotes\n")
            self.assertEqual(list(root.iterdir()), [])
