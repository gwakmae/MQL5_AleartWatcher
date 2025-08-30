from dataclasses import dataclass
from typing import Optional

@dataclass
class BaseAlert:
    id: str
    symbol: str
    period: Optional[int]
    global_id: str
    message: str = ""
    first_seen: str = ""
    last_update: str = ""
    hash: str = ""
    missing_since: float | None = None

@dataclass
class PriceAlert(BaseAlert):
    level: float | None = None

@dataclass
class TrendAlert(BaseAlert):
    pass
