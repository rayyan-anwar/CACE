# Copyright (c) 2026 Rayyan Anwar
"""Local-only, bounded benchmark history."""
import json
from datetime import datetime, timezone
from pathlib import Path

HISTORY_PATH = Path.home() / ".cace" / "benchmark-history.json"
MAX_RECORDS = 100

def save_history(kind: str, result: dict, hardware: dict) -> Path:
    if kind not in ("matrix", "vector"):
        raise ValueError("Unsupported benchmark history type.")
    records = []
    try:
        records = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
        if not isinstance(records, list):
            records = []
    except (OSError, json.JSONDecodeError):
        records = []
    records.append({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "kind": kind,
        "hardware": {key: hardware.get(key) for key in ("cpu_model", "logical_cores", "ram_total_gb", "gpu_name", "backend")},
        "results": result.get("results", []),
    })
    try:
        HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
        HISTORY_PATH.write_text(json.dumps(records[-MAX_RECORDS:], indent=2, default=str), encoding="utf-8")
    except OSError:
        return None
    return HISTORY_PATH

def load_history() -> list:
    try:
        records = json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
        return records[-MAX_RECORDS:] if isinstance(records, list) else []
    except (OSError, json.JSONDecodeError):
        return []
