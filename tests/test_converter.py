import unittest

from moneyconvert.services.converter import CurrencyConverter
from moneyconvert.services.validation import ValidationError, parse_amount, validate_currency_pair


class FakeRateClient:
    def get_rate(self, source, target):
        return 2.5, True

    def get_history(self, source, target, days):
        return [
            (__import__("datetime").date(2026, 1, 1), 2.0),
            (__import__("datetime").date(2026, 1, 2), 2.5),
            (__import__("datetime").date(2026, 1, 3), 3.0),
        ], True


class ConverterTest(unittest.TestCase):
    def test_parse_amount_accepts_comma(self):
        self.assertEqual(parse_amount("10,50"), 10.5)

    def test_parse_amount_rejects_invalid_value(self):
        with self.assertRaises(ValidationError):
            parse_amount("abc")

    def test_validate_currency_pair_rejects_equal_currencies(self):
        with self.assertRaises(ValidationError):
            validate_currency_pair("BRL", "BRL")

    def test_validate_currency_pair_rejects_unknown_currency(self):
        with self.assertRaises(ValidationError):
            validate_currency_pair("BRL", "BTC")

    def test_convert_uses_rate_and_rounds_result(self):
        converter = CurrencyConverter(FakeRateClient())
        result = converter.convert("10", "BRL", "USD")
        self.assertEqual(result.converted_amount, 25.0)
        self.assertTrue(result.online)

    def test_chart_stats(self):
        converter = CurrencyConverter(FakeRateClient())
        _, stats, online = converter.chart_data("BRL", "USD", 7)
        self.assertEqual(stats.high, 3.0)
        self.assertEqual(stats.low, 2.0)
        self.assertEqual(stats.variation, 50.0)
        self.assertTrue(online)


if __name__ == "__main__":
    unittest.main()
