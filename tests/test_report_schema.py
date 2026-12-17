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


def test_native_clients_emit_shared_schema_and_local_privacy_fields():
    root = Path(__file__).resolve().parents[1]
    android = (root / "native/android/app/src/main/java/org/ralpha/cace/DeviceSnapshot.kt").read_text(encoding="utf-8")
    ios = (root / "native/ios/Sources/ContentView.swift").read_text(encoding="utf-8")
    for source in (android, ios):
        assert "cace.device-report" in source
        assert '"schema_version", "1.2"' in source or '"schema_version": "1.2"' in source
        assert '"uploaded", false' in source or '"uploaded": false' in source
