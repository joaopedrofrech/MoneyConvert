from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class ConversionResult:
    # representa o resultado completo de uma conversão
    amount: float
    source_currency: str
    target_currency: str
    converted_amount: float
    rate: float
    timestamp: datetime
    online: bool


@dataclass(frozen=True)
class ChartStats:
    # agrupa os indicadores resumidos do gráfico
    high: float
    low: float
    variation: float
