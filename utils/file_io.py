import json, time, glob, os
from typing import Optional, Iterable

def safe_load_json(path: str, retries=3, delay=0.05) -> Optional[dict]:
    for i in range(retries):
        try:
            with open(path, "r", encoding="utf-8-sig") as f:
                return json.load(f)
        except json.JSONDecodeError:
            if i == retries - 1:
                raise
            time.sleep(delay)
        except FileNotFoundError:
            return None
    return None

def list_status_files(sync_folder: str):
    return glob.glob(os.path.join(sync_folder, "status_*.json"))

def list_event_files(sync_folder: str):
    return [
        f for f in glob.glob(os.path.join(sync_folder, "*.json"))
        if not os.path.basename(f).startswith("status_")
    ]

def remove_file(path: str):
    try:
        os.remove(path)
    except OSError:
        pass

def modified_time(path: str) -> float:
    try:
        return os.path.getmtime(path)
    except FileNotFoundError:
        return 0.0

def iter_files_with_mtime(files: Iterable[str]):
    import os
    for f in files:
        yield os.path.basename(f), modified_time(f)
