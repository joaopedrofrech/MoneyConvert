from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class ConversionResult:
    amount: float
    source_currency: str
    target_currency: str
    converted_amount: float
    rate: float
    timestamp: datetime
    online: bool


@dataclass(frozen=True)
class ChartStats:
    high: float
    low: float
    variation: float
