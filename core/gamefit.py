# Copyright (c) 2026 Rayyan Anwar
"""Conservative game readiness checks using declared requirements and observed device facts."""
from __future__ import annotations

import math
from numbers import Real


def _valid_nonnegative(value):
    return value is None or (
        isinstance(value, Real) and not isinstance(value, bool)
        and math.isfinite(float(value)) and float(value) >= 0
    )


def assess_game(requirements: dict, device: dict) -> dict:
    """Compare declared requirements; never infer FPS or compatibility."""
    if not isinstance(requirements, dict) or not isinstance(device, dict):
        raise TypeError("requirements and device must be dictionaries")
    checks = []
    fields = (
        ("ram_gb", "minimum_ram_gb", "RAM"),
        ("storage_gb", "storage_gb", "Free storage"),
        ("logical_cores", "minimum_logical_cores", "Logical CPU cores"),
        ("gpu_vram_gb", "minimum_gpu_vram_gb", "GPU memory"),
    )
    for device_key, requirement_key, label in fields:
        required = requirements.get(requirement_key)
        available = device.get(device_key)
        if not _valid_nonnegative(required) or not _valid_nonnegative(available):
            raise ValueError(f"{label} values must be finite, non-negative numbers or unknown.")
        status = "unknown" if required is None or available is None else (
            "pass" if float(available) >= float(required) else "insufficient"
        )
        checks.append({"item": label, "required": required, "available": available, "status": status})
    known = [item for item in checks if item["status"] != "unknown"]
    failed = any(item["status"] == "insufficient" for item in checks)
    status = "below_minimum" if failed else "needs_more_info" if len(known) != len(checks) else "meets_declared_minimums"
    return {
        "status": status,
        "checks": checks,
        "gpu_name": device.get("gpu_name"),
        "notes": [
            "Requirement comparison only; no game was launched or benchmarked.",
            "This does not predict FPS, graphics quality, stutter or driver-specific behavior.",
            "Unknown values are preserved rather than treated as compatible."
        ]
    }
