# Copyright (c) 2026 Rayyan Anwar
from core.gamefit import assess_game

def test_gamefit_passes_declared_minimums():
    result = assess_game(
        {"minimum_ram_gb": 8, "storage_gb": 20, "minimum_logical_cores": 4, "minimum_gpu_vram_gb": 4},
        {"ram_gb": 16, "storage_gb": 50, "logical_cores": 8, "gpu_vram_gb": 8, "gpu_name": "Example GPU"},
    )
    assert result["status"] == "meets_declared_minimums"

def test_gamefit_preserves_unknown_gpu():
    result = assess_game({"minimum_gpu_vram_gb": 4}, {"gpu_vram_gb": None})
    assert result["status"] == "needs_more_info"
    assert result["checks"][3]["status"] == "unknown"

def test_gamefit_detects_insufficient_requirement():
    result = assess_game({"minimum_ram_gb": 8}, {"ram_gb": 4})
    assert result["status"] == "below_minimum"

import pytest

def test_gamefit_rejects_negative_or_nonfinite_requirements():
    with pytest.raises(ValueError):
        assess_game({"minimum_ram_gb": -1}, {"ram_gb": 8})
    with pytest.raises(ValueError):
        assess_game({"minimum_ram_gb": float("inf")}, {"ram_gb": 8})
