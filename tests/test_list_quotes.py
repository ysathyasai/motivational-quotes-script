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


class ListQuotesTests(unittest.TestCase):
    def test_list_quotes_cli_reads_user_list_in_order_without_changing_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "Home fixture"
            user_dir = home / "The_Computer" / "Terminal"
            user_dir.mkdir(parents=True)
            user_file = user_dir / "Quotes.txt"
            data = "First.\r\n\r\nతెలుగు.\n"
            user_file.write_bytes(data.encode("utf-8"))
            script = root / "Motivational_Quotes.py"
            shutil.copyfile(app.__file__, script)
            (root / "Quotes.txt").write_text("Bundled sample.\n", encoding="utf-8")
            env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home), "PYTHONIOENCODING": "utf-8"}
            result = subprocess.run([sys.executable, str(script), "list_quotes"], cwd=root,
                                    env=env, capture_output=True, text=True, encoding="utf-8", timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, "First.\nతెలుగు.\n")
            self.assertEqual(result.stderr, "")
            self.assertEqual(user_file.read_bytes(), data.encode("utf-8"))
            self.assertEqual(list(user_dir.iterdir()), [user_file])

    def test_list_quotes_command_does_not_use_network_or_cache(self):
        out = io.StringIO()
        never = AssertionError("List command must only read local quotes")
        with (contextlib.redirect_stdout(out),
              patch.object(app, "load_quotes", return_value=["One.", "Two."]),
              patch.object(app, "fetch_quote_from_web", side_effect=never),
              patch.object(app, "load_cache", side_effect=never),
              patch.object(app, "save_cache", side_effect=never)):
            self.assertEqual(app.main(["list_quotes"]), 0)
        self.assertEqual(out.getvalue(), "One.\nTwo.\n")
