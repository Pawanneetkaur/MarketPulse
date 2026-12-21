import unittest
from io import BytesIO
from urllib.error import HTTPError
from urllib.request import Request
from unittest.mock import patch, call

from marketpulse.http_client import fetch_json


class TestHTTPClient(unittest.TestCase):

    def setUp(self):
        self.request = Request("https://example.invalid")
        self.http = self.enterContext(
            patch("marketpulse.http_client.urlopen")
        )
        self.sleep = self.enterContext(
            patch("marketpulse.http_client.time.sleep")
        )

    def test_server_error_recovery(self):
        self.http.side_effect = [
            HTTPError(self.request.full_url, 503, "", {}, None),
            BytesIO(b'{"ok": true}'),
        ]

        self.assertEqual(fetch_json(self.request), {"ok": True})
        self.assertEqual(self.http.call_count, 2)
        self.sleep.assert_called_once_with(2)

    def test_invalid_credentials(self):
        self.http.side_effect = HTTPError(
            self.request.full_url, 401, "", {}, None
        )

        with self.assertRaisesRegex(RuntimeError, "401"):
            fetch_json(self.request)

        self.assertEqual(self.http.call_count, 1)
        self.sleep.assert_not_called()

    def test_rate_limit(self):
        self.http.side_effect = [
            HTTPError(
                self.request.full_url, 429, "",
                {"Retry-After": "7"}, None
            ),
            BytesIO(b'{"ok": true}'),
        ]

        self.assertEqual(fetch_json(self.request), {"ok": True})
        self.sleep.assert_called_once_with(7)

    def test_timeout_exhaustion(self):
        self.http.side_effect = TimeoutError()

        with self.assertRaisesRegex(RuntimeError, "connection failed"):
            fetch_json(self.request)

        self.assertEqual(self.http.call_count, 3)
        self.assertEqual(self.sleep.call_args_list, [call(2), call(4)])