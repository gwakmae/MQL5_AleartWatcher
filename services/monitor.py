from core.state import State
from utils.hashing import hash_message
from telegram.client import TelegramClient

class MonitorService:
    def __init__(self, state: State, tg: TelegramClient):
        self.state = state
        self.tg = tg

    def build_message(self, title="🔔 현재 감시 목록"):
        grouped = {}
        for rec in self.state.active_price.values():
            key = (rec.symbol, rec.period)
            grouped.setdefault(key, []).append(f"  - (가격) {rec.id} @ {rec.level} [{rec.message}]")
        for rec in self.state.active_trend.values():
            key = (rec.symbol, rec.period)
            grouped.setdefault(key, []).append(f"  - (추세) {rec.id} [{rec.message}]")

        lines = [f"<b>{title}</b>"]
        if not grouped:
            lines.append("\n현재 감시 중인 알람이 없습니다.")
            return "\n".join(lines)

        def sort_key(item):
            sym, per = item
            return (sym or "", per if per is not None else 99999)

        for (sym, per) in sorted(grouped.keys(), key=sort_key):
            per_str = per if per is not None else "-"
            lines.append(f"\n<b>- {sym} (TF:{per_str}) -</b>")
            for entry in sorted(grouped[(sym, per)]):
                lines.append(entry)
        return "\n".join(lines)

    def maybe_send(self, prefix="🔔 통합 감시 목록 업데이트"):
        msg = self.build_message(prefix)
        h = hash_message(msg)
        if h != self.state.last_sent_monitoring_message_hash:
            if self.tg.send(msg):
                self.state.last_sent_monitoring_message_hash = h
