import unittest
from unittest.mock import patch

from adapter.nightscout import NightscoutAdapter
from libs.base_adapter import FetchError


class NightscoutTests(unittest.TestCase):
    @patch("adapter.nightscout.requests.get")
    def test_authentication(self, get):
        get.return_value.is_redirect = False
        get.return_value.json.return_value = []
        digest = "a9993e364706816aba3e25717850c26c9cd0d89d"
        for secret, expected in [("abc", digest), (digest.upper(), digest), ("", None)]:
            with self.subTest(secret=secret):
                NightscoutAdapter({"ns_url": "https://example.org", "api_secret": secret}).fetch()
                self.assertEqual(get.call_args.kwargs["headers"].get("api-secret"), expected)

    @patch("adapter.nightscout.requests.get")
    def test_redirect(self, get):
        get.return_value.is_redirect = True
        with self.assertRaises(FetchError):
            NightscoutAdapter({"ns_url": "https://example.org"}).fetch()
        self.assertFalse(get.call_args.kwargs["allow_redirects"])
