import requests

class TelegramClient:
    def __init__(self, token: str, chat_id: str):
        self.token = token
        self.chat_id = chat_id

    def enabled(self):
        return not self.token.startswith("REPLACE_")

    def send(self, text: str) -> bool:
        if not self.enabled():
            print("[WARN] BOT_TOKEN 미설정 - 전송 생략")
            return False
        try:
            url = f"https://api.telegram.org/bot{self.token}/sendMessage"
            payload = {"chat_id": self.chat_id, "text": text, "parse_mode": "HTML"}
            r = requests.post(url, data=payload, timeout=10)
            if r.status_code == 200:
                return True
            print(f"[Telegram] 실패 {r.status_code}: {r.text}")
        except Exception as e:
            print(f"[Telegram] 전송 오류: {e}")
        return False

    def poll_updates(self, offset: int):
        if not self.enabled():
            return []
        try:
            url = f"https://api.telegram.org/bot{self.token}/getUpdates"
            params = {"offset": offset + 1, "timeout": 5}
            r = requests.get(url, params=params, timeout=10)
            if r.status_code == 200:
                data = r.json()
                if data.get("ok"):
                    return data.get("result", [])
        except Exception:
            pass
        return []
