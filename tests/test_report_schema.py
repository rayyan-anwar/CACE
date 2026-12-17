# Copyright (c) 2026 Rayyan Anwar
import json
from pathlib import Path

def test_portable_report_schema_declares_unknown_and_local_privacy_contract():
    schema = json.loads(Path("reports/schema.json").read_text(encoding="utf-8"))
    assert schema["properties"]["schema"]["const"] == "cace.device-report"
    assert schema["properties"]["schema_version"]["const"] == "1.2"
    assert schema["properties"]["capabilities"]["properties"]["gpu_benchmark"]["type"] == ["boolean", "null"]
    assert schema["properties"]["privacy"]["properties"]["uploaded"]["const"] is False
    assert "limitations" in schema["required"]
