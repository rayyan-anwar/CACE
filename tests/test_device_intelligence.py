# Copyright (c) 2026 Rayyan Anwar
import pytest
from core.device_intelligence import SOFTWARE_PROFILES, assess_software, compare_devices, estimate_model_memory, health_status

def test_health_pressure_advice():
    result = health_status(95, 88)
    assert result["cpu"] == "high" and result["ram"] == "elevated"
    assert len(result["recommendations"]) == 2

def test_model_memory_estimate():
    result = estimate_model_memory(7, 4)
    assert result["weights_gb"] == 3.5
    assert result["estimated_total_gb"] == 4.38

def test_model_memory_rejects_unsupported_quantization():
    with pytest.raises(ValueError):
        estimate_model_memory(7, 3)

def test_software_assessment():
    assert assess_software(SOFTWARE_PROFILES[3], 8, 4)["status"] == "Possible with constraints"

def test_device_comparison():
    result = compare_devices({"ram_gb": 16, "logical_cores": 8}, {"ram_gb": 8, "logical_cores": 4})
    assert result["ram_difference_gb"] == 8
    assert result["logical_core_difference"] == 4

def test_invalid_device_comparison():
    with pytest.raises(ValueError):
        compare_devices({"ram_gb": 0, "logical_cores": 4}, {"ram_gb": 8, "logical_cores": 4})
