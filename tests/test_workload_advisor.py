# Copyright (c) 2026 Rayyan Anwar
import pytest
from core.workload_advisor import PROFILES, assess_workload

def test_all_profiles_have_valid_requirements():
    assert PROFILES
    for profile in PROFILES.values():
        assert profile.min_ram_gb > 0
        assert profile.recommended_ram_gb >= profile.min_ram_gb
        assert profile.min_logical_cores >= 1

def test_low_memory_device_not_recommended_for_video():
    assert assess_workload("Video editing", 5.9, 4)["status"] == "Not recommended"

def test_development_can_be_constrained():
    assert assess_workload("Web and Python development", 5.9, 4)["status"] == "Possible with constraints"

def test_cpu_only_ai_does_not_claim_gpu():
    result = assess_workload("Local small AI models", 8, 4)
    assert not result["cuda_detected"]
    assert any("CPU-only" in note for note in result["notes"])

def test_invalid_values_rejected():
    with pytest.raises(ValueError):
        assess_workload("Data analysis", 0, 4)


def test_directml_is_reported_as_optional_ai_acceleration():
    result = assess_workload("Local small AI models", 8, 4, directml_available=True)
    assert result["directml_detected"] is True
    assert result["gpu_acceleration_detected"] is True
    assert any("DirectML" in note for note in result["notes"])
