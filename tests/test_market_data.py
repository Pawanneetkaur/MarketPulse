import os
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from marketpulse.market_data import fetch_bars


class TestMarketData(unittest.TestCase):

    def setUp(self):
        self.enterContext(patch.dict(os.environ, {
            "APCA_API_KEY_ID": "test-key",
            "APCA_API_SECRET_KEY": "test-secret",
        }))

    @patch("marketpulse.market_data.fetch_json")
    def test_pagination(self, mock_fetch):
        mock_fetch.side_effect = [
            {"bars": [{"c": 100}], "next_page_token": "page2"},
            {"bars": [{"c": 101}], "next_page_token": None},
        ]

        result = fetch_bars("AAPL", "2025-01-01", "2025-01-03")

        self.assertEqual(len(result["bars"]), 2)
        self.assertEqual(mock_fetch.call_count, 2)

        request = mock_fetch.call_args_list[1].args[0]
        params = parse_qs(urlsplit(request.full_url).query)
        self.assertEqual(params["page_token"], ["page2"])

    @patch("marketpulse.market_data.fetch_json")
    def test_empty_response(self, mock_fetch):
        mock_fetch.return_value = {
            "bars": None,
            "next_page_token": None,
        }

        result = fetch_bars("AAPL", "2025-01-01", "2025-01-03")
        self.assertEqual(result["bars"], [])

    @patch("marketpulse.market_data.fetch_json")
    def test_repeated_token(self, mock_fetch):
        mock_fetch.return_value = {
            "bars": [],
            "next_page_token": "same-token",
        }

        with self.assertRaisesRegex(RuntimeError, "Repeated"):
            fetch_bars("AAPL", "2025-01-01", "2025-01-03")

    @patch("marketpulse.market_data.fetch_json")
    def test_max_pages_stops_pagination(self, mock_fetch):
        mock_fetch.side_effect = [
            {"bars": [{"c": 100}], "next_page_token": "page2"},
            {"bars": [{"c": 101}], "next_page_token": "page3"},
        ]

        with self.assertRaisesRegex(RuntimeError, "Maximum page limit reached"):
            fetch_bars("AAPL", "2025-01-01", "2025-01-03", max_pages=2)

        self.assertEqual(mock_fetch.call_count, 2)
        