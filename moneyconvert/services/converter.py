from datetime import datetime

from moneyconvert.services.exchange_api import ExchangeRateClient
from moneyconvert.services.models import ChartStats, ConversionResult
from moneyconvert.services.exchange_api import ExchangeAPIError
from moneyconvert.services.validation import parse_amount, validate_currency_pair
from moneyconvert.services.validation import ValidationError


class CurrencyConverter:
    # coordena a validação, a cotação e o cálculo da conversão
    def __init__(self, rate_client: ExchangeRateClient | None = None, supported_codes: set[str] | None = None) -> None:
        self.rate_client = rate_client or ExchangeRateClient()
        self.supported_codes = supported_codes

    def convert(self, raw_amount: str, source: str, target: str) -> ConversionResult:
        # valida os dados antes de consultar a taxa de câmbio
        amount = parse_amount(raw_amount)
        validate_currency_pair(source, target, self.supported_codes)
        try:
            rate, online = self.rate_client.get_rate(source, target)
        except ExchangeAPIError as exc:
            raise ValidationError("Nao foi possivel obter taxa para este par sem internet/API.") from exc
        return ConversionResult(
            amount=amount,
            source_currency=source,
            target_currency=target,
            converted_amount=round(amount * rate, 2),
            rate=rate,
            timestamp=datetime.now(),
            online=online,
        )

    def chart_data(self, source: str, target: str, days: int) -> tuple[list[tuple[object, float]], ChartStats, bool]:
        # prepara os pontos e as estatísticas exibidos no gráfico
        validate_currency_pair(source, target, self.supported_codes)
        try:
            points, online = self.rate_client.get_history(source, target, days)
        except ExchangeAPIError as exc:
            raise ValidationError("Nao foi possivel obter dados historicos para este par.") from exc
        values = [value for _, value in points]
        if not values:
            stats = ChartStats(high=0, low=0, variation=0)
            return [], stats, online

        high = max(values)
        low = min(values)
        variation = ((values[-1] - values[0]) / values[0]) * 100 if values[0] else 0
        return points, ChartStats(high=high, low=low, variation=variation), online
