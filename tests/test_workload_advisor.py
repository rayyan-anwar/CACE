# Copyright (c) 2026 Rayyan Anwar
import pytest

from core.workload_advisor import PROFILES, assess_workload


def test_all_profiles_have_valid_requirements():
    assert PROFILES
    for profile in PROFILES.values():
        assert profile.min_ram_gb > 0
        assert profile.recommended_ram_gb >= profile.min_ram_gb
        assert profile.min_logical_cores >= 1


def test_low_memory_machine_is_not_recommended_for_video():
    result = assess_workload("Video editing", 5.9, 4)
    assert result["status"] == "Not recommended"
    assert result["level"] == "poor"


def test_midrange_machine_gets_constrained_status():
    result = assess_workload("Web and Python development", 5.9, 4)
    assert result["status"] == "Possible with constraints"


def test_ai_advisor_does_not_assume_gpu_acceleration():
    result = assess_workload("Local small AI models", 8, 4, cuda_available=False)
    assert result["cuda_detected"] is False
    assert any("CPU-only" in note for note in result["notes"])


@pytest.mark.parametrize("ram,cores", [(0, 4), (8, 0), (-1, 2)])
def test_invalid_hardware_values_are_rejected(ram, cores):
    with pytest.raises(ValueError):
        assess_workload("Data analysis", ram, cores)


def test_unknown_workload_is_rejected():
    with pytest.raises(ValueError):
        assess_workload("Magic workload", 16, 8)
