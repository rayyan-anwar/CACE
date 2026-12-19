"""Versioned, local-only CACE report export."""
# Copyright (c) 2026 Rayyan Anwar
import json
import math
import os
import platform
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path

SCHEMA_VERSION = "1.1"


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



def _safe_label(value, default="Unknown"):
    """Keep exported labels short and free of control characters or path-like text."""
    if not isinstance(value, str):
        return default
    # Hardware labels must never smuggle local paths or URLs into an export.
    if (
        "\\" in value
        or "://" in value
        or ":/" in value
        or value.lstrip().startswith("/")
        or re.search(r"\s/", value)
        or re.search(r"/(?:Users|home|tmp|private|var|mnt|root|Windows|Program Files)/", value, re.IGNORECASE)
    ):
        return default
    value = re.sub(r"[^A-Za-z0-9 ._+()/:-]", "", value)[:64].strip()
    return value or default


def _safe_legacy_benchmark(data):
    """Export only bounded benchmark metrics, never arbitrary diagnostic payloads."""
    if not isinstance(data, dict):
        return {"results": []}
    safe_results = []
    allowed_numeric = {
        "size", "repeats", "seconds", "best_seconds", "worst_seconds",
        "gflops", "million_elements_per_second", "operations_per_second", "checksum",
    }
    for item in data.get("results", []):
        if not isinstance(item, dict):
            continue
        result = {"backend": _safe_label(item.get("backend"))}
        for key in allowed_numeric:
            value = item.get(key)
            if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value)):
                result[key] = value
        safe_results.append(result)
    return {"results": safe_results}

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
        "hardware": {
            key: (_safe_label((hardware or {}).get(key)) if isinstance((hardware or {}).get(key), str) else (hardware or {}).get(key))
            for key in (
                "cpu_model", "logical_cores", "physical_cores", "ram_total_gb",
                "gpu_name", "gpu_vendor", "vram_total_mb", "driver_version",
                "cuda_available", "cuda_runtime", "torch_version", "backend",
                "gpu_detection_source",
            )
            if (
                isinstance((hardware or {}).get(key), bool)
                or (isinstance((hardware or {}).get(key), (int, float)) and math.isfinite(float((hardware or {}).get(key))))
                or isinstance((hardware or {}).get(key), str)
            )
        } if hardware else {},
        "benchmark": _safe_legacy_benchmark(data),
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


def export_device_report(data, directory="reports", hardware=None, benchmark_name="benchmark"):
    """Export the portable cace.device-report schema 1.2 without host identifiers."""
    hardware = hardware or {}
    system = platform.system()
    platform_name = {"Windows": "Windows", "Linux": "Linux", "Darwin": "macOS"}.get(system, "Unknown")
    adapters = hardware.get("gpu_adapters") or []
    gpu_names = [item.get("name") for item in adapters if isinstance(item, dict) and item.get("name")]
    gpu_name = _safe_label(hardware.get("gpu_name")) if hardware.get("gpu_name") else (
        ", ".join(_safe_label(name) for name in gpu_names) if gpu_names else None
    )
    ram_gb = hardware.get("ram_total_gb")
    vram_mb = hardware.get("vram_total_mb")
    raw_results = data.get("results", []) if isinstance(data, dict) else []
    benchmarks = []

    def finite_number(value):
        return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))
    backends = set()
    for result in raw_results:
        if not isinstance(result, dict):
            continue
        backend = _safe_label(result.get("backend"))
        backends.add(backend.casefold())
        metric = next((key for key in ("gflops", "million_elements_per_second", "operations_per_second")
                       if finite_number(result.get(key))), None)
        details = {
            key: result[key] for key in ("size", "repeats", "checksum", "best_seconds", "worst_seconds")
            if key in result and finite_number(result[key])
        }
        seconds = result.get("seconds")
        benchmarks.append({
            "name": _safe_label(benchmark_name, "benchmark"),
            "status": "completed",
            "backend": backend,
            "duration_ms": round(float(seconds) * 1000, 3) if finite_number(seconds) and seconds >= 0 else None,
            "throughput": result.get(metric) if metric else None,
            "unit": metric or None,
            "details": details,
        })
    has_gpu = any(token in backend for backend in backends for token in ("cuda", "gpu", "directml"))
    capabilities = {
        "cpu_benchmark": any("cpu" in backend for backend in backends),
        "gpu_benchmark": has_gpu,
        "cuda": hardware.get("cuda_available") if isinstance(hardware.get("cuda_available"), bool) else None,
        "directml": hardware.get("directml_available") if isinstance(hardware.get("directml_available"), bool) else None,
        "apk_metadata_inspection": None,
        "thermal_data": None,
    }
    report = {
        "schema": "cace.device-report",
        "schema_version": "1.2",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_revision": _source_revision(),
        "platform": {
            "name": platform_name,
            "version": platform.release() or None,
            "architecture": platform.machine() or None,
        },
        "device": {
            "cpu_model": _safe_label(hardware.get("cpu_model")) if hardware.get("cpu_model") else None,
            "logical_cores": hardware.get("logical_cores"),
            "physical_cores": hardware.get("physical_cores"),
            "ram_total_bytes": int(float(ram_gb) * 1024**3) if finite_number(ram_gb) and ram_gb >= 0 else None,
            "gpu_vram_bytes": int(float(vram_mb) * 1024**2) if finite_number(vram_mb) and vram_mb >= 0 else None,
            "driver_version": _safe_label(hardware.get("driver_version")) if hardware.get("driver_version") else None,
            "gpu_name": gpu_name,
            "gpu_vendor": _safe_label(hardware.get("gpu_vendor")) if hardware.get("gpu_vendor") else None,
            "gpu_backend": _safe_label(hardware.get("backend")) if hardware.get("backend") else None,
        },
        "capabilities": capabilities,
        "benchmarks": benchmarks,
        "limitations": [
            "Measurements are local samples and are not sustained-performance certification.",
            "Unavailable hardware fields remain null; no device identifiers or filesystem paths are exported.",
            "CPU, CUDA and DirectML results are reported separately and should not be compared as identical execution environments.",
        ],
        "privacy": {"local_only": True, "uploaded": False, "redacted": True},
    }
    # Remove null device properties while preserving explicit unknown capability values.
    report["device"] = {key: value for key, value in report["device"].items() if value is not None}
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")
    out = path / f"cace_device_report_{stamp}.json"
    out.write_text(json.dumps(report, indent=2, allow_nan=False), encoding="utf-8")
    return out
