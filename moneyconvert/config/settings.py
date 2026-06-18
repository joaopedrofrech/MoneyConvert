from pathlib import Path

from moneyconvert.utils.paths import user_data_dir

APP_NAME = "MoneyConvert"
API_BASE_URL = "https://api.frankfurter.dev/v2"
AUTO_REFRESH_MS = 60_000
MAX_API_RESPONSE_BYTES = 1_000_000
SUPPORTED_CURRENCIES = {
    "BRL": "Real brasileiro",
    "USD": "Dolar americano",
    "EUR": "Euro",
    "GBP": "Libra esterlina",
    "JPY": "Iene japones",
    "CAD": "Dolar canadense",
}

FALLBACK_RATES_TO_BRL = {
    "BRL": 1.0,
    "USD": 5.25,
    "EUR": 5.72,
    "GBP": 6.72,
    "JPY": 0.036,
    "CAD": 3.84,
    "AUD": 3.42,
    "CHF": 6.38,
    "CNY": 0.73,
    "ARS": 0.0042,
    "MXN": 0.28,
}

POPULAR_CURRENCIES = ["BRL", "USD", "EUR", "GBP", "JPY", "CAD", "AUD", "CHF", "CNY", "ARS", "MXN"]

LOCAL_CURRENCY_NAMES = {
    "BRL": "Real brasileiro",
    "USD": "Dolar americano",
    "EUR": "Euro",
    "GBP": "Libra esterlina",
    "JPY": "Iene japones",
    "CAD": "Dolar canadense",
    "AUD": "Dolar australiano",
    "CHF": "Franco suico",
    "CNY": "Yuan chines",
    "ARS": "Peso argentino",
    "MXN": "Peso mexicano",
}

CURRENCY_FLAGS = {
    "BRL": "🇧🇷",
    "USD": "🇺🇸",
    "EUR": "🇪🇺",
    "GBP": "🇬🇧",
    "JPY": "🇯🇵",
    "CAD": "🇨🇦",
    "AUD": "🇦🇺",
    "CHF": "🇨🇭",
    "CNY": "🇨🇳",
    "ARS": "🇦🇷",
    "MXN": "🇲🇽",
}

DATA_DIR = user_data_dir()
HISTORY_FILE = DATA_DIR / "historico_conversoes.csv"

PERIOD_DAYS = {
    "Diario": 2,
    "Semanal": 7,
    "Mensal": 30,
    "Anual": 365,
}
