from dataclasses import dataclass, field
from typing import Dict, Set
from .models import PriceAlert, TrendAlert
import time

@dataclass
class State:
    active_price: Dict[str, PriceAlert] = field(default_factory=dict)
    active_trend: Dict[str, TrendAlert] = field(default_factory=dict)
    fired_ids: Set[str] = field(default_factory=set)
    last_processed_status_files: dict = field(default_factory=dict)
    last_sent_monitoring_message_hash: str = ""
    last_update_id: int = 0
    last_status_merge_time: float = 0.0

    def mark_fired(self, gid: str):
        self.fired_ids.add(gid)
        self.active_price.pop(gid, None)
        self.active_trend.pop(gid, None)

    def record_status_snapshot(self, current: dict):
        self.last_processed_status_files = current
        self.last_status_merge_time = time.time()
