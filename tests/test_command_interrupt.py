import contextlib
import io
import unittest
from unittest.mock import patch

import Motivational_Quotes as app


class CommandInterruptTests(unittest.TestCase):
    def test_ctrl_c_without_traceback_returns_130(self):
        stderr = io.StringIO()
        # Inject the same exception Python raises on Ctrl+C; do not signal another process.
        with (contextlib.redirect_stderr(stderr),
              patch.object(app, "display_quote", side_effect=KeyboardInterrupt)):
            self.assertEqual(app.cli(["--offline"]), 130)
        self.assertEqual(stderr.getvalue().strip(), "Canceled.")

    def test_cli_preserves_normal_status_codes(self):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            self.assertEqual(app.cli(["--help"]), 0)
            self.assertEqual(app.cli(["not-a-command"]), 2)
        self.assertIn("Show one quote", stdout.getvalue())
        self.assertIn("Unknown command", stderr.getvalue())
        self.assertNotIn("Canceled", stderr.getvalue())
