
import json
from datetime import datetime, timezone

AUDIT_FILE = "audit.jsonl"


def log_event(run_id, event, details=None):
    audit_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "run_id": run_id,
        "event": event,
        "details": details or {}
    }

    with open(AUDIT_FILE, "a", encoding="utf-8") as file:
        file.write(json.dumps(audit_entry) + "\n")
