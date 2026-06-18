import unittest
from datetime import date
from unittest.mock import patch

from moneyconvert.config.settings import MAX_API_RESPONSE_BYTES
from moneyconvert.services.exchange_api import ExchangeAPIError, ExchangeRateClient


class FailingClient(ExchangeRateClient):
    def _get_json(self, url):
        raise ExchangeAPIError("offline")


class FakeResponse:
    def __init__(self, body: bytes) -> None:
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return False

    def read(self, size=-1):
        return self.body[:size]


class ExchangeApiTest(unittest.TestCase):
    def test_rate_falls_back_when_api_fails(self):
        rate, online = FailingClient().get_rate("USD", "BRL")
        self.assertFalse(online)
        self.assertGreater(rate, 0)

    def test_history_falls_back_when_api_fails(self):
        points, online = FailingClient().get_history("USD", "BRL", 7)
        self.assertFalse(online)
        self.assertEqual(len(points), 7)
        self.assertIsInstance(points[0][0], date)

    def test_large_api_response_is_rejected(self):
        client = ExchangeRateClient()
        with patch("moneyconvert.services.exchange_api.urlopen", return_value=FakeResponse(b"{" + b"a" * MAX_API_RESPONSE_BYTES)):
            with self.assertRaises(ExchangeAPIError):
                client._get_json("https://example.test")


if __name__ == "__main__":
    unittest.main()
