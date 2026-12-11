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


class PlainQuoteTests(unittest.TestCase):
    def test_plain_offline_cli_writes_only_one_quote_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "Home fixture"
            home.mkdir()
            script = root / "Motivational_Quotes.py"
            shutil.copyfile(app.__file__, script)
            (root / "Quotes.txt").write_text("సాయి: sample.\n", encoding="utf-8")
            env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home), "PYTHONIOENCODING": "utf-8"}
            for args in (["--offline", "--plain"], ["display_quote", "--plain", "--offline"]):
                with self.subTest(args=args):
                    result = subprocess.run([sys.executable, str(script), *args], cwd=root, env=env,
                                            text=True, encoding="utf-8", capture_output=True, timeout=10)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout, "సాయి: sample.\n")
                    self.assertEqual(result.stderr, "")
            self.assertEqual(list(home.iterdir()), [])

    def test_plain_mode_flattens_multiline_quote_text(self):
        out = io.StringIO()
        with (contextlib.redirect_stdout(out),
              patch.object(app, "get_quote", return_value="First line.\nSecond line.") as select,
              patch.object(app.time, "sleep") as sleep):
            self.assertEqual(app.main(["--plain"]), 0)
        self.assertEqual(out.getvalue(), "First line. Second line.\n")
        select.assert_called_once_with(offline=False)
        sleep.assert_not_called()

    def test_plain_mode_is_listed_in_help(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(app.main(["--help"]), 0)
        self.assertIn("--plain", out.getvalue())
