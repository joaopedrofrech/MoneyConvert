from __future__ import annotations

import csv
from pathlib import Path

from moneyconvert.config.settings import HISTORY_FILE
from moneyconvert.services.models import ConversionResult


class ConversionHistory:
    # gerencia o histórico local em formato csv
    fieldnames = [
        "timestamp",
        "amount",
        "source_currency",
        "target_currency",
        "converted_amount",
        "rate",
        "online",
    ]

    def __init__(self, path: Path = HISTORY_FILE) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def append(self, result: ConversionResult) -> None:
        # cria o cabeçalho apenas no primeiro registro
        file_exists = self.path.exists()
        with self.path.open("a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=self.fieldnames)
            if not file_exists:
                writer.writeheader()
            writer.writerow(
                {
                    "timestamp": result.timestamp.isoformat(timespec="seconds"),
                    "amount": f"{result.amount:.2f}",
                    "source_currency": result.source_currency,
                    "target_currency": result.target_currency,
                    "converted_amount": f"{result.converted_amount:.2f}",
                    "rate": f"{result.rate:.8f}",
                    "online": str(result.online),
                }
            )

    def load_recent(self, limit: int = 12) -> list[dict[str, str]]:
        if not self.path.exists():
            return []

        with self.path.open("r", newline="", encoding="utf-8") as file:
            rows = list(csv.DictReader(file))

        return rows[-limit:][::-1]

    def clear(self) -> None:
        if self.path.exists():
            self.path.unlink()
