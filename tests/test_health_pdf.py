# Copyright (c) 2026 Rayyan Anwar
from reports.health_pdf import build_health_pdf


def test_health_pdf_is_generated_locally():
    pdf = build_health_pdf(
        {"cpu_model": "Test CPU", "logical_cores": 4, "physical_cores": 2, "ram_total_gb": 8, "gpu_name": None, "backend": "CPU"},
        {"cpu_percent": 25, "ram_percent": 40, "free_disk_gb": 50},
        {"overall_readiness": 31, "cpu_capability": 12, "memory_capacity": 25, "graphics_memory": None, "method": "Not a measured speed score."},
        {"primary_constraint": "No current pressure detected", "readings": [], "recommendations": []},
        [],
    )
    assert pdf.startswith(b"%PDF-")
