# Copyright (c) 2026 Rayyan Anwar
import pytest

from core.preflight import preflight


def test_matrix_preflight_reports_memory(monkeypatch):
    class Memory:
        available = 10_000_000
    monkeypatch.setattr("core.preflight.psutil.virtual_memory", lambda: Memory())
    result = preflight("matrix", 100, "CPU")
    assert result["estimated_bytes"] == 120_000
    assert result["allowed"] is True


def test_rejects_oversized_and_invalid_workloads():
    with pytest.raises(ValueError):
        preflight("matrix", 5000)
    with pytest.raises(ValueError):
        preflight("vector", 0)
    with pytest.raises(ValueError):
        preflight("unknown", 10)
