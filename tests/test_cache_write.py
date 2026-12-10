import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import Motivational_Quotes as app


class CacheWriteTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cache = self.root / "quotes_cache.json"
        self.cache.write_bytes(b'{"timestamp": 100, "quotes": ["Previous."]}')
        self.before = self.cache.read_bytes()
        settings = patch.multiple(app, CACHE_FILE=str(self.cache), TERMINAL_FOLDER=str(self.root))
        settings.start()
        self.addCleanup(settings.stop)

    def test_cache_write_replaces_with_valid_legacy_format(self):
        with patch.object(app.time, "time", return_value=110):
            self.assertTrue(app.save_cache(["New fixture."]))
            self.assertEqual(app.load_cache(), ["New fixture."])
        self.assertEqual(json.loads(self.cache.read_text(encoding="utf-8")),
                         {"timestamp": 110, "quotes": ["New fixture."]})
        self.assertEqual(list(self.root.iterdir()), [self.cache])

    def test_failed_serialization_preserves_the_previous_cache(self):
        def interrupted_write(data, file):
            file.write('{"timestamp":')
            raise OSError("synthetic write failure")
        with patch.object(app.json, "dump", side_effect=interrupted_write):
            self.assertFalse(app.save_cache(["New fixture."]))
        self.assertEqual(self.cache.read_bytes(), self.before)
        self.assertEqual(list(self.root.iterdir()), [self.cache])

    def test_failed_replacement_cleans_up_only_the_temp_file(self):
        with patch.object(app.os, "replace", side_effect=PermissionError("synthetic replace failure")) as replace:
            self.assertFalse(app.save_cache(["New fixture."]))
        source, dest = replace.call_args.args
        self.assertEqual(Path(source).parent, self.cache.parent)
        self.assertEqual(Path(dest), self.cache)
        self.assertEqual(self.cache.read_bytes(), self.before)
        self.assertEqual(list(self.root.iterdir()), [self.cache])

    def test_display_can_fall_back_when_cache_location_is_unwritable(self):
        blocked = self.root / "a regular file"
        blocked.write_text("fixture", encoding="utf-8")
        with (patch.object(app, "CACHE_FILE", str(blocked / "quotes_cache.json")),
              patch.object(app, "fetch_quote_from_web", return_value=None),
              patch.object(app, "load_quotes", return_value=["Offline fixture."])):
            self.assertEqual(app.get_quote(), "Offline fixture.")
        self.assertEqual(blocked.read_text(encoding="utf-8"), "fixture")
