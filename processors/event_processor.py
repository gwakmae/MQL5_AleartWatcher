from core.state import State
from telegram.client import TelegramClient
from utils.file_io import list_event_files, safe_load_json, remove_file

class EventProcessor:
    def __init__(self, state: State, tg: TelegramClient):
        self.state = state
        self.tg = tg

    def process_one(self, path: str):
        data = safe_load_json(path)
        if not data:
            return False
        symbol = data.get("symbol")
        typ    = data.get("type")
        gid    = data.get("global_id")
        local  = data.get("id")
        price  = data.get("price")
        level  = data.get("level")
        msg    = data.get("message","")

        if gid:
            self.state.mark_fired(gid)
            print(f"[Event] Fired & removed: {gid}")

        if typ == "price":
            title = f"<b>🚨 {symbol} 가격 터치</b>"
        elif typ == "trendline":
            title = f"<b>📈 {symbol} 추세선 터치</b>"
        else:
            title = f"<b>⚠ {symbol} 이벤트</b>"

        lines = [title, f"<b>ID:</b> {local}", f"<b>Global:</b> {gid}"]
        if level is not None:
            lines.append(f"<b>레벨:</b> {level}")
        if price is not None:
            lines.append(f"<b>터치 가격:</b> {price}")
        if msg:
            lines.append(f"<b>메시지:</b> {msg}")
        self.tg.send("\n".join(lines))
        return True

    def process_all(self, sync_folder: str):
        for p in list_event_files(sync_folder):
            if self.process_one(p):
                remove_file(p)
