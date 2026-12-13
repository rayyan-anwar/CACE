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

def test_system_metrics_include_storage_and_uptime(tmp_path, monkeypatch):
    import monitoring.metrics as metrics

    result = metrics.system_metrics(tmp_path)
    assert 0 <= result["disk_percent"] <= 100
    assert result["disk_total_gb"] > 0
    assert result["disk_free_gb"] >= 0
    assert result["uptime_seconds"] >= 0
    assert result["battery_available"] is False


def test_battery_metrics_are_reported_when_supported(tmp_path, monkeypatch):
    from types import SimpleNamespace
    import monitoring.metrics as metrics

    monkeypatch.setattr(metrics.psutil, "sensors_battery", lambda: SimpleNamespace(
        percent=73.5, power_plugged=True, secsleft=metrics.psutil.POWER_TIME_UNKNOWN
    ))
    result = metrics.system_metrics(tmp_path)
    assert result["battery_available"] is True
    assert result["battery_percent"] == 73.5
    assert result["battery_plugged"] is True
    assert result["battery_seconds_left"] is None


def test_battery_unavailable_is_explicit(tmp_path, monkeypatch):
    import monitoring.metrics as metrics

    monkeypatch.setattr(metrics.psutil, "sensors_battery", lambda: None)
    result = metrics.system_metrics(tmp_path)
    assert result["battery_available"] is False
    assert result["battery_percent"] is None
