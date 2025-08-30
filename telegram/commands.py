from .client import TelegramClient
from services.monitor import MonitorService
from core.state import State
from config.settings import Settings

HELP_TEXT = (
    "<b>명령어</b>\n"
    "/list 또는 '현재 감시하고 있는 것은?' : 현재 캐시 목록\n"
    "/status : 동일\n"
    "/help : 도움말\n"
    "status = 스냅샷, event = 발화\n"
)

class CommandHandler:
    def __init__(self, cfg: Settings, state: State, tg: TelegramClient, monitor: MonitorService):
        self.cfg = cfg
        self.state = state
        self.tg = tg
        self.monitor = monitor

    def handle_updates(self):
        updates = self.tg.poll_updates(self.state.last_update_id)
        for up in updates:
            self.state.last_update_id = up["update_id"]
            msg = up.get("message")
            if not msg or "text" not in msg:
                continue
            chat_id = str(msg["chat"]["id"])
            if chat_id != self.cfg.chat_id:
                continue
            text = msg["text"].strip()
            if text in ("/list", "/status", "현재 감시하고 있는 것은?"):
                self.tg.send(self.monitor.build_message())
            elif text == "/help":
                self.tg.send(HELP_TEXT)
