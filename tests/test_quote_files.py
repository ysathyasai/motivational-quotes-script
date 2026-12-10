import codecs
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import Motivational_Quotes as app


class LocalQuoteFilesTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.user = root / "user.txt"
        self.bundle = root / "bundled.txt"
        self.bundle.write_text("Bundled example.\n", encoding="utf-8")
        settings = patch.multiple(app, QUOTES_FILE=str(self.user), BUNDLED_QUOTES=str(self.bundle))
        settings.start()
        self.addCleanup(settings.stop)

    def test_user_quotes_precede_bundled_and_ignore_utf8_bom(self):
        original = codecs.BOM_UTF8 + "  తెలుగు ఉదాహరణ.\r\n\r\nSecond.\n".encode("utf-8")
        self.user.write_bytes(original)
        self.assertEqual(app.load_quotes(), ["తెలుగు ఉదాహరణ.", "Second."])
        self.assertEqual(self.user.read_bytes(), original)

    def test_unavailable_or_blank_user_file_uses_bundled_quotes(self):
        self.assertEqual(app.load_quotes(), ["Bundled example."])
        for original in (b" \n\t\n", b"\xff\n", codecs.BOM_UTF8):
            with self.subTest(original=original):
                self.user.write_bytes(original)
                self.assertEqual(app.load_quotes(), ["Bundled example."])
                self.assertEqual(self.user.read_bytes(), original)
        self.user.unlink()
        self.user.mkdir()
        self.assertEqual(app.load_quotes(), ["Bundled example."])
        self.assertTrue(self.user.is_dir())

    def test_missing_both_files_uses_existing_built_in_quotes(self):
        self.bundle.unlink()
        self.assertEqual(app.load_quotes(), app.DEFAULT_QUOTES)
        self.assertFalse(self.user.exists())
        self.assertFalse(self.bundle.exists())
