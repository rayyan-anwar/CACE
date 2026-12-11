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


def test_bottleneck_analyzer_prioritizes_highest_pressure():
    from core.device_intelligence import assess_bottlenecks
    result = assess_bottlenecks(82, 94, 40, 65)
    assert result["primary_constraint"] == "RAM"
    assert result["readings"][0]["status"] == "high"


def test_bottleneck_analyzer_rejects_invalid_percentages():
    from core.device_intelligence import assess_bottlenecks
    with pytest.raises(ValueError):
        assess_bottlenecks(101, 50, 50)


def test_device_score_is_explainable_and_omits_unknown_gpu():
    from core.device_intelligence import device_score
    result = device_score(8, 4, 2)
    assert result["graphics_memory"] is None
    assert result["overall_readiness"] == 18
    assert "Not a measured speed score" in result["method"]


def test_upgrade_advisor_recommends_only_supported_constraints():
    from core.device_intelligence import upgrade_advice
    result = upgrade_advice(8, 4, 2, 12, "AI")
    assert {item["upgrade"] for item in result} == {"RAM", "CPU / platform", "Storage", "Graphics"}
