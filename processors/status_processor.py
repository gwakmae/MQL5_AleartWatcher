from core.state import State
from core.models import PriceAlert, TrendAlert
from config.settings import Settings
from utils.file_io import list_status_files, safe_load_json, iter_files_with_mtime
from utils.misc import extract_gid
from utils.hashing import build_alert_hash
from utils.time_utils import now_iso
import time

class StatusProcessor:
    def __init__(self, cfg: Settings, state: State):
        self.cfg = cfg
        self.state = state

    def detect_changes(self):
        changed = False
        current = {}
        status_files = list_status_files(self.cfg.sync_folder)
        for fn, mt in iter_files_with_mtime(status_files):
            current[fn] = mt
            if fn not in self.state.last_processed_status_files or self.state.last_processed_status_files[fn] != mt:
                changed = True
        if len(current) != len(self.state.last_processed_status_files):
            changed = True
        return changed, current

    def merge(self):
        snap_price = set()
        snap_trend = set()
        new_count = 0
        upd_count = 0
        for path in list_status_files(self.cfg.sync_folder):
            data = safe_load_json(path)
            if not data:
                continue

            for a in data.get("price_alerts", []):
                gid = extract_gid(a)
                if not gid or gid in self.state.fired_ids:
                    continue
                snap_price.add(gid)
                record = {
                    "id": a.get("id"),
                    "symbol": a.get("symbol"),
                    "period": a.get("period"),
                    "global_id": gid,
                    "message": a.get("message",""),
                    "level": a.get("level"),
                }
                new_hash = build_alert_hash(record)
                cur = self.state.active_price.get(gid)
                if cur is None:
                    now = now_iso()
                    self.state.active_price[gid] = PriceAlert(
                        first_seen=now, last_update=now, hash=new_hash, **record
                    )
                    new_count += 1
                else:
                    if cur.hash != new_hash:
                        cur.message = record["message"]
                        cur.level = record["level"]
                        cur.last_update = now_iso()
                        cur.hash = new_hash
                        upd_count += 1
                    if cur.missing_since:
                        cur.missing_since = None

            for a in data.get("trendline_alerts", []):
                gid = extract_gid(a)
                if not gid or gid in self.state.fired_ids:
                    continue
                snap_trend.add(gid)
                record = {
                    "id": a.get("id"),
                    "symbol": a.get("symbol"),
                    "period": a.get("period"),
                    "global_id": gid,
                    "message": a.get("message",""),
                }
                new_hash = build_alert_hash(record)
                cur = self.state.active_trend.get(gid)
                if cur is None:
                    now = now_iso()
                    self.state.active_trend[gid] = TrendAlert(
                        first_seen=now, last_update=now, hash=new_hash, **record
                    )
                    new_count += 1
                else:
                    if cur.hash != new_hash:
                        cur.message = record["message"]
                        cur.last_update = now_iso()
                        cur.hash = new_hash
                        upd_count += 1
                    if cur.missing_since:
                        cur.missing_since = None
        return new_count, upd_count, snap_price, snap_trend

    def prune(self, snap_price, snap_trend):
        if not self.cfg.exact_status_mode:
            return
        now_ts = time.time()

        def do(bucket, snapshot):
            remove = []
            for gid, rec in bucket.items():
                if gid in self.state.fired_ids:
                    continue
                if gid not in snapshot:
                    if rec.missing_since is None:
                        rec.missing_since = now_ts
                    elif (now_ts - rec.missing_since) >= self.cfg.status_prune_grace_sec:
                        remove.append(gid)
            for gid in remove:
                print(f"[Prune] {gid}")
                bucket.pop(gid, None)

        do(self.state.active_price, snap_price)
        do(self.state.active_trend, snap_trend)

    def process(self):
        changed, current = self.detect_changes()
        if not changed:
            return False
        print("[Status] 변경 감지 → 병합 진행...")
        new_c, upd_c, sp, st = self.merge()
        self.state.record_status_snapshot(current)
        print(f"[Status] Merge 완료: new={new_c}, updated={upd_c}, snapshot_price={len(sp)}, snapshot_trend={len(st)}")
        self.prune(sp, st)
        return True
