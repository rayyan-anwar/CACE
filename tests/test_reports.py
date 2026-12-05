# Copyright (c) 2026 Rayyan Anwar
import json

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
        },
    )
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["schema"] == "cace.compatibility-report"
    assert data["schema_version"] == "1.0"
    assert data["source_revision"] == "test-revision"
    assert data["environment"]["machine"]
    assert data["hardware"]["gpu_vendor"] == "AMD"
    assert data["hardware"]["gpu_adapters"][0]["evidence"] == "lspci"
    assert "notes" not in data["hardware"]
    assert data["benchmark"]["results"][0]["backend"] == "CPU"
    assert data["privacy"]["redacted"] is True
