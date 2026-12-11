import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import Motivational_Quotes as app


class InitialQuoteFileTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.user = self.root / "Quotes.txt"
        settings = patch.multiple(app, QUOTES_FILE=str(self.user), CACHE_FILE=str(self.root / "cache.json"),
                                  TERMINAL_FOLDER=str(self.root))
        settings.start()
        self.addCleanup(settings.stop)

    def test_first_add_preserves_file_created_after_initial_check(self):
        def file_appears():
            self.user.write_bytes(b"Already saved by the other process.\n")
            return ["Bundled sample."]
        with patch.object(app, "load_quotes", side_effect=file_appears), contextlib.redirect_stdout(io.StringIO()):
            app.add_quote("New quote.")
        self.assertEqual(self.user.read_bytes(), b"Already saved by the other process.\nNew quote.\n")

    def test_existing_quotes_are_not_reinitialized(self):
        self.user.write_bytes(b"Already saved.\n")
        with patch.object(app, "load_quotes", side_effect=AssertionError("No initialization needed")):
            app.initialize_quotes_file()
        self.assertEqual(self.user.read_bytes(), b"Already saved.\n")
