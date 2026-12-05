"""Versioned, local-only CACE report export."""
# Copyright (c) 2026 Rayyan Anwar
import json
import os
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = "1.0"


def _source_revision():
    configured = os.environ.get("CACE_SOURCE_REVISION")
    if configured:
        return configured[:64]
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True, text=True, timeout=1, check=True,
        )
        return result.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def export_report(data, directory="reports", hardware=None, redact=True):
    report = {
        "schema": "cace.compatibility-report",
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_revision": _source_revision(),
        "environment": {
            "os": platform.system(),
            "os_release": platform.release(),
            "machine": platform.machine(),
            "python": platform.python_version(),
        },
        "hardware": {key: (hardware or {}).get(key) for key in (
            "cpu_model", "logical_cores", "physical_cores", "ram_total_gb",
            "gpu_name", "gpu_vendor", "vram_total_mb", "driver_version",
            "cuda_available", "cuda_runtime", "torch_version", "backend",
            "gpu_adapters", "gpu_detection_source",
        )} if hardware else {},
        "benchmark": data,
    }
    if redact:
        report["privacy"] = {
            "redacted": True,
            "note": "Only the documented hardware summary fields are exported; host identifiers and diagnostic notes are excluded.",
        }
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = path / f"cace_report_{stamp}.json"
    out.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    return out
