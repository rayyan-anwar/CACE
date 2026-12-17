# Copyright (c) 2026 Rayyan Anwar
import pytest
from core.driverfit import assess_driver

def test_driverfit_compares_numeric_version_components():
    result = assess_driver("31.0.15.4624", "31.0.15.4000", "NVIDIA", "nvidia")
    assert result["status"] == "meets_declared_minimum"
    assert result["vendor_matches"] is True

def test_driverfit_flags_old_version():
    assert assess_driver("30.0", "31.0")["status"] == "below_declared_minimum"

def test_driverfit_keeps_missing_version_unknown():
    assert assess_driver(None, "1.2")["status"] == "unknown"

def test_driverfit_vendor_mismatch_overrides_version():
    assert assess_driver("99.0", "1.0", "AMD", "Intel")["status"] == "vendor_mismatch"

def test_driverfit_rejects_unparseable_version():
    with pytest.raises(ValueError):
        assess_driver("unknown", "1.0")

def test_driverfit_treats_trailing_zero_components_as_equal():
    assert assess_driver("31.0.0", "31.0")["status"] == "meets_declared_minimum"

def test_driverfit_accepts_version_suffix_but_compares_numeric_release():
    assert assess_driver("31.0.15.4624-beta", "31.0.15.4000")["status"] == "meets_declared_minimum"
