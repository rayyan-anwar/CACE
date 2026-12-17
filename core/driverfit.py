# Copyright (c) 2026 Rayyan Anwar
"""Explainable driver metadata checks. Does not install, update or download drivers."""
from __future__ import annotations

import re


def _version(value: str) -> tuple[int, ...]:
    if not isinstance(value, str) or not re.fullmatch(r"[vV]?\d+(?:\.\d+)*(?:[-+][A-Za-z0-9.-]+)?", value.strip()):
        raise ValueError("Use a numeric dotted driver version, optionally with a suffix.")
    normalized = value.strip().lstrip("vV").split("-", 1)[0].split("+", 1)[0]
    parts = [int(part) for part in normalized.split(".")]
    while len(parts) > 1 and parts[-1] == 0:
        parts.pop()
    return tuple(parts)


def assess_driver(installed: str | None, minimum: str | None = None,
                  expected_vendor: str | None = None, detected_vendor: str | None = None) -> dict:
    if installed is None:
        status = "unknown"
        comparison = None
    elif minimum is None:
        _version(installed)
        status = "version_detected"
        comparison = None
    else:
        comparison = _version(installed) >= _version(minimum)
        status = "meets_declared_minimum" if comparison else "below_declared_minimum"
    vendor_match = None
    if expected_vendor and detected_vendor:
        vendor_match = expected_vendor.strip().casefold() == detected_vendor.strip().casefold()
    if vendor_match is False:
        status = "vendor_mismatch"
    return {
        "status": status,
        "installed_version": installed,
        "minimum_version": minimum,
        "version_meets_minimum": comparison,
        "expected_vendor": expected_vendor,
        "detected_vendor": detected_vendor,
        "vendor_matches": vendor_match,
        "notes": [
            "Metadata comparison only; no driver package was downloaded, installed or executed.",
            "A version match does not certify stability, performance or hardware support."
        ]
    }
