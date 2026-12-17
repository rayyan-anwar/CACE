# Copyright (c) 2026 Rayyan Anwar
"""Explainable driver metadata checks. Does not install, update or download drivers."""
from __future__ import annotations
import re

def _version(value: str) -> tuple[int, ...]:
    parts = re.findall(r"\d+", value)
    if not parts:
        raise ValueError("Driver versions must contain at least one numeric component.")
    return tuple(int(part) for part in parts)

def assess_driver(installed: str | None, minimum: str | None = None,
                  expected_vendor: str | None = None, detected_vendor: str | None = None) -> dict:
    if installed is None:
        status = "unknown"
        comparison = None
    elif minimum is None:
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
