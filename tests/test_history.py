# Copyright (c) 2026 Rayyan Anwar
import json
from reports.history import load_history, save_history

def test_history_is_local_and_bounded(tmp_path, monkeypatch):
    import reports.history as history
    target = tmp_path / "history.json"
    monkeypatch.setattr(history, "HISTORY_PATH", target)
    for _ in range(105):
        save_history("matrix", {"results": [{"backend": "CPU", "gflops": 1.2}]}, {"cpu_model": "test"})
    records = load_history()
    assert len(records) == 100
    assert records[-1]["results"][0]["backend"] == "CPU"

def test_invalid_kind_rejected():
    import pytest
    from reports.history import save_history
    with pytest.raises(ValueError):
        save_history("unknown", {}, {})
