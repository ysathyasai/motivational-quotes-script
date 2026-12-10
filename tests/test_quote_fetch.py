import unittest
from unittest.mock import Mock, patch

import Motivational_Quotes as app


class QuoteFetchTests(unittest.TestCase):
    def test_fetch_passes_connect_and_read_timeouts(self):
        response = Mock(status_code=200)
        response.json.return_value = [{"q": "  Sample. ", "a": " Example "}]
        with patch.object(app.requests, "get", return_value=response) as get:
            self.assertEqual(app.fetch_quote_from_web(), "Sample. — Example")
        get.assert_called_once_with("https://zenquotes.io/api/random", timeout=(2, 3))

    def test_unusable_responses_are_treated_as_misses(self):
        for payload in ({}, [], [None], [{}], [{"q": "Quote", "a": " "}], [{"q": 5, "a": "Author"}]):
            with self.subTest(payload=payload):
                response = Mock(status_code=200)
                response.json.return_value = payload
                with patch.object(app.requests, "get", return_value=response):
                    self.assertIsNone(app.fetch_quote_from_web())
        response = Mock(status_code=429)
        with patch.object(app.requests, "get", return_value=response):
            self.assertIsNone(app.fetch_quote_from_web())
        response.json.assert_not_called()
        response = Mock(status_code=200)
        response.json.side_effect = ValueError("bad JSON")
        with patch.object(app.requests, "get", return_value=response):
            self.assertIsNone(app.fetch_quote_from_web())

    def test_timeout_uses_the_local_fallback(self):
        with (patch.object(app.requests, "get", side_effect=app.requests.exceptions.Timeout),
              patch.object(app, "load_cache", return_value=None),
              patch.object(app, "load_quotes", return_value=["Offline fixture."]),
              patch.object(app, "save_cache") as save):
            self.assertEqual(app.get_quote(), "Offline fixture.")
        save.assert_called_once_with(["Offline fixture."])
