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
