import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import Motivational_Quotes as app


class OfflineQuoteTests(unittest.TestCase):
    def test_offline_quote_reads_user_data_without_network_or_cache(self):
        never = AssertionError("Offline mode must not use this operation")
        with (patch.object(app, "load_quotes", return_value=["Local example."]),
              patch.object(app, "fetch_quote_from_web", side_effect=never),
              patch.object(app, "save_cache", side_effect=never),
              patch.object(app, "load_cache", side_effect=never)):
            self.assertEqual(app.get_quote(offline=True), "Local example.")

    def test_offline_cli_displays_bundled_quote_without_creating_data(self):
        source = Path(app.__file__)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "Synthetic Home"
            home.mkdir()
            script = root / source.name
            shutil.copyfile(source, script)
            (root / "Quotes.txt").write_text("Bundled fixture.\n", encoding="utf-8")
            env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home), "PYTHONIOENCODING": "utf-8"}
            for args in (["--offline"], ["display_quote", "--offline"]):
                with self.subTest(args=args):
                    result = subprocess.run([sys.executable, str(script), *args], cwd=root, env=env,
                                            capture_output=True, text=True, encoding="utf-8", timeout=10)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn("Bundled fixture.", result.stdout)
            self.assertEqual(list(home.iterdir()), [])

    def test_help_lists_offline_mode(self):
        result = subprocess.run([sys.executable, app.__file__, "--help"], capture_output=True, text=True,
                                encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--offline", result.stdout)
