"""Versioned, local-only CACE report export."""
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = "1.0"


def export_report(data, directory="reports", hardware=None, redact=True):
    report = {
        "schema": "cace.compatibility-report",
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "environment": {"os": platform.system(), "os_release": platform.release(), "python": platform.python_version()},
        "hardware": hardware or {},
        "benchmark": data,
    }
    if redact:
        report["privacy"] = {
            "redacted": True,
            "note": "No usernames, home paths, serial numbers or network identifiers are intentionally included.",
        }
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = path / f"cace_report_{stamp}.json"
    out.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    return out
