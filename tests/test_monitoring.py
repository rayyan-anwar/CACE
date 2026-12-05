from monitoring.metrics import system_metrics, gpu_metrics

def test_system_metrics():
    m=system_metrics()
    assert 0 <= m["ram_percent"] <= 100
    assert m["ram_total_gb"] > 0

def test_gpu_metrics_never_fabricates():
    m=gpu_metrics()
    assert "available" in m
    if not m["available"]:
        assert m["gpu_percent"] is None
