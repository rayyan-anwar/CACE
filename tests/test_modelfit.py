# Copyright (c) 2026 Rayyan Anwar
import pytest
from core.modelfit import estimate_model_fit

def test_modelfit_includes_weight_margin_and_kv_cache():
    result = estimate_model_fit(7, 4, available_ram_gb=8, context_tokens=4096, kv_bytes_per_token=32768)
    assert result["weight_memory_gb"] == 3.5
    assert result["kv_cache_estimate_gb"] == 0.134
    assert result["ram_fit"] == "likely_within_estimate"

def test_modelfit_does_not_assume_unknown_vram():
    result = estimate_model_fit(7, available_ram_gb=4)
    assert result["vram_fit"] == "unknown"

@pytest.mark.parametrize("kwargs", [
    {"parameters_billions": 0}, {"parameters_billions": 7, "quantization_bits": 3},
    {"parameters_billions": 7, "available_ram_gb": -1},
    {"parameters_billions": 7, "context_tokens": 0, "kv_bytes_per_token": 1},
])
def test_modelfit_rejects_invalid_inputs(kwargs):
    with pytest.raises(ValueError):
        estimate_model_fit(**kwargs)

def test_modelfit_rejects_nan_and_infinite_memory_inputs():
    with pytest.raises(ValueError):
        estimate_model_fit(float("nan"))
    with pytest.raises(ValueError):
        estimate_model_fit(7, available_ram_gb=float("inf"))
