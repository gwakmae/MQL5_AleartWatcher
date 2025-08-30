import os
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

@dataclass(frozen=True)
class Settings:
    bot_token: str
    chat_id: str
    sync_folder: str
    check_interval_sec: float = 1.0
    exact_status_mode: bool = True
    status_prune_grace_sec: float = 10.0
    startup_message: str = "<b>✅ 파이썬 알림 시스템 시작 (Snapshot+Event 모드)</b>"

    @staticmethod
    def _read_json_credentials() -> Dict[str, Any]:
        """
        telegram_token/credentials.json 을 읽어 dict 반환.
        파일이 없거나 파싱 실패 시 빈 dict.
        """
        try:
            base_dir = Path(__file__).resolve().parent.parent  # your_project/
            json_path = base_dir / "telegram_token" / "credentials.json"
            if not json_path.exists():
                return {}
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not isinstance(data, dict):
                print("[Settings] credentials.json 포맷이 dict 가 아닙니다.")
                return {}
            return data
        except Exception as e:
            print(f"[Settings] credentials.json 로드 실패: {e}")
            return {}

    @staticmethod
    def load():
        """
        로드 우선순위:
        1. telegram_token/credentials.json (존재하면 기본값 채움)
        2. 동일 키에 대한 환경 변수(ALERT_*)가 있다면 JSON 값을 override
        3. 없으면 최종 기본값(fallback)
        """
        json_data = Settings._read_json_credentials()

        def pick(env_key: str, json_key: str, default: Any):
            if env_key in os.environ and os.environ[env_key] != "":
                return os.environ[env_key]
            if json_key in json_data and json_data[json_key] not in (None, ""):
                return json_data[json_key]
            return default

        bot_token = pick("ALERT_BOT_TOKEN", "bot_token", "REPLACE_TOKEN")
        chat_id = pick("ALERT_CHAT_ID", "chat_id", "000000")
        sync_folder = pick(
            "ALERT_SYNC_FOLDER",
            "sync_folder",
            r"C:\path\to\uaea_events",
        )

        # 숫자 / bool 필드 처리
        def pick_float(env_key: str, json_key: str, default: float) -> float:
            if env_key in os.environ and os.environ[env_key] != "":
                try:
                    return float(os.environ[env_key])
                except ValueError:
                    print(f"[Settings] {env_key} 환경 변수 float 변환 실패 → default 사용")
            if json_key in json_data:
                try:
                    return float(json_data[json_key])
                except (ValueError, TypeError):
                    print(f"[Settings] credentials.json {json_key} float 변환 실패 → default")
            return default

        def pick_bool(env_key: str, json_key: str, default: bool) -> bool:
            if env_key in os.environ and os.environ[env_key] != "":
                val = os.environ[env_key].strip().lower()
                if val in ("1", "true", "yes", "y", "on"):
                    return True
                if val in ("0", "false", "no", "n", "off"):
                    return False
                print(f"[Settings] {env_key} 환경 변수 bool 해석 실패 → default")
            if json_key in json_data:
                val = json_data[json_key]
                if isinstance(val, bool):
                    return val
                if isinstance(val, (int, float)):
                    return bool(val)
                if isinstance(val, str):
                    lv = val.strip().lower()
                    if lv in ("1", "true", "yes", "y", "on"):
                        return True
                    if lv in ("0", "false", "no", "n", "off"):
                        return False
                print(f"[Settings] credentials.json {json_key} bool 해석 실패 → default")
            return default

        check_interval_sec = pick_float("ALERT_CHECK_INTERVAL", "check_interval_sec", 1.0)
        exact_status_mode = pick_bool("ALERT_EXACT_STATUS_MODE", "exact_status_mode", True)
        status_prune_grace_sec = pick_float("ALERT_STATUS_PRUNE_GRACE_SEC", "status_prune_grace_sec", 10.0)

        startup_message = pick("ALERT_STARTUP_MESSAGE", "startup_message",
                               "<b>✅ 파이썬 알림 시스템 시작 (Snapshot+Event 모드)</b>")

        return Settings(
            bot_token=bot_token,
            chat_id=chat_id,
            sync_folder=sync_folder,
            check_interval_sec=check_interval_sec,
            exact_status_mode=exact_status_mode,
            status_prune_grace_sec=status_prune_grace_sec,
            startup_message=startup_message,
        )
