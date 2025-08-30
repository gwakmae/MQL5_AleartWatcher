import hashlib

def build_alert_hash(record: dict):
    parts = [
        str(record.get("id","")),
        str(record.get("symbol","")),
        str(record.get("period","")),
        str(record.get("level","")),
        str(record.get("message","")),
    ]
    return hashlib.sha1("||".join(parts).encode("utf-8")).hexdigest()

def hash_message(msg: str):
    return hashlib.sha1(msg.encode("utf-8")).hexdigest()
