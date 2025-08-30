def legacy_compose(a: dict):
    return f"{a.get('symbol','?')}:{a.get('period') or 0}:{a.get('id','?')}"

def extract_gid(a: dict):
    return a.get("global_id") or legacy_compose(a)
