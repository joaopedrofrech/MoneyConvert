import unittest

from moneyconvert.services.currencies import CurrencyCatalog


class FakeCurrencyClient:
    base_url = "https://example.test"

    def _get_json(self, url):
        return [
            {"iso_code": "ZZZ", "name": "Zed Coin"},
            {"iso_code": "USD", "name": "United States Dollar"},
            {"iso_code": "BRL", "name": "Brazilian Real"},
        ]


class FailingCurrencyClient:
    base_url = "https://example.test"

    def _get_json(self, url):
        raise RuntimeError("offline")


class CurrencyCatalogTest(unittest.TestCase):
    def test_popular_currencies_are_ordered_first(self):
        options = CurrencyCatalog(FakeCurrencyClient()).load()
        self.assertEqual([option.code for option in options[:2]], ["BRL", "USD"])
        self.assertIn("Dolar americano", options[1].label)

    def test_fallback_catalog_has_required_project_currencies(self):
        codes = {option.code for option in CurrencyCatalog(FailingCurrencyClient()).load()}
        self.assertTrue({"BRL", "USD", "EUR", "GBP", "JPY", "CAD"}.issubset(codes))


if __name__ == "__main__":
    unittest.main()
