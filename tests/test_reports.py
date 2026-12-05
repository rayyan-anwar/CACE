# Copyright (c) 2026 Rayyan Anwar
import json

from reports.export import export_report


def test_export_is_versioned_and_redacted(tmp_path):
    path = export_report({"results": []}, directory=tmp_path, hardware={"gpu_vendor": "AMD"})
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["schema"] == "cace.compatibility-report"
    assert data["schema_version"] == "1.0"
    assert data["hardware"]["gpu_vendor"] == "AMD"
    assert data["privacy"]["redacted"] is True
