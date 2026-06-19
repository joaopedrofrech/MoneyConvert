from moneyconvert.config.settings import SUPPORTED_CURRENCIES


class ValidationError(ValueError):
    """Raised when user input cannot be converted safely."""


def parse_amount(raw_value: str) -> float:
    # aceita ponto ou vírgula como separador decimal
    normalized = raw_value.strip().replace(",", ".")
    if not normalized:
        raise ValidationError("Informe um valor para conversao.")

    try:
        amount = float(normalized)
    except ValueError as exc:
        raise ValidationError("Informe um valor numerico valido.") from exc

    if amount <= 0:
        raise ValidationError("O valor deve ser maior que zero.")

    return amount


def validate_currency_pair(source: str, target: str, allowed_currencies: set[str] | None = None) -> None:
    # impede moedas desconhecidas ou pares com códigos iguais
    allowed = allowed_currencies or set(SUPPORTED_CURRENCIES)
    if source not in allowed:
        raise ValidationError("Selecione uma moeda de origem valida.")
    if target not in allowed:
        raise ValidationError("Selecione uma moeda de destino valida.")
    if source == target:
        raise ValidationError("Escolha moedas diferentes para converter.")
