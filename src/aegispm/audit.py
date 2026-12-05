import json
from pathlib import Path
from datetime import datetime, timezone

class AuditLogger:
    def __init__(self, path=None):
        self.path = Path(path) if path else None
        self.events = []
        if self.path:
            self.path.parent.mkdir(parents=True, exist_ok=True)

    def record(self, event_type, **payload):
        event = {"timestamp": datetime.now(timezone.utc).isoformat(),
                 "event": event_type, **payload}
        self.events.append(event)
        if self.path:
            with self.path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(event, sort_keys=True) + "\\n")
