import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import Motivational_Quotes as app


class CacheReadTests(unittest.TestCase):
    NOW = 200_000

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cache = self.root / "quotes_cache.json"
        self.bundled = self.root / "bundled.txt"
        self.bundled.write_text("Offline fixture.\n", encoding="utf-8")
        settings = patch.multiple(app, CACHE_FILE=str(self.cache), TERMINAL_FOLDER=str(self.root),
                                  QUOTES_FILE=str(self.root / "Quotes.txt"), BUNDLED_QUOTES=str(self.bundled))
        settings.start()
        self.addCleanup(settings.stop)
        clock = patch.object(app.time, "time", return_value=self.NOW)
        clock.start()
        self.addCleanup(clock.stop)

    def write_cache(self, data):
        self.cache.write_text(json.dumps(data), encoding="utf-8")

    def test_broken_cache_falls_back_to_bundled_quote(self):
        self.cache.write_text('{"timestamp":', encoding="utf-8")
        with patch.object(app, "fetch_quote_from_web", return_value=None):
            self.assertEqual(app.get_quote(), "Offline fixture.")
        self.assertEqual(app.load_cache(), ["Offline fixture."])

    def test_missing_and_non_utf8_cache_are_misses(self):
        self.assertIsNone(app.load_cache())
        self.cache.write_bytes(b"\xff")
        self.assertIsNone(app.load_cache())

    def test_only_fresh_legacy_timestamps_are_accepted(self):
        for age, expected in [(0, ["Cached."]), (86399, ["Cached."]), (86400, None), (86401, None), (-1, None)]:
            with self.subTest(age=age):
                self.write_cache({"timestamp": self.NOW - age, "quotes": ["Cached."]})
                self.assertEqual(app.load_cache(), expected)

    def test_wrong_shape_is_a_cache_miss(self):
        cases = [[], {}, {"timestamp": True, "quotes": ["Cached."]},
                 {"timestamp": self.NOW, "quotes": "Not a list"},
                 {"timestamp": self.NOW, "quotes": []},
                 {"timestamp": self.NOW, "quotes": ["Valid.", None]},
                 {"timestamp": self.NOW, "quotes": ["  "]}]
        for data in cases:
            with self.subTest(data=data):
                self.write_cache(data)
                self.assertIsNone(app.load_cache())

    def test_adding_a_quote_refreshes_a_fresh_local_cache(self):
        self.write_cache({"timestamp": self.NOW - 10, "quotes": ["Older cache."]})
        app.add_quote("A freshly added quote.")
        self.assertEqual(app.load_cache(), ["Offline fixture.", "A freshly added quote."])
        with (patch.object(app, "fetch_quote_from_web", side_effect=AssertionError("No HTTP expected")),
              patch.object(app.random, "choice", side_effect=lambda quotes: quotes[-1])):
            self.assertEqual(app.get_quote(), "A freshly added quote.")

    def test_adding_does_not_create_an_optional_cache(self):
        app.add_quote("A freshly added quote.")
        self.assertEqual(app.load_quotes(), ["Offline fixture.", "A freshly added quote."])
        self.assertFalse(self.cache.exists())

    def test_a_cache_replace_error_does_not_undo_an_added_quote(self):
        self.write_cache({"timestamp": self.NOW - 10, "quotes": ["Older cache."]})
        before = self.cache.read_bytes()
        with patch.object(app.os, "replace", side_effect=PermissionError("fixture")) as replace:
            self.assertEqual(app.main(["add_quote", "A freshly added quote."]), 0)
        replace.assert_called_once()
        self.assertEqual(app.load_quotes(), ["Offline fixture.", "A freshly added quote."])
        self.assertEqual(self.cache.read_bytes(), before)
