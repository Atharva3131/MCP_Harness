import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def append_tool_event(log_path: str, event: dict[str, Any]) -> None:
    """Append one JSON object to the local tool-call JSONL audit file."""
    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        **event,
    }
    with path.open("a", encoding="utf-8") as output:
        output.write(json.dumps(record, ensure_ascii=False, default=str) + "\n")
