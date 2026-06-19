from pathlib import Path

from moneyconvert.utils.paths import user_data_dir

# reúne as configurações gerais da aplicação
APP_NAME = "MoneyConvert"
API_BASE_URL = "https://api.frankfurter.dev/v2"
AUTO_REFRESH_MS = 60_000
MAX_API_RESPONSE_BYTES = 1_000_000

# define as moedas garantidas mesmo sem acesso à api
SUPPORTED_CURRENCIES = {
    "BRL": "Real brasileiro",
    "USD": "Dolar americano",
    "EUR": "Euro",
    "GBP": "Libra esterlina",
    "JPY": "Iene japones",
    "CAD": "Dolar canadense",
}

# fornece taxas aproximadas para o funcionamento offline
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

# mantém as moedas mais usadas no início dos seletores
POPULAR_CURRENCIES = ["BRL", "USD", "EUR", "GBP", "JPY", "CAD", "AUD", "CHF", "CNY", "ARS", "MXN"]

# traduz os nomes mais comuns para português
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

# associa cada moeda ao seu indicador visual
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

# define o arquivo persistente do histórico do usuário
DATA_DIR = user_data_dir()
HISTORY_FILE = DATA_DIR / "historico_conversoes.csv"

# converte os períodos visuais em quantidade de dias
PERIOD_DAYS = {
    "Diario": 2,
    "Semanal": 7,
    "Mensal": 30,
    "Anual": 365,
}
