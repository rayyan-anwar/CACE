# Copyright (c) 2026 Rayyan Anwar
import json
from pathlib import Path

from reports.export import export_report


def test_export_is_versioned_and_redacted(tmp_path, monkeypatch):
    monkeypatch.setenv("CACE_SOURCE_REVISION", "test-revision")
    path = export_report(
        {"results": [{"backend": "CPU", "size": 32, "repeats": 1}]},
        directory=tmp_path,
        hardware={
            "gpu_vendor": "AMD",
            "gpu_adapters": [{"name": "Radeon", "vendor": "AMD", "evidence": "lspci"}],
            "notes": ["private diagnostic"],
            "hostname": "private-host",
            "serial_number": "private-serial",
            "user_path": "C:/Users/private-user",
        },
    )
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["schema"] == "cace.compatibility-report"
    assert data["schema_version"] == "1.1"
    assert data["source_revision"] == "test-revision"
    assert data["environment"]["machine"]
    assert data["hardware"]["gpu_vendor"] == "AMD"
    assert "gpu_adapters" not in data["hardware"]
    assert "notes" not in data["hardware"]
    assert data["benchmark"]["results"][0]["backend"] == "CPU"
    encoded = path.read_text(encoding="utf-8")
    for private_value in ("private-host", "private-serial", "private-user", "private diagnostic", "lspci"):
        assert private_value not in encoded
    assert data["privacy"]["redacted"] is True


def test_portable_device_report_matches_schema_contract_and_redacts_host_data(tmp_path, monkeypatch):
    from reports.export import export_device_report

    monkeypatch.setenv("CACE_SOURCE_REVISION", "test-revision")
    path = export_device_report(
        {"results": [
            {"backend": "CPU/NumPy", "seconds": 0.02, "million_elements_per_second": 12.5,
             "size": 100000, "repeats": 3, "checksum": 4.5, "notes": "private diagnostic"},
            {"backend": "DirectML", "seconds": 0.01, "gflops": 2.2, "size": 256, "repeats": 1},
        ]},
        directory=tmp_path,
        hardware={
            "cpu_model": "Test CPU", "logical_cores": 4, "physical_cores": 2,
            "ram_total_gb": 8, "gpu_name": "Test GPU", "gpu_vendor": "AMD",
            "cuda_available": False, "directml_available": True,
            "serial_number": "must-not-export", "hostname": "private-host",
            "notes": ["private diagnostic"],
        },
        benchmark_name="matrix",
    )
    report = json.loads(path.read_text(encoding="utf-8"))
    schema = json.loads((Path(__file__).resolve().parents[1] / "reports" / "schema.json").read_text(encoding="utf-8"))
    assert report["schema"] == schema["properties"]["schema"]["const"]
    assert report["schema_version"] == schema["properties"]["schema_version"]["const"]
    assert report["source_revision"] == "test-revision"
    assert report["device"]["ram_total_bytes"] == 8 * 1024**3
    assert report["capabilities"]["directml"] is True
    assert report["capabilities"]["cuda"] is False
    assert [item["backend"] for item in report["benchmarks"]] == ["CPU/NumPy", "DirectML"]
    assert report["privacy"] == {"local_only": True, "uploaded": False, "redacted": True}
    encoded = path.read_text(encoding="utf-8")
    assert "must-not-export" not in encoded
    assert "private-host" not in encoded
    assert "private diagnostic" not in encoded


def test_portable_report_handles_unknown_hardware_as_unknown(tmp_path):
    from reports.export import export_device_report

    path = export_device_report({"results": []}, directory=tmp_path, hardware={})
    report = json.loads(path.read_text(encoding="utf-8"))
    assert report["platform"]["name"] in {"Windows", "Linux", "macOS", "Unknown"}
    assert report["device"] == {}
    assert report["capabilities"]["cuda"] is None
    assert report["capabilities"]["directml"] is None
    assert report["privacy"]["uploaded"] is False


def test_report_rejects_path_like_hardware_labels(tmp_path):
    path = export_report(
        {"results": []},
        directory=tmp_path,
        hardware={
            "cpu_model": "C:/Users/private-user/CPU",
            "gpu_name": "Adapter /home/private-user/adapter",
            "driver_version": "31.0.101.5333",
            "backend": "CPU/NumPy",
        },
    )
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["hardware"]["cpu_model"] == "Unknown"
    assert data["hardware"]["gpu_name"] == "Unknown"
    assert data["hardware"]["driver_version"] == "31.0.101.5333"
    assert data["hardware"]["backend"] == "CPU/NumPy"
    encoded = path.read_text(encoding="utf-8")
    assert "private-user" not in encoded
