import time
from config.settings import Settings
from core.state import State
from telegram.client import TelegramClient
from processors.status_processor import StatusProcessor
from processors.event_processor import EventProcessor
from services.monitor import MonitorService
from telegram.commands import CommandHandler

def initial_load(cfg: Settings, state: State, tg: TelegramClient, status_proc: StatusProcessor, monitor: MonitorService):
    status_proc.process()
    if tg.send(cfg.startup_message):
        monitor.maybe_send("🔔 초기 감시 목록")

def run(cfg: Settings | None = None):
    cfg = cfg or Settings.load()
    state = State()
    tg = TelegramClient(cfg.bot_token, cfg.chat_id)
    status_proc = StatusProcessor(cfg, state)
    monitor = MonitorService(state, tg)
    events = EventProcessor(state, tg)
    commands = CommandHandler(cfg, state, tg, monitor)

    print("Starting Unified Alert System (feature-folder refactored)...")
    try:
        initial_load(cfg, state, tg, status_proc, monitor)
    except Exception as e:
        print(f"[Init] 오류: {e}")

    while True:
        try:
            commands.handle_updates()
            events.process_all(cfg.sync_folder)
            changed = status_proc.process()
            if changed:
                monitor.maybe_send()
            time.sleep(cfg.check_interval_sec)
        except KeyboardInterrupt:
            tg.send("🛑 <b>알림 시스템 종료</b>")
            break
        except Exception as e:
            print(f"[Loop] 오류: {e}")
            time.sleep(5)
