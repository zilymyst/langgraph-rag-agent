import json
from datetime import datetime
import os

LOG_FILE = "logs/security_audit.jsonl"

def write_audit(tool: str, target: str, ok: bool, reason: str = ""):
    os.makedirs("logs", exist_ok=True)

    record = {
        "time": datetime.now().isoformat(timespec="seconds"),
        "tool": tool,
        "target": target,
        "ok": ok,
        "reason": reason
    }

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")