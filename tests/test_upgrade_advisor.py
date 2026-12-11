# Copyright (c) 2026 Rayyan Anwar
from core.upgrade_advisor import analyze_bottlenecks, device_score, upgrade_recommendations

def sample():
    return {"logical_cores":4,"ram_total_gb":8,"gpu_name":"AMD Radeon","cuda_available":False,"directml_available":False}

def test_score_is_bounded_and_explained():
    result=device_score(sample(),{"cpu_percent":40,"ram_percent":60},{"percent":50})
    assert 0 <= result["overall"] <= 100
    assert "not a benchmark" in result["method"]

def test_bottleneck_uses_live_pressure():
    result=analyze_bottlenecks(sample(),{"cpu_percent":95,"ram_percent":90},{"percent":92})
    assert {x["component"] for x in result} >= {"CPU","RAM","Storage"}

def test_upgrade_advice_checks_compatibility():
    result=upgrade_recommendations(sample(),{"cpu_percent":20,"ram_percent":90},{"percent":30})
    assert any(x["upgrade"]=="RAM capacity" for x in result)
