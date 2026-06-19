from __future__ import annotations

from dataclasses import dataclass

from moneyconvert.config.settings import CURRENCY_FLAGS, LOCAL_CURRENCY_NAMES, POPULAR_CURRENCIES, SUPPORTED_CURRENCIES
from moneyconvert.services.exchange_api import ExchangeRateClient


@dataclass(frozen=True)
class CurrencyOption:
    code: str
    name: str
    flag: str

    @property
    def label(self) -> str:
        return f"{self.flag} {self.code} ({self.name})"


class CurrencyCatalog:
    # carrega e organiza as moedas disponíveis para os seletores
    def __init__(self, client: ExchangeRateClient | None = None) -> None:
        self.client = client or ExchangeRateClient()

    def load(self) -> list[CurrencyOption]:
        api_options = self._load_from_api()
        # mantém um catálogo local caso a api não responda
        if not api_options:
            api_options = [
                CurrencyOption(code=code, name=name, flag=CURRENCY_FLAGS.get(code, "¤"))
                for code, name in SUPPORTED_CURRENCIES.items()
            ]

        by_code = {option.code: option for option in api_options}
        ordered = [by_code.pop(code) for code in POPULAR_CURRENCIES if code in by_code]
        ordered.extend(sorted(by_code.values(), key=lambda option: option.code))
        return ordered

    def _load_from_api(self) -> list[CurrencyOption]:
        try:
            payload = self.client._get_json(f"{self.client.base_url}/currencies")
        except Exception:
            return []

        options = []
        for item in payload:
            code = item.get("iso_code")
            if not code:
                continue
            options.append(
                CurrencyOption(
                    code=code,
                    name=LOCAL_CURRENCY_NAMES.get(code, item.get("name", code)),
                    flag=CURRENCY_FLAGS.get(code, "¤"),
                )
            )
        return options
