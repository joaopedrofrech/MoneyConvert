import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from moneyconvert.services.models import ConversionResult
from moneyconvert.storage.history import ConversionHistory


class HistoryTest(unittest.TestCase):
    def test_append_and_load_recent(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            history = ConversionHistory(Path(temp_dir) / "history.csv")
            history.append(
                ConversionResult(
                    amount=10,
                    source_currency="BRL",
                    target_currency="USD",
                    converted_amount=2,
                    rate=0.2,
                    timestamp=datetime(2026, 1, 1, 12, 0, 0),
                    online=True,
                )
            )

            rows = history.load_recent()
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["source_currency"], "BRL")
            self.assertEqual(rows[0]["target_currency"], "USD")

    def test_load_recent_respects_limit_and_newest_first(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            history = ConversionHistory(Path(temp_dir) / "history.csv")
            for index in range(4):
                history.append(
                    ConversionResult(
                        amount=index + 1,
                        source_currency="BRL",
                        target_currency="USD",
                        converted_amount=index + 2,
                        rate=0.2,
                        timestamp=datetime(2026, 1, index + 1, 12, 0, 0),
                        online=False,
                    )
                )

            rows = history.load_recent(limit=2)
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["timestamp"], "2026-01-04T12:00:00")
            self.assertEqual(rows[1]["timestamp"], "2026-01-03T12:00:00")

    def test_clear_removes_history_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "history.csv"
            history = ConversionHistory(path)
            history.append(
                ConversionResult(
                    amount=10,
                    source_currency="BRL",
                    target_currency="USD",
                    converted_amount=2,
                    rate=0.2,
                    timestamp=datetime(2026, 1, 1, 12, 0, 0),
                    online=True,
                )
            )
            self.assertTrue(path.exists())
            history.clear()
            self.assertFalse(path.exists())


if __name__ == "__main__":
    unittest.main()
