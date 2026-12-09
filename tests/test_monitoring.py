# Copyright (c) 2026 Rayyan Anwar
from monitoring.metrics import gpu_metrics, system_metrics


def test_system_metrics():
    metrics = system_metrics()
    assert 0 <= metrics["ram_percent"] <= 100
    assert metrics["ram_total_gb"] > 0


def test_gpu_metrics_never_fabricates():
    metrics = gpu_metrics()
    assert "available" in metrics
    if not metrics["available"]:
        assert metrics["gpu_percent"] is None


def test_gpu_metrics_rejects_missing_device_without_fabricating():
    metrics = gpu_metrics(device_index=9999)
    assert metrics["available"] is False
    assert metrics["gpu_percent"] is None


def test_windows_gpu_engine_counter_fallback(monkeypatch):
    import sys
    from types import SimpleNamespace
    import monitoring.metrics as metrics

    monkeypatch.setattr(metrics.platform, "system", lambda: "Windows")
    monkeypatch.setitem(sys.modules, "pynvml", None)
    monkeypatch.setattr(metrics.subprocess, "run",
                        lambda *args, **kwargs: SimpleNamespace(stdout="42.5"))
    result = metrics.gpu_metrics()
    assert result["available"] is True
    assert result["gpu_percent"] == 42.5
    assert result["source"] == "Windows GPU Engine counters"
    assert result["metric_scope"] == "peak 3D engine"
    assert result["temperature_c"] is None
